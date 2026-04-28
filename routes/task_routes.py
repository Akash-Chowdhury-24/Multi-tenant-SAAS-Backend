from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from controllers.task_controller import (
  assign_task,
  create_task,
  delete_task,
  get_all_tasks_for_project,
  get_all_tasks_for_user,
  get_all_tasks_in_system,
  get_task_by_id,
  unassign_task,
  update_task,
  update_task_status,
)
from database import get_db
from schemas.general_schema import APIResponseModel, AccessTokenModel
from schemas.task_schema import (
  TaskAssignModel,
  TaskCreateModel,
  TaskResponseModel,
  TaskStatusUpdateModel,
  TaskUpdateModel,
)
from utils.role_check_handler import check_user_id_match, require_roles


taskRouter = APIRouter()


@taskRouter.post("/create-task", response_model=APIResponseModel[TaskResponseModel])
async def create_task_route(
  payload: TaskCreateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await create_task(db, payload, current_user.id, org_id)


@taskRouter.get("/task/{task_id}", response_model=APIResponseModel[TaskResponseModel])
async def get_task_by_id_route(
  task_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return await get_task_by_id(db, task_id, org_id)


@taskRouter.get("/tasks-by-project/{project_id}", response_model=APIResponseModel[List[TaskResponseModel]])
async def get_all_tasks_for_project_route(
  project_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return await get_all_tasks_for_project(db, project_id, org_id)


@taskRouter.get("/tasks-by-user/{user_id}", response_model=APIResponseModel[List[TaskResponseModel]])
async def get_all_tasks_for_user_route(
  user_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(check_user_id_match),
):
  return await get_all_tasks_for_user(db, user_id)


@taskRouter.get("/all-tasks", response_model=APIResponseModel[List[TaskResponseModel]])
async def get_all_tasks_in_system_route(
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await get_all_tasks_in_system(db, org_id)


@taskRouter.put("/update-task/{task_id}", response_model=APIResponseModel[TaskResponseModel])
async def update_task_route(
  task_id: str,
  payload: TaskUpdateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await update_task(db, task_id, payload, org_id, current_user.id)


@taskRouter.put("/update-task-status/{task_id}", response_model=APIResponseModel[TaskResponseModel])
async def update_task_status_route(
  task_id: str,
  payload: TaskStatusUpdateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await update_task_status(db, task_id, payload, org_id, current_user.id)


@taskRouter.put("/assign-task/{task_id}", response_model=APIResponseModel[TaskResponseModel])
async def assign_task_route(
  task_id: str,
  payload: TaskAssignModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await assign_task(db, task_id, payload, org_id, current_user.id)


@taskRouter.put("/unassign-task/{task_id}", response_model=APIResponseModel[TaskResponseModel])
async def unassign_task_route(
  task_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await unassign_task(db, task_id, org_id, current_user.id)


@taskRouter.delete("/delete-task/{task_id}", response_model=APIResponseModel[dict])
async def delete_task_route(
  task_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await delete_task(db, task_id, org_id, current_user.id)
