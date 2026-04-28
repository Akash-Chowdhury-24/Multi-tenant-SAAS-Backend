from datetime import datetime

from pydantic import BaseModel, ConfigDict

class OrganizationCreateModel(BaseModel):
  name: str


class OrganizationUpdateModel(BaseModel):
  name: str


class OrganizationToggleActiveModel(BaseModel):
  is_active: bool


class OrganizationResponseModel(BaseModel):
  id: str
  name: str
  created_by: str
  created_at: datetime
  is_active: bool

  model_config = ConfigDict(from_attributes=True)
  

