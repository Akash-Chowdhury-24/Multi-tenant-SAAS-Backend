from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

import models
from schemas.general_schema import APIResponseModel
from schemas.membership_schema import MembershipCreateModel, MembershipUpdateRoleModel
from schemas.organization_schema import (
  OrganizationCreateModel,
  OrganizationToggleActiveModel,
  OrganizationUpdateModel,
)

from utils.helpers_functions import build_audit_log, get_organization_or_404



def create_organization(db: Session, creator_id: str, payload: OrganizationCreateModel):
  creator = db.query(models.Users).filter(models.Users.id == creator_id).first()
  if not creator:
    raise HTTPException(status_code=404, detail="Creator user not found")

  organization = models.Organizations(
    id=str(uuid4()),
    name=payload.name,
    created_by=creator_id,
  )
  db.add(organization)
  db.flush()

  owner_membership = models.UsersOrganizations(
    user_id=creator_id,
    organization_id=organization.id,
    role="admin",
  )
  db.add(owner_membership)
  db.add(
    build_audit_log(
      user_id=creator_id,
      organization_id=organization.id,
      action="Organization created",
      entity_type="organization",
      entity_id=organization.id,
    )
  )
  try:
    db.commit()
    db.refresh(organization)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to create organization")
  return APIResponseModel(
    success=True, 
    message="Organization created successfully", 
    data=organization
    )

def get_all_organizations(db: Session, org_id: str):
  organizations = db.query(models.Organizations).filter(models.Organizations.id == org_id).all()
  return APIResponseModel(
    success=True,
    message="Organizations fetched successfully",
    data=organizations,
  )


def get_organization_by_id(db: Session, organization_id: str, org_id: str):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  organization = get_organization_or_404(db, organization_id)
  return APIResponseModel(
    success=True,
    message="Organization fetched successfully",
    data=organization,
  )


def update_organization(db: Session, organization_id: str, payload: OrganizationUpdateModel, org_id: str, actor_id: str = None):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  organization = get_organization_or_404(db, organization_id)
  organization.name = payload.name
  db.add(
    build_audit_log(
      user_id=actor_id or organization.created_by,
      organization_id=organization.id,
      action="Organization updated",
      entity_type="organization",
      entity_id=organization.id,
    )
  )
  try:
    db.commit()
    db.refresh(organization)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update organization")
  return APIResponseModel(
    success=True,
    message="Organization updated successfully",
    data=organization,
  )


def toggle_organization_active(db: Session, organization_id: str, payload: OrganizationToggleActiveModel, org_id: str, actor_id: str = None):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  organization = get_organization_or_404(db, organization_id)
  organization.is_active = payload.is_active
  db.add(
    build_audit_log(
      user_id=actor_id or organization.created_by,
      organization_id=organization.id,
      action=f"Organization {'activated' if payload.is_active else 'deactivated'}",
      entity_type="organization",
      entity_id=organization.id,
    )
  )
  try:
    db.commit()
    db.refresh(organization)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update organization active status")
  return APIResponseModel(
    success=True,
    message="Organization active status updated successfully",
    data=organization,
  )


def delete_organization(db: Session, organization_id: str, org_id: str, actor_id: str = None):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  organization = get_organization_or_404(db, organization_id)

  db.query(models.UsersOrganizations).filter(
    models.UsersOrganizations.organization_id == organization_id
  ).delete()

  db.add(
    build_audit_log(
      user_id=actor_id or organization.created_by,
      organization_id=organization.id,
      action=f"Organization {organization.name} deleted",
      entity_type="organization",
      entity_id=organization.id,
    )
  )
  db.delete(organization)
  try:
    db.commit()
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to delete organization")
  return APIResponseModel(
    success=True,
    message="Organization deleted successfully",
    data={"id": organization_id},
  )


def get_user_organizations(db: Session, user_id: str):
  memberships = (
    db.query(models.UsersOrganizations)
    .options(joinedload(models.UsersOrganizations.organization))
    .filter(models.UsersOrganizations.user_id == user_id)
    .all())
  return APIResponseModel(
    success=True,
    message="User organizations fetched successfully",
    data=memberships,
  )


def get_organization_members(db: Session, organization_id: str, org_id: str):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  get_organization_or_404(db, organization_id)
  memberships = (
    db.query(models.UsersOrganizations)
    .options(joinedload(models.UsersOrganizations.user))
    .filter(models.UsersOrganizations.organization_id == organization_id)
    .all()
  )
  return APIResponseModel(
    success=True,
    message="Organization members fetched successfully",
    data=memberships,
  )


def add_user_to_organization(db: Session, user_id: str, payload: MembershipCreateModel, org_id: str, actor_id: str = None):
  if payload.organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  user = db.query(models.Users).filter(models.Users.id == user_id).first()
  if not user:
    raise HTTPException(status_code=404, detail="User not found")

  get_organization_or_404(db, payload.organization_id)

  membership = (
    db.query(models.UsersOrganizations)
    .filter(
      models.UsersOrganizations.user_id == user_id,
      models.UsersOrganizations.organization_id == payload.organization_id,
    )
    .first()
  )
  if membership:
    raise HTTPException(status_code=409, detail="User is already a member of this organization")

  new_membership = models.UsersOrganizations(
    user_id=user_id,
    organization_id=payload.organization_id,
    role=payload.role.value,
  )
  db.add(new_membership)
  db.add(
    build_audit_log(
      user_id=actor_id or user_id,
      organization_id=payload.organization_id,
      action=f"User added to organization with role {payload.role.value}",
      entity_type="organization",
      entity_id=payload.organization_id,
    )
  )
  try:
    db.commit()
    db.refresh(new_membership)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to add user to organization")

  return APIResponseModel(
    success=True,
    message="User added to organization successfully",
    data=new_membership,
  )


def update_membership_role(db: Session, user_id: str, organization_id: str, payload: MembershipUpdateRoleModel, org_id: str, actor_id: str = None):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  membership = (
    db.query(models.UsersOrganizations)
    .filter(
      models.UsersOrganizations.user_id == user_id,
      models.UsersOrganizations.organization_id == organization_id,
    )
    .first()
  )
  if not membership:
    raise HTTPException(status_code=404, detail="Membership not found")

  membership.role = payload.role.value
  db.add(
    build_audit_log(
      user_id=actor_id or user_id,
      organization_id=organization_id,
      action=f"Membership role updated to {payload.role.value}",
      entity_type="organization",
      entity_id=organization_id,
    )
  )
  try:
    db.commit()
    db.refresh(membership)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update membership role")

  return APIResponseModel(
    success=True,
    message="Membership role updated successfully",
    data=membership,
  )


def remove_user_from_organization(db: Session, user_id: str, organization_id: str, org_id: str, actor_id: str = None):
  if organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  membership = (
    db.query(models.UsersOrganizations)
    .filter(
      models.UsersOrganizations.user_id == user_id,
      models.UsersOrganizations.organization_id == organization_id,
    )
    .first()
  )
  if not membership:
    raise HTTPException(status_code=404, detail="Membership not found")

  db.add(
    build_audit_log(
      user_id=actor_id or user_id,
      organization_id=organization_id,
      action="User removed from organization",
      entity_type="organization",
      entity_id=organization_id,
    )
  )
  db.delete(membership)
  try:
    db.commit()
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to remove user from organization")

  return APIResponseModel(
    success=True,
    message="User removed from organization successfully",
    data={"user_id": user_id, "organization_id": organization_id},
  )
