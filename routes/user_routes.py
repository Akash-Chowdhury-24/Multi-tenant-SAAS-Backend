from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from controllers.user_controllers import (
  signup_user,
  login_user,
  get_user_by_id,
  get_user_by_email,
  get_all_users,
  update_user,
  toggle_user_active,
  delete_user,
  get_user_memberships,
  get_user_membership_by_org_id,
)

from schemas.general_schema import APIResponseModel, AccessTokenModel
from schemas.membership_schema import MembershipResponseModel
from schemas.user_schema import (
  UserAuthResponseModel, 
  UserCreateModel, 
  UserLoginModel,
  UserResponseModel,
  UserToggleActiveModel,
  UserUpdateModel,
)
from utils.role_check_handler import require_roles, check_user_id_match, get_current_user

userRouter = APIRouter()


# ------------------------ Login & Signup Routes ------------------------------
@userRouter.post("/signup", response_model=APIResponseModel[UserAuthResponseModel])
async def signup_user_route(payload: UserCreateModel, db: Session = Depends(get_db)):
  return await signup_user(db, payload)

@userRouter.post("/login", response_model=APIResponseModel[UserAuthResponseModel])
async def login_user_route(payload: UserLoginModel, db: Session = Depends(get_db)):
  return await login_user(db, payload)



# ------------------------ admin Routes ------------------------------
@userRouter.get("/all-users", response_model=APIResponseModel[List[UserResponseModel]])
async def get_all_users_route(
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"]))
):
  return await get_all_users(db, org_id)

@userRouter.get("/user/{user_id}", response_model=APIResponseModel[UserResponseModel])
async def get_user_by_id_route(user_id: str, org_id: str, db: Session = Depends(get_db), current_user: AccessTokenModel = Depends(require_roles(["admin"]))):
  return await get_user_by_id(db, user_id, org_id)

@userRouter.get("/user-by-email/{email}", response_model=APIResponseModel[UserResponseModel])
async def get_user_by_email_route(email: str, org_id: str, db: Session = Depends(get_db), current_user: AccessTokenModel = Depends(require_roles(["admin"]))):
  return await get_user_by_email(db, email, org_id)

@userRouter.put("/toggle-user-active/{user_id}", response_model=APIResponseModel[UserResponseModel])
async def toggle_user_active_route(
  user_id: str,
  payload: UserToggleActiveModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"]))
):
  return await toggle_user_active(db, user_id, payload, current_user.id, org_id)


# ------------------------ user and admin Routes ------------------------------

@userRouter.put("/update-user/{user_id}", response_model=APIResponseModel[UserResponseModel])
async def update_user_route(
  user_id: str, payload: UserUpdateModel, 
  db: Session = Depends(get_db), 
  current_user: AccessTokenModel = Depends(check_user_id_match)):
  return await update_user(db, user_id, payload)

@userRouter.delete("/delete-user/{user_id}", response_model=APIResponseModel[dict])
async def delete_user_route(
  user_id: str, 
  org_id: str,
  db: Session = Depends(get_db), 
  current_user: AccessTokenModel = Depends(require_roles(["admin"]))):
  return await delete_user(db, user_id, current_user.id, org_id)

@userRouter.get("/user-memberships", response_model=APIResponseModel[List[MembershipResponseModel]])
async def get_user_memberships_route(
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(get_current_user)):
  return await get_user_memberships(db, current_user.id)

@userRouter.get("/user-membership-by-org-id/{org_id}", response_model=APIResponseModel[MembershipResponseModel | None])
async def get_user_membership_by_org_id_route(
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(get_current_user)):
  return await get_user_membership_by_org_id(db, current_user.id, org_id)