from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from controllers.organization_controller import (
  add_user_to_organization,
  create_organization,
  delete_organization,
  get_all_organizations,
  get_organization_by_id,
  get_organization_members,
  get_user_organizations,
  remove_user_from_organization,
  toggle_organization_active,
  update_membership_role,
  update_organization,
)
from database import get_db
from schemas.general_schema import APIResponseModel, AccessTokenModel
from schemas.membership_schema import (
  MembershipCreateModel,
  MembershipResponseModel,
  MembershipUpdateRoleModel,
)
from schemas.organization_schema import (
  OrganizationCreateModel,
  OrganizationResponseModel,
  OrganizationToggleActiveModel,
  OrganizationUpdateModel,
)
from utils.role_check_handler import check_user_id_match, get_current_user, require_roles


orgRouter = APIRouter()


@orgRouter.post("/create-organization", response_model=APIResponseModel[OrganizationResponseModel])
async def create_organization_route(
  payload: OrganizationCreateModel,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(get_current_user),
):
  return create_organization(db, current_user.id, payload)


@orgRouter.get("/all-organizations", response_model=APIResponseModel[List[OrganizationResponseModel]])
async def get_all_organizations_route(
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return get_all_organizations(db, org_id)


@orgRouter.get("/organization/{organization_id}", response_model=APIResponseModel[OrganizationResponseModel])
async def get_organization_by_id_route(
  organization_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return get_organization_by_id(db, organization_id, org_id)


@orgRouter.put("/update-organization/{organization_id}", response_model=APIResponseModel[OrganizationResponseModel])
async def update_organization_route(
  organization_id: str,
  payload: OrganizationUpdateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return update_organization(db, organization_id, payload, org_id, current_user.id)


@orgRouter.put("/toggle-organization-active/{organization_id}", response_model=APIResponseModel[OrganizationResponseModel])
async def toggle_organization_active_route(
  organization_id: str,
  payload: OrganizationToggleActiveModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return toggle_organization_active(db, organization_id, payload, org_id, current_user.id)


@orgRouter.delete("/delete-organization/{organization_id}", response_model=APIResponseModel[dict])
async def delete_organization_route(
  organization_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return delete_organization(db, organization_id, org_id, current_user.id)


@orgRouter.get("/user-organizations/{user_id}", response_model=APIResponseModel[List[MembershipResponseModel]])
async def get_user_organizations_route(
  user_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(check_user_id_match),
):
  return get_user_organizations(db, user_id)


@orgRouter.get("/organization-members/{organization_id}", response_model=APIResponseModel[List[MembershipResponseModel]])
async def get_organization_members_route(
  organization_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin", "member", "viewer"])),
):
  return get_organization_members(db, organization_id, org_id)


@orgRouter.post("/add-user-to-organization/{user_id}", response_model=APIResponseModel[MembershipResponseModel])
async def add_user_to_organization_route(
  user_id: str,
  payload: MembershipCreateModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return add_user_to_organization(db, user_id, payload, org_id, current_user.id)


@orgRouter.put("/update-membership-role/{user_id}/{organization_id}", response_model=APIResponseModel[MembershipResponseModel])
async def update_membership_role_route(
  user_id: str,
  organization_id: str,
  payload: MembershipUpdateRoleModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return update_membership_role(db, user_id, organization_id, payload, org_id, current_user.id)


@orgRouter.delete("/remove-user-from-organization/{user_id}/{organization_id}", response_model=APIResponseModel[dict])
async def remove_user_from_organization_route(
  user_id: str,
  organization_id: str,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return remove_user_from_organization(db, user_id, organization_id, org_id, current_user.id)