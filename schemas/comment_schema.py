from datetime import datetime

from pydantic import BaseModel, ConfigDict

class CommentCreateModel(BaseModel):
  content: str
  task_id: str

class CommentResponseModel(BaseModel):
  id: str
  content: str
  task_id: str
  created_by: str
  created_at: datetime

  model_config = ConfigDict(from_attributes=True)
  
class CommentUpdateModel(BaseModel):
  content: str