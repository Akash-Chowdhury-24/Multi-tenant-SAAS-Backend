from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from controllers.invitation_controller import create_invitation, invitation_action
from database import get_db
from schemas.general_schema import APIResponseModel, AccessTokenModel
from schemas.invitation_schema import (
  InvitationActionModel,
  InvitationCreationModel,
  InvitationResponseModel,
  InvitationTokenResponseModel,
)
from utils.role_check_handler import get_current_user, require_roles


invitationRouter = APIRouter()


@invitationRouter.post("/create-invitation", response_model=APIResponseModel[InvitationTokenResponseModel])
async def create_invitation_route(
  payload: InvitationCreationModel,
  org_id: str,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(require_roles(["admin"])),
):
  return await create_invitation(db, payload, current_user.id, org_id)


@invitationRouter.post("/invitation-action", response_model=APIResponseModel[InvitationResponseModel])
async def invitation_action_route(
  payload: InvitationActionModel,
  db: Session = Depends(get_db),
  current_user: AccessTokenModel = Depends(get_current_user),
):
  return await invitation_action(db, payload, current_user.id)
