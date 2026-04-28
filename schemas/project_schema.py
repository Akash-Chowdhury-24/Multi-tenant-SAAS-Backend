from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ProjectCreateModel(BaseModel):
  name: str
  description: Optional[str] = None
  organization_id: str
  client: str


class ProjectUpdateModel(BaseModel):
  name: Optional[str] = None
  description: Optional[str] = None
  client: Optional[str] = None
  is_active: Optional[bool] = None

class ProjectResponseModel(BaseModel):
  id: str
  name: str
  description: Optional[str] = None
  organization_id: str
  creator_id: str
  client: str
  created_at: datetime
  is_active: bool

  model_config = ConfigDict(from_attributes=True)
  
class ProjectStatusUpdateModel(BaseModel):
  is_active: bool