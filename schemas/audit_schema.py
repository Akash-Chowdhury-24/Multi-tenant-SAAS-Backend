from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


class AuditEntityTypeEnum(str, Enum):
  organization = "organization"
  project = "project"
  task = "task"
  comment = "comment"
  invitation = "invitation"
  user = "user"
  others = "others"


class AuditCreationModel(BaseModel):
  action: str
  entity_type: AuditEntityTypeEnum
  entity_id: str


class AuditResponseModel(BaseModel):
  id: str
  user_id: str
  action: str
  entity_type: AuditEntityTypeEnum
  entity_id: str
  created_at: datetime

  model_config = ConfigDict(from_attributes=True)
  