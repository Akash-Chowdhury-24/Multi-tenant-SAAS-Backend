from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


class MembershipRoleEnum(str, Enum):
  admin = "admin"
  member = "member"
  viewer = "viewer"


class MembershipCreateModel(BaseModel):
  organization_id: str
  role: MembershipRoleEnum = MembershipRoleEnum.member


class MembershipUpdateRoleModel(BaseModel):
  role: MembershipRoleEnum


class MembershipResponseModel(BaseModel):
  user_id: str
  organization_id: str
  role: MembershipRoleEnum
  joined_at: datetime

  model_config = ConfigDict(from_attributes=True)
