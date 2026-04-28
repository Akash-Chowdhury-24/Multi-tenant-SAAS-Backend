from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict


class TaskStatusEnum(str, Enum):
  todo = "todo"
  in_progress = "in_progress"
  done = "done"


class TaskCreateModel(BaseModel):
  name: str
  description: Optional[str] = None
  project_id: str


class TaskUpdateModel(BaseModel):
  name: Optional[str] = None
  description: Optional[str] = None
  

class TaskResponseModel(BaseModel):
  id: str
  name: str
  description: Optional[str] = None
  project_id: str
  created_by: str
  assigned_to: Optional[str] = None
  created_at: datetime
  status: TaskStatusEnum

  model_config = ConfigDict(from_attributes=True)


class TaskStatusUpdateModel(BaseModel):
  status: TaskStatusEnum
  
class TaskAssignModel(BaseModel):
  assigned_to: str