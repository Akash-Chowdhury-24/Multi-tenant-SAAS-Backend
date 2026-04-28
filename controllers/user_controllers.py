from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import AuditLogs, Invitations, Users, UsersOrganizations
from schemas.general_schema import APIResponseModel
from schemas.user_schema import UserCreateModel, UserLoginModel, UserToggleActiveModel, UserUpdateModel
from utils.password_handler import hash_password, verify_password
from utils.token_handler import create_access_token

from utils.helpers_functions import build_audit_log, get_user_or_404
from utils.helpers_functions import ensure_user_in_org



async def signup_user(db: Session, payload: UserCreateModel):
  existing_user = db.query(Users).filter(Users.email == payload.email).first()
  if existing_user:
    raise HTTPException(status_code=409, detail="User with this email already exists")

  hashed_password = await hash_password(payload.password)
  new_user = Users(
    id=str(uuid4()),
    name=payload.name,
    email=payload.email,
    password=hashed_password,
  )
  token = await create_access_token(
    {
      "id": new_user.id,
      "email": new_user.email,
      "name": new_user.name,
    }
  )
  
  db.add(new_user)
  db.add(
    build_audit_log(
      user_id=new_user.id,
      action="User signed up",
      entity_type="user",
      entity_id=new_user.id,
    )
  )
  try:
    db.commit()
    db.refresh(new_user)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to create user")
  return APIResponseModel(
    success=True,
    message="User signed up successfully",
    data={"user": new_user, "token": token},
  )


async def login_user(db: Session, payload: UserLoginModel):
  user = db.query(Users).filter(Users.email == payload.email).first()
  if not user:
    raise HTTPException(status_code=404, detail="User not found")

  if not user.is_active:
    raise HTTPException(status_code=403, detail="User account is inactive")

  if not await verify_password(payload.password, user.password):
    raise HTTPException(status_code=401, detail="Invalid password")

  token = await create_access_token(
    {
      "id": user.id,
      "email": user.email,
      "name": user.name,
    }
  )
  
  # Login should not fail if audit logging fails.
  db.add(
    build_audit_log(
      user_id=user.id,
      action="User logged in",
      entity_type="user",
      entity_id=user.id,
    )
  )
  try:
    db.commit()
  except Exception:
    db.rollback()
  return APIResponseModel(
    success=True,
    message="User logged in successfully",
    data={"user": user, "token": token},
  )


async def get_all_users(db: Session, org_id: str):
  users = (
    db.query(Users)
    .join(UsersOrganizations, Users.id == UsersOrganizations.user_id)
    .filter(UsersOrganizations.organization_id == org_id)
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Users fetched successfully",
    data=users
  )

async def get_user_by_id(db: Session, user_id: str, org_id: str):
  await ensure_user_in_org(db, user_id, org_id)
  user = await get_user_or_404(db, user_id)
  return APIResponseModel(
    success=True,
    message="User fetched successfully",
    data=user,
  )

async def get_user_by_email(db: Session, email: str, org_id: str):
  user = db.query(Users).filter(Users.email == email).first()
  if not user:
    raise HTTPException(status_code=404, detail="User not found")
  await ensure_user_in_org(db, user.id, org_id)
  return APIResponseModel(
    success=True,
    message="User fetched successfully",
    data=user,
  )
  

async def update_user(db: Session, user_id: str, payload: UserUpdateModel):
  user = await get_user_or_404(db, user_id)

  email_used_by_another_user = (
    db.query(Users)
    .filter(Users.email == payload.email, Users.id != user_id)
    .first()
  )
  if email_used_by_another_user:
    raise HTTPException(status_code=409, detail="Email is already in use")

  user.name = payload.name
  user.email = payload.email
  db.add(
    build_audit_log(
      user_id=user.id,
      action="User updated",
      entity_type="user",
      entity_id=user.id,
    )
  )
  try:
    db.commit()
    db.refresh(user)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update user")
  return APIResponseModel(
    success=True,
    message="User updated successfully",
    data=user,
  )


async def toggle_user_active(db: Session, user_id: str, payload: UserToggleActiveModel, admin_id: str, organization_id: str = None):
  user = await get_user_or_404(db, user_id)
  if organization_id:
    await ensure_user_in_org(db, user_id, organization_id)
  user.is_active = payload.is_active
  db.add(
    build_audit_log(
      user_id=admin_id,
      organization_id=organization_id,
      action=f"User {'activated' if payload.is_active else 'deactivated'}",
      entity_type="user",
      entity_id=user.id,
    )
  )
  try:
    db.commit()
    db.refresh(user)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update user active status")
  return APIResponseModel(
    success=True,
    message="User active status updated successfully",
    data=user,
  )


async def get_user_memberships(db: Session, user_id: str):
  await get_user_or_404(db, user_id)
  memberships = (
    db.query(UsersOrganizations)
    .filter(UsersOrganizations.user_id == user_id )
    .all()
  )
  return APIResponseModel(
    success=True,
    message="User memberships fetched successfully",
    data=memberships,
  )

async def get_user_membership_by_org_id(db: Session, user_id: str, org_id: str):
  await get_user_or_404(db, user_id)
  membership = (
    db.query(UsersOrganizations)
    .filter(UsersOrganizations.user_id == user_id, UsersOrganizations.organization_id == org_id)
    .first()
  )
  return APIResponseModel(
    success=True,
    message="User membership fetched successfully",
    data=membership,
  )

async def delete_user(db: Session, user_id: str, admin_id: str, organization_id: str = None):
  user = await get_user_or_404(db, user_id)
  if organization_id:
    await ensure_user_in_org(db, user_id, organization_id)

  db.query(UsersOrganizations).filter(UsersOrganizations.user_id == user_id).delete()
  db.query(Invitations).filter(Invitations.invited_by == user_id).delete()
  db.add(
    build_audit_log(
      user_id=admin_id,
      organization_id=organization_id,
      action=f"User {user.name} deleted",
      entity_type="user",
      entity_id=user.id,
    )
  )
  db.delete(user)
  try:
    db.commit()
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to delete user")
  return APIResponseModel(
    success=True,
    message="User deleted successfully",
    data={"id": user_id},
  )