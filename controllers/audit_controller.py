from sqlalchemy.orm import Session
from fastapi import HTTPException

from models import AuditLogs
from schemas.general_schema import APIResponseModel

async def get_audit_log_for_organization(db:Session, organization_id:str, org_id: str):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  audit_logs = db.query(AuditLogs).filter(AuditLogs.organization_id == organization_id).all()
  return APIResponseModel(
    success=True,
    message="Audit logs fetched successfully",
    data=audit_logs,
  )
  
async def get_audit_log_for_project(db:Session, project_id:str, org_id: str):
  audit_logs = (
    db.query(AuditLogs)
    .filter(
      AuditLogs.organization_id == org_id,
      AuditLogs.entity_type == "project",
      AuditLogs.entity_id == project_id,
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Audit logs fetched successfully",
    data=audit_logs,
  )
  
async def get_audit_log_for_task(db:Session, task_id:str, org_id: str):
  audit_logs = (
    db.query(AuditLogs)
    .filter(
      AuditLogs.organization_id == org_id,
      AuditLogs.entity_type == "task",
      AuditLogs.entity_id == task_id,
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Audit logs fetched successfully",
    data=audit_logs,
  )
  
async def get_audit_log_for_comment(db:Session, comment_id:str, org_id: str):
  audit_logs = (
    db.query(AuditLogs)
    .filter(
      AuditLogs.organization_id == org_id,
      AuditLogs.entity_type == "comment",
      AuditLogs.entity_id == comment_id,
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Audit logs fetched successfully",
    data=audit_logs,
  )
  
async def get_audit_log_for_user(db:Session, user_id:str):
  audit_logs = db.query(AuditLogs).filter(AuditLogs.entity_type == "user" and AuditLogs.entity_id == user_id).all()
  return APIResponseModel(
    success=True,
    message="Audit logs fetched successfully",
    data=audit_logs,
  )