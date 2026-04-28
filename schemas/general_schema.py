from pydantic import BaseModel
from typing import Generic, TypeVar

T = TypeVar('T')

class AccessTokenModel(BaseModel):
  id: str
  email: str
  name: str


class APIResponseModel(BaseModel, Generic[T]):
  success: bool
  message: str
  data: T | None = None
  
