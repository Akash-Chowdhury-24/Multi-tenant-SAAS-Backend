from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from controllers.audit_controller import (
  get_audit_log_for_comment,
  get_audit_log_for_organization,
  get_audit_log_for_project,
  get_audit_log_for_task,
  get_audit_log_for_user,
)
from database import get_db
from schemas.audit_schema import AuditResponseModel
from schemas.general_schema import APIResponseModel, AccessTokenModel
from utils.role_check_handler import check_user_id_match, require_roles


auditRouter = APIRouter()


@auditRouter.get("/audit-by-organization/{organization_id}", response_model=APIResponseModel[List[AuditResponseModel]])
async def get_audit_log_for_organization_route(
  organization_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await get_audit_log_for_organization(db, organization_id, org_id)


@auditRouter.get("/audit-by-project/{project_id}", response_model=APIResponseModel[List[AuditResponseModel]])
async def get_audit_log_for_project_route(
  project_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await get_audit_log_for_project(db, project_id, org_id)


@auditRouter.get("/audit-by-task/{task_id}", response_model=APIResponseModel[List[AuditResponseModel]])
async def get_audit_log_for_task_route(
  task_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await get_audit_log_for_task(db, task_id, org_id)


@auditRouter.get("/audit-by-comment/{comment_id}", response_model=APIResponseModel[List[AuditResponseModel]])
async def get_audit_log_for_comment_route(
  comment_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await get_audit_log_for_comment(db, comment_id, org_id)


@auditRouter.get("/audit-by-user/{user_id}", response_model=APIResponseModel[List[AuditResponseModel]])
async def get_audit_log_for_user_route(
  user_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(check_user_id_match),
):
  return await get_audit_log_for_user(db, user_id)
