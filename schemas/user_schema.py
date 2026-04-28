from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreateModel(BaseModel):
  email: EmailStr
  password: str
  name: str


class UserLoginModel(BaseModel):
  email: EmailStr
  password: str
  

class UserResponseModel(BaseModel):
  id: str
  email: EmailStr
  name: str
  is_active: bool
  created_at: datetime

  model_config = ConfigDict(from_attributes=True)
  

class UserAuthResponseModel(BaseModel):
  user : UserResponseModel
  token : str
  
class UserUpdateModel(BaseModel):
  name: str
  email: EmailStr
  model_config = ConfigDict(from_attributes=True)


class UserToggleActiveModel(BaseModel):
  is_active: bool

