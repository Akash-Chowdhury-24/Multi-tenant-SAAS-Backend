from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from models import Comments, Projects, Tasks
from schemas.comment_schema import CommentCreateModel, CommentUpdateModel, CommentResponseModel
from schemas.general_schema import APIResponseModel
from utils.helpers_functions import (
  build_audit_log,
  ensure_user_in_org,
  get_comment_in_org_or_404,
  get_project_in_org_or_404,
  get_task_in_org_or_404,
  get_user_or_404,
)



async def create_comment(db:Session, playload: CommentCreateModel, user_id: str, org_id: str):
  user = await get_user_or_404(db, user_id)
  await ensure_user_in_org(db, user_id, org_id)
  task = await get_task_in_org_or_404(db, playload.task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  comment = Comments(
    id = str(uuid4()),
    content = playload.content,
    task_id = playload.task_id,
    created_by = user_id,
  )
  db.add(comment)
  db.add(
    build_audit_log(
      user_id=user_id,
      organization_id=project.organization_id,
      action="Comment created",
      entity_type="comment",
      entity_id=comment.id,
    )
  )
  try:
    db.commit()
    db.refresh(comment)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to create comment")
  return APIResponseModel(
    success=True,
    message="Comment created successfully",
    data=comment,
  )
  
async def get_comment_by_id(db:Session, comment_id: str, org_id: str):
  comment = await get_comment_in_org_or_404(db, comment_id, org_id)
  return APIResponseModel(
    success=True,
    message="Comment fetched successfully",
    data=comment,
  )
  
async def get_all_comments_for_task(db:Session, task_id: str, org_id: str):
  task = await get_task_in_org_or_404(db, task_id, org_id)
  comments = (
    db.query(Comments)
    .filter(Comments.task_id == task_id)
    .options(
      joinedload(Comments.creator).load_only("id", "name"),
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Comments fetched successfully",
    data=comments,
  )
  
  
async def get_all_comments_in_system(db:Session, org_id: str):
  comments = (
    db.query(Comments)
    .join(Tasks, Comments.task_id == Tasks.id)
    .join(Projects, Tasks.project_id == Projects.id)
    .filter(Projects.organization_id == org_id)
    .options(
      joinedload(Comments.task).load_only("id", "name", "description"),
      joinedload(Comments.creator).load_only("id", "name"),
    )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Comments fetched successfully",
    data=comments,
  )
  
async def update_comment(db:Session, comment_id: str, playload: CommentUpdateModel, org_id: str, actor_id: str = None):
  comment = await get_comment_in_org_or_404(db, comment_id, org_id)
  task = await get_task_in_org_or_404(db, comment.task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  comment.content = playload.content
  db.add(
    build_audit_log(
      user_id=actor_id or comment.created_by,
      organization_id=project.organization_id,
      action="Comment updated",
      entity_type="comment",
      entity_id=comment.id,
    )
  )
  try:
    db.commit()
    db.refresh(comment)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update comment")
  return APIResponseModel(
    success=True,
    message="Comment updated successfully",
    data=comment,
  )
  
async def delete_comment(db:Session, comment_id: str, org_id: str, actor_id: str = None):
  comment = await get_comment_in_org_or_404(db, comment_id, org_id)
  task = await get_task_in_org_or_404(db, comment.task_id, org_id)
  project = await get_project_in_org_or_404(db, task.project_id, org_id)
  db.add(
    build_audit_log(
      user_id=actor_id or comment.created_by,
      organization_id=project.organization_id,
      action="Comment deleted",
      entity_type="comment",
      entity_id=comment.id,
    )
  )
  db.delete(comment)
  try:
    db.commit()
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to delete comment")
  return APIResponseModel(
    success=True,
    message="Comment deleted successfully",
    data=None,
  )