import os
from sqlalchemy import Text
from database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from datetime import datetime, timedelta
from sqlalchemy.types import DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.types import Enum


INVITATION_TOKEN_EXPIRE_MINUTES = os.getenv('INVITATION_TOKEN_EXPIRE_MINUTES')
class Users(Base):
  __tablename__ = 'users'
  
  id = Column(String(255), primary_key=True, index=True)
  name = Column(String(255), index=True)
  email = Column(String(255), index=True , unique=True)
  password = Column(String(255))
  created_at = Column(DateTime, default=datetime.now)
  is_active = Column(Boolean, default=True)
  
  user_organizations = relationship('UsersOrganizations', back_populates='user')
  projects = relationship('Projects', back_populates='creator', foreign_keys='Projects.creator_id')
  invitations = relationship('Invitations', back_populates='inviter')

class Organizations(Base):
  __tablename__ = "organizations"
  
  id = Column(String(255), primary_key=True, index=True)
  name = Column(String(255), index=True)
  created_at = Column(DateTime, default=datetime.now)
  created_by = Column(String(255), ForeignKey('users.id'),index=True)
  is_active = Column(Boolean, default=True)
  
  user_organizations = relationship('UsersOrganizations', back_populates='organization')
  projects = relationship('Projects', back_populates='organization', cascade='all, delete')
  invitations = relationship('Invitations', back_populates='organization', cascade='all, delete')
  creator = relationship('Users', foreign_keys=[created_by])
  
class UsersOrganizations(Base):
  __tablename__ = "users_organizations"
  
  user_id = Column(String(255), ForeignKey('users.id'),primary_key=True,index=True)
  organization_id = Column(String(255), ForeignKey('organizations.id'),primary_key=True,index=True)
  role = Column(Enum('admin', 'member', 'viewer', name = 'role_enum'), default='member')
  joined_at = Column(DateTime, default=datetime.now)
  
  user = relationship('Users', back_populates='user_organizations')
  organization = relationship('Organizations', back_populates='user_organizations')
  
  
class Projects(Base):
  __tablename__ = "projects"
  
  id = Column(String(255), primary_key=True, index=True)
  name = Column(String(255), index=True)
  description = Column(Text)
  created_at = Column(DateTime, default=datetime.now)
  organization_id = Column(String(255), ForeignKey('organizations.id'),index=True)
  creator_id = Column(String(255), ForeignKey('users.id'),index=True)
  is_active = Column(Boolean, default=True)
  client = Column(String(255), index=True)
  
  organization = relationship('Organizations', back_populates='projects')
  creator = relationship('Users', back_populates='projects', foreign_keys=[creator_id])
  tasks = relationship('Tasks', back_populates='project', cascade='all, delete')


class Tasks(Base):
  __tablename__ = "tasks"
  
  id = Column(String(255), primary_key=True, index=True)
  name = Column(String(255), index=True)
  description = Column(Text)
  project_id = Column(String(255), ForeignKey('projects.id'),index=True)
  created_at = Column(DateTime, default=datetime.now)
  created_by = Column(String(255), ForeignKey('users.id'),index=True)
  status = Column(Enum('todo', 'in_progress', 'done', name = 'status_enum'), default='todo')
  assigned_to = Column(String(255), ForeignKey('users.id'),index=True, nullable=True)
  
  creator = relationship('Users', foreign_keys=[created_by])
  assignee = relationship('Users', foreign_keys=[assigned_to])
  project = relationship('Projects', back_populates='tasks')
  comments = relationship('Comments', back_populates='task', cascade='all, delete')
  

class Comments(Base):
  __tablename__ = "comments"
  
  id = Column(String(255), primary_key=True, index=True)
  content = Column(Text)
  task_id = Column(String(255), ForeignKey('tasks.id'),index=True)
  created_at = Column(DateTime, default=datetime.now)
  created_by = Column(String(255), ForeignKey('users.id'),index=True)
  
  creator = relationship('Users', foreign_keys=[created_by])
  task = relationship('Tasks', back_populates='comments')
  
class Invitations(Base):
  __tablename__ = "invitations"
  
  id = Column(String(255), primary_key=True, index=True)
  email = Column(String(255), index=True)
  role = Column(Enum('admin', 'member', 'viewer', name='invitation_role_enum'), default='member')
  user_exists_in_system = Column(Boolean, default=False)
  organization_id = Column(String(255), ForeignKey('organizations.id'), index=True)
  invited_by = Column(String(255), ForeignKey('users.id'),index=True)
  is_accepted = Column(Boolean, default=False)
  accepted_at = Column(DateTime, nullable=True)
  rejected_at = Column(DateTime, nullable=True)
  created_at = Column(DateTime, default=datetime.now)
  invitation_token = Column(String(255), index=True)
  expires_at = Column(DateTime, default= lambda :datetime.now() + timedelta(minutes=int(INVITATION_TOKEN_EXPIRE_MINUTES)))
  
  inviter = relationship('Users', back_populates='invitations')
  organization = relationship('Organizations', back_populates='invitations')

class AuditLogs(Base):
  __tablename__ = "audit_logs"
  
  id = Column(String(255), primary_key=True, index=True)
  user_id = Column(String(255), ForeignKey('users.id'),index=True)
  organization_id = Column(String(255), ForeignKey('organizations.id'), index=True, nullable=True)
  action = Column(Text)
  created_at = Column(DateTime, default=datetime.now)
  entity_type = Column(Enum('organization', 'project', 'task', 'comment', 'invitation', 'user', 'others', name = 'entity_type_enum'))
  entity_id = Column(String(255), index=True)
  
