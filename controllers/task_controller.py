from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from models import Tasks
from schemas.general_schema import APIResponseModel
from schemas.task_schema import (
  TaskCreateModel,
  TaskUpdateModel,
  TaskStatusUpdateModel,
  TaskAssignModel,
)
from utils.helpers_functions import (
  build_audit_log,
  ensure_user_in_org,
  get_project_in_org_or_404,
  get_task_in_org_or_404,
  get_user_or_404,
)


async def create_task(db:Session, playload: TaskCreateModel, user_id: str, org_id: str):
  user = await get_user_or_404(db, user_id)
  await ensure_user_in_org(db, user_id, org_id)
  project = await get_project_in_org_or_404(db, playload.project_id, org_id)
  
  task = Tasks(
    id = str(uuid4()),
    name = playload.name,
    description = playload.description,
    project_id = playload.project_id,
    created_by = user_id,
    assigned_to = None,
  )
  db.add(task)
  db.add(
    build_audit_log(
      user_id=user_id,
      organization_id=project.organization_id,
      action="Task created",
      entity_type="task",
      entity_id=task.id,
    )
  )
  try:
    db.commit()
    db.refresh(task)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to create task")
  return APIResponseModel(
    success=True,
    message="Task created successfully",
    data=task,
  )
  
async def get_task_by_id(db:Session, task_id: str, org_id: str):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  return APIResponseModel(
    success=True,
    message="Task fetched successfully",
    data=task,
  )

async def get_all_tasks_for_project(db:Session, project_id: str, org_id: str):
  project = await get_project_in_org_or_404(db, project_id, org_id)
  tasks = (
    db.query(Tasks)
    .filter(Tasks.project_id == project_id)
    .options(
      joinedload(Tasks.creator).load_only("id", "name"),
      joinedload(Tasks.assignee).load_only("id", "name"),
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Tasks fetched successfully",
    data=tasks,
  )


async def get_all_tasks_for_user(db:Session, user_id: str):
  user = await get_user_or_404(db, user_id)
  tasks = (
    db.query(Tasks)
    .filter(Tasks.created_by == user_id)
    .options(
      joinedload(Tasks.project).load_only("id", "name"),
      joinedload(Tasks.creator).load_only("id", "name"),
      )
    .all()
    )
  return APIResponseModel(
    success=True,
    message="Tasks fetched successfully",
    data=tasks,
  )

async def get_all_tasks_in_system(db:Session, org_id: str):
  tasks = (
    db.query(Tasks)
    .join(Tasks.project)
    .filter(Tasks.project.has(organization_id=org_id))
    .options(
      joinedload(Tasks.project).load_only("id", "name"),
      joinedload(Tasks.creator).load_only("id", "name"),
      joinedload(Tasks.assignee).load_only("id", "name"),
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Tasks fetched successfully",
    data=tasks,
  )

async def update_task(db:Session, task_id: str, playload: TaskUpdateModel, org_id: str, actor_id: str = None):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  task.name = playload.name
  task.description = playload.description
  db.add(
    build_audit_log(
      user_id=actor_id or task.created_by,
      organization_id=project.organization_id,
      action="Task updated",
      entity_type="task",
      entity_id=task.id,
    )
  )
  try:
    db.commit()
    db.refresh(task)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update task")
  return APIResponseModel(
    success=True,
    message="Task updated successfully",
    data=task,
  )

async def delete_task(db:Session, task_id: str, org_id: str, actor_id: str = None):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  db.add(
    build_audit_log(
      user_id=actor_id or task.created_by,
      organization_id=project.organization_id,
      action=f"Task {task.name} deleted",
      entity_type="task",
      entity_id=task.id,
    )
  )
  db.delete(task)
  try:
    db.commit()
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to delete task")
  return APIResponseModel(
    success=True,
    message="Task deleted successfully",
    data=None,
  )
  
async def update_task_status(db:Session, task_id: str, playload: TaskStatusUpdateModel, org_id: str, actor_id: str = None):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  task.status = playload.status
  db.add(
    build_audit_log(
      user_id=actor_id or task.created_by,
      organization_id=project.organization_id,
      action=f"Task status changed to {playload.status.value if hasattr(playload.status, 'value') else playload.status}",
      entity_type="task",
      entity_id=task.id,
    )
  )
  try:
    db.commit()
    db.refresh(task)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update task status")
  return APIResponseModel(
    success=True,
    message="Task status updated successfully",
    data=task,
  )
  
async def assign_task(db:Session, task_id: str, playload: TaskAssignModel, org_id: str, actor_id: str = None):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  user = await get_user_or_404(db, playload.assigned_to)
  await ensure_user_in_org(db, playload.assigned_to, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  task.assigned_to = playload.assigned_to
  db.add(
    build_audit_log(
      user_id=actor_id or task.created_by,
      organization_id=project.organization_id,
      action=f"Task assigned to user {playload.assigned_to}",
      entity_type="task",
      entity_id=task.id,
    )
  )
  try:
    db.commit()
    db.refresh(task)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to assign task")
  return APIResponseModel(
    success=True,
    message="Task assigned successfully",
    data=task,
  )
  
async def unassign_task(db:Session, task_id: str, org_id: str, actor_id: str = None):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  task.assigned_to = None
  db.add(
    build_audit_log(
      user_id=actor_id or task.created_by,
      organization_id=project.organization_id,
      action="Task unassigned",
      entity_type="task",
      entity_id=task.id,
    )
  )
  try:
    db.commit()
    db.refresh(task)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to unassign task")
  return APIResponseModel(
    success=True,
    message="Task unassigned successfully",
    data=task,
  )