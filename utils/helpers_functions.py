from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy.orm import Session
from models import AuditLogs, Comments, Users, Organizations, Projects, Tasks
from models import UsersOrganizations

async def get_user_or_404(db : Session, user_id: str) :
  user = db.query(Users).filter(Users.id == user_id).first()
  if not user:
    raise HTTPException(status_code=404, detail="User not found")
  return user

async def get_organization_or_404(db : Session, organization_id: str) :
  organization = db.query(Organizations).filter(Organizations.id == organization_id).first()
  if not organization:
    raise HTTPException(status_code=404, detail="Organization not found")
  return organization

async def get_project_or_404(db : Session, project_id: str) :
  project = db.query(Projects).filter(Projects.id == project_id).first()
  if not project:
    raise HTTPException(status_code=404, detail="Project not found")
  return project


async def get_project_in_org_or_404(db: Session, project_id: str, org_id: str):
  project = (
    db.query(Projects)
    .filter(Projects.id == project_id, Projects.organization_id == org_id)
    .first()
  )
  if not project:
    raise HTTPException(status_code=404, detail="Project not found in this organization")
  return project

async def get_task_or_404(db : Session, task_id: str) :
  task = db.query(Tasks).filter(Tasks.id == task_id).first()
  if not task:
    raise HTTPException(status_code=404, detail="Task not found")
  return task


async def get_task_in_org_or_404(db: Session, task_id: str, org_id: str):
  task = (
    db.query(Tasks)
    .join(Projects, Tasks.project_id == Projects.id)
    .filter(Tasks.id == task_id, Projects.organization_id == org_id)
    .first()
  )
  if not task:
    raise HTTPException(status_code=404, detail="Task not found in this organization")
  return task

async def get_comment_or_404(db : Session, comment_id: str) :
  comment = db.query(Comments).filter(Comments.id == comment_id).first()
  if not comment:
    raise HTTPException(status_code=404, detail="Comment not found")
  return comment


async def get_comment_in_org_or_404(db: Session, comment_id: str, org_id: str):
  comment = (
    db.query(Comments)
    .join(Tasks, Comments.task_id == Tasks.id)
    .join(Projects, Tasks.project_id == Projects.id)
    .filter(Comments.id == comment_id, Projects.organization_id == org_id)
    .first()
  )
  if not comment:
    raise HTTPException(status_code=404, detail="Comment not found in this organization")
  return comment


async def ensure_user_in_org(db: Session, user_id: str, org_id: str):
  membership = (
    db.query(UsersOrganizations)
    .filter(
      UsersOrganizations.user_id == user_id,
      UsersOrganizations.organization_id == org_id,
    )
    .first()
  )
  if not membership:
    raise HTTPException(status_code=403, detail="User is not a member of this organization")
  return membership

def build_audit_log(user_id: str, action: str, entity_type: str, entity_id: str, organization_id: str = None):
  return AuditLogs(
    id=str(uuid4()),
    user_id=user_id,
    organization_id=organization_id,
    action=action,
    entity_type=entity_type,
    entity_id=entity_id,
  )