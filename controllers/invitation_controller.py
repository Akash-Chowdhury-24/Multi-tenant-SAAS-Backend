from datetime import datetime
import secrets
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from models import Invitations, Users, UsersOrganizations
from schemas.general_schema import APIResponseModel
from schemas.invitation_schema import InvitationActionModel, InvitationCreationModel
from utils.helpers_functions import build_audit_log, get_organization_or_404, get_user_or_404
from utils.email_handler import send_invitation_email, send_new_user_credentials_email
from utils.password_handler import hash_password
from utils.token_handler import generate_invitation_token




async def create_invitation(db: Session, payload: InvitationCreationModel, user_id: str, org_id: str):
  if payload.organization_id != org_id:
    raise HTTPException(status_code=403, detail="Organization context mismatch")
  user = await get_user_or_404(db, user_id)
  organization = await get_organization_or_404(db, payload.organization_id)

  invitation_token = await generate_invitation_token({})
  normalized_email = payload.email.strip().lower()
  invited_user = (
    db.query(Users)
    .filter(func.lower(Users.email) == normalized_email)
    .first()
  )
  
  invitation = Invitations(
    id = str(uuid4()),
    email = normalized_email,
    role = payload.role,
    user_exists_in_system = bool(invited_user),
    organization_id = payload.organization_id,
    invited_by = user.id,
    is_accepted = False,
    accepted_at = None,
    rejected_at = None,
    invitation_token = invitation_token,
  )
  
  db.add(invitation)
  db.add(
    build_audit_log(
      user_id=user.id,
      organization_id=payload.organization_id,
      action=f"Invitation sent to {payload.email} with role {payload.role}",
      entity_type="invitation",
      entity_id=invitation.id,
    )
  )
  try:
    db.commit()
    db.refresh(invitation)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to create invitation")

  mail_status_message = ""
  try:
    await send_invitation_email(
      to_email=invitation.email,
      organization_name=organization.name,
      role=invitation.role,
      invitation_token=invitation.invitation_token,
      inviter_name=user.name,
    )
  except Exception:
    mail_status_message = " but invitation email could not be sent"
  
  return APIResponseModel(
    success=True,
    message=f"Invitation created successfully{mail_status_message}",
    data=invitation,
  )
  
async def invitation_action(db: Session, payload: InvitationActionModel, user_id: str):
  acting_user = await get_user_or_404(db, user_id)
  invitation = db.query(Invitations).filter(Invitations.invitation_token == payload.invitation_token).first()
  if not invitation:
    raise HTTPException(status_code=404, detail="Invitation not found")
  
  datetimenow = datetime.now()
  if datetimenow > invitation.expires_at:
    raise HTTPException(status_code=400, detail="Invitation expired")
  
  if invitation.is_accepted or invitation.rejected_at:
    raise HTTPException(status_code=400, detail="Invitation already accepted or rejected")
  
  organization = await get_organization_or_404(db, invitation.organization_id)
  temporary_password = None

  if payload.action == 'accept':
    invited_user = (
      db.query(Users)
      .filter(func.lower(Users.email) == invitation.email.lower())
      .first()
    )

    # If invited user already exists, only that user can accept.
    if invited_user and acting_user.email.strip().lower() != invitation.email.lower():
      raise HTTPException(status_code=403, detail="Only the invited user can accept this invitation")

    invitation.user_exists_in_system = bool(invited_user)

    if not invited_user:
      temporary_password = secrets.token_urlsafe(16)
      invited_user = Users(
        id=str(uuid4()),
        name=invitation.email.split("@")[0],
        email=invitation.email,
        password=await hash_password(temporary_password),
        is_active=True,
      )
      db.add(invited_user)
      db.flush()

    membership = (
      db.query(UsersOrganizations)
      .filter(
        UsersOrganizations.user_id == invited_user.id,
        UsersOrganizations.organization_id == invitation.organization_id,
      )
      .first()
    )
    if membership:
      membership.role = invitation.role
    else:
      db.add(
        UsersOrganizations(
          user_id=invited_user.id,
          organization_id=invitation.organization_id,
          role=invitation.role,
        )
      )

    invitation.is_accepted = True
    invitation.accepted_at = datetimenow
    db.add(
      build_audit_log(
        user_id=acting_user.id,
        organization_id=invitation.organization_id,
        action=f"Invitation accepted for {invitation.email}",
        entity_type="invitation",
        entity_id=invitation.id,
      )
    )
  elif payload.action == 'reject':
    invitation.is_accepted = False
    invitation.rejected_at = datetimenow
    db.add(
      build_audit_log(
        user_id=acting_user.id,
        organization_id=invitation.organization_id,
        action=f"Invitation rejected for {invitation.email}",
        entity_type="invitation",
        entity_id=invitation.id,
      )
    )
  
  
  
  try:
    db.commit()
    db.refresh(invitation)
  except Exception:
    db.rollback()
    raise HTTPException(status_code=500, detail="Failed to update invitation action")

  mail_status_message = ""
  if payload.action == "accept" and temporary_password:
    try:
      await send_new_user_credentials_email(
        to_email=invited_user.email,
        name=invited_user.name,
        temporary_password=temporary_password,
        organization_name=organization.name,
      )
    except Exception:
      mail_status_message = " and account email could not be sent"

  return APIResponseModel(
    success=True,
    message=f"Invitation {payload.action} successfully{mail_status_message}",
    data=invitation,
  )