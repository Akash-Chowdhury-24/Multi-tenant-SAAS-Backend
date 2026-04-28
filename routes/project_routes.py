from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from controllers.project_controller import (
  create_project,
  delete_project,
  get_all_projects_for_organization,
  get_all_projects_for_user,
  get_project_by_id,
  update_project,
  update_project_status,
)
from database import get_db
from schemas.general_schema import APIResponseModel, AccessTokenModel
from schemas.project_schema import (
  ProjectCreateModel,
  ProjectResponseModel,
  ProjectStatusUpdateModel,
  ProjectUpdateModel,
)
from utils.role_check_handler import check_user_id_match, require_roles


projectRouter = APIRouter()


@projectRouter.post("/create-project", response_model=APIResponseModel[ProjectResponseModel])
async def create_project_route(
  payload: ProjectCreateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await create_project(db, payload, current_user.id, org_id)


@projectRouter.get("/project/{project_id}", response_model=APIResponseModel[ProjectResponseModel])
async def get_project_by_id_route(
  project_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return await get_project_by_id(db, project_id, org_id)


@projectRouter.get("/projects-by-organization/{organization_id}", response_model=APIResponseModel[List[ProjectResponseModel]])
async def get_all_projects_for_organization_route(
  organization_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return await get_all_projects_for_organization(db, organization_id, org_id)


@projectRouter.get("/projects-by-user/{user_id}", response_model=APIResponseModel[List[ProjectResponseModel]])
async def get_all_projects_for_user_route(
  user_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(check_user_id_match),
):
  return await get_all_projects_for_user(db, user_id)


@projectRouter.put("/update-project/{project_id}", response_model=APIResponseModel[ProjectResponseModel])
async def update_project_route(
  project_id: str,
  payload: ProjectUpdateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await update_project(db, project_id, payload, org_id, current_user.id)


@projectRouter.put("/update-project-status/{project_id}", response_model=APIResponseModel[ProjectResponseModel])
async def update_project_status_route(
  project_id: str,
  payload: ProjectStatusUpdateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await update_project_status(db, project_id, payload, org_id, current_user.id)


@projectRouter.delete("/delete-project/{project_id}", response_model=APIResponseModel[dict])
async def delete_project_route(
  project_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await delete_project(db, project_id, org_id, current_user.id)
