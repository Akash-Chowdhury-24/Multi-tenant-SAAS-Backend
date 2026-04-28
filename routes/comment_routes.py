from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from controllers.comment_controller import (
  create_comment,
  delete_comment,
  get_all_comments_for_task,
  get_all_comments_in_system,
  get_comment_by_id,
  update_comment,
)
from database import get_db
from schemas.comment_schema import CommentCreateModel, CommentResponseModel, CommentUpdateModel
from schemas.general_schema import APIResponseModel, AccessTokenModel
from utils.role_check_handler import require_roles


commentRouter = APIRouter()


@commentRouter.post("/create-comment", response_model=APIResponseModel[CommentResponseModel])
async def create_comment_route(
  payload: CommentCreateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await create_comment(db, payload, current_user.id, org_id)


@commentRouter.get("/comment/{comment_id}", response_model=APIResponseModel[CommentResponseModel])
async def get_comment_by_id_route(
  comment_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return await get_comment_by_id(db, comment_id, org_id)


@commentRouter.get("/comments-by-task/{task_id}", response_model=APIResponseModel[List[CommentResponseModel]])
async def get_all_comments_for_task_route(
  task_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return await get_all_comments_for_task(db, task_id, org_id)


@commentRouter.get("/all-comments", response_model=APIResponseModel[List[CommentResponseModel]])
async def get_all_comments_in_system_route(
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await get_all_comments_in_system(db, org_id)


@commentRouter.put("/update-comment/{comment_id}", response_model=APIResponseModel[CommentResponseModel])
async def update_comment_route(
  comment_id: str,
  payload: CommentUpdateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await update_comment(db, comment_id, payload, org_id, current_user.id)


@commentRouter.delete("/delete-comment/{comment_id}", response_model=APIResponseModel[dict])
async def delete_comment_route(
  comment_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member"])),
):
  return await delete_comment(db, comment_id, org_id, current_user.id)
