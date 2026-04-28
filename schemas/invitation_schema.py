from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr

class InvitationCreationModel(BaseModel):
  email: EmailStr
  organization_id: str
  role: Literal['admin', 'member', 'viewer']


class InvitationActionModel(BaseModel):
  invitation_token: str
  action: Literal['accept', 'reject']

class InvitationResponseModel(BaseModel):
  id: str
  email: EmailStr
  role: Literal['admin', 'member', 'viewer']
  user_exists_in_system: bool
  organization_id: str
  invited_by: str
  created_at: datetime
  is_accepted: bool
  accepted_at: datetime | None = None
  rejected_at: datetime | None = None
  expires_at: datetime

  model_config = ConfigDict(from_attributes=True)


class InvitationTokenResponseModel(InvitationResponseModel):
  invitation_token: str

