from uuid import uuid4
from fastapi import HTTPException
from models import Projects, Users
from schemas.general_schema import APIResponseModel
from schemas.project_schema import (
  ProjectCreateModel,
  ProjectStatusUpdateModel,
  ProjectUpdateModel,
)

from sqlalchemy.orm import Session

from utils.helpers_functions import build_audit_log, get_organization_or_404, get_project_or_404, get_user_or_404
from utils.helpers_functions import ensure_user_in_org, get_project_in_org_or_404


async def create_project(db : Session, playload: ProjectCreateModel, user_id: str, org_id: str) :
  if playload.organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  user = await get_user_or_404(db, user_id)
  await ensure_user_in_org(db, user_id, org_id)
  organization = await get_organization_or_404(db, playload.organization_id)
  project = Projects(
    id=str(uuid4()),
    name=playload.name,
    description=playload.description,
    organization_id=playload.organization_id,
    creator_id=user_id,
    is_active=True,
    client=playload.client,
  )
  
  db.add(project)
  db.add(
    build_audit_log(
      user_id=user_id,
      organization_id=playload.organization_id,
      action="Project created",
      entity_type="project",
      entity_id=project.id,
    )
  )
  try:
    db.commit()
    db.refresh(project)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to create project")
  
  return APIResponseModel(
    success=True,
    message="Project created successfully",
    data=project,
  )
async def get_project_by_id(db :Session, project_id: str, org_id: str):
    project = await get_project_in_org_or_404(db, project_id, org_id)
    return APIResponseModel(
      success=True,
      message="Project fetched successfully",
      data=project,
    )
    
async def get_all_projects_for_organization(db : Session, organization_id: str, org_id: str) :
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  organization = await get_organization_or_404(db, organization_id)
  projects = db.query(Projects).filter(Projects.organization_id == organization_id).all()
  return APIResponseModel(
    success=True,
    message="Projects fetched successfully",
    data=projects,
  )

async def get_all_projects_for_user(db : Session, user_id: str) :
  user = await get_user_or_404(db, user_id)
  projects = db.query(Projects).filter(Projects.creator_id == user_id).all()
  return APIResponseModel(
    success=True,
    message="Projects fetched successfully",
    data=projects,
  )

async def update_project(db : Session, project_id: str, playload: ProjectUpdateModel, org_id: str, actor_id: str = None):
  project = await get_project_in_org_or_404(db, project_id, org_id)
  project.name = playload.name
  project.description = playload.description
  project.client = playload.client
  db.add(
    build_audit_log(
      user_id=actor_id or project.creator_id,
      organization_id=project.organization_id,
      action="Project updated",
      entity_type="project",
      entity_id=project.id,
    )
  )
  try:
    db.commit()
    db.refresh(project)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update project")
  return APIResponseModel(
    success=True,
    message="Project updated successfully",
    data=project,
  )

async def delete_project(db : Session, project_id: str, org_id: str, actor_id: str = None):
  project = await get_project_in_org_or_404(db, project_id, org_id)
  db.add(
    build_audit_log(
      user_id=actor_id or project.creator_id,
      organization_id=project.organization_id,
      action=f"Project {project.name} deleted",
      entity_type="project",
      entity_id=project.id,
    )
  )
  db.delete(project)
  try:
    db.commit()
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to delete project")
  return APIResponseModel(
    success=True,
    message="Project deleted successfully",
    data=None,
  )
  
async def update_project_status(db : Session, project_id: str, playload: ProjectStatusUpdateModel, org_id: str, actor_id: str = None):
  project = await get_project_in_org_or_404(db, project_id, org_id)
  project.is_active = playload.is_active
  db.add(
    build_audit_log(
      user_id=actor_id or project.creator_id,
      organization_id=project.organization_id,
      action=f"Project {'activated' if playload.is_active else 'deactivated'}",
      entity_type="project",
      entity_id=project.id,
    )
  )
  try:
    db.commit()
    db.refresh(project)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update project status")
  return APIResponseModel(
    success=True,
    message="Project status updated successfully",
    data=project,
  )
  
