from fastapi import APIRouter
from .user_routes import userRouter
from .organization_routes import orgRouter
from .project_routes import projectRouter
from .task_routes import taskRouter
from .comment_routes import commentRouter
from .audit_routes import auditRouter
from .invitation_routes import invitationRouter


mainRouter = APIRouter(prefix="/api/v1")
mainRouter.include_router(userRouter, prefix="/users")
mainRouter.include_router(orgRouter, prefix="/organizations")
mainRouter.include_router(projectRouter, prefix="/projects")
mainRouter.include_router(taskRouter, prefix="/tasks")
mainRouter.include_router(commentRouter, prefix="/comments")
mainRouter.include_router(auditRouter, prefix="/audits")
mainRouter.include_router(invitationRouter, prefix="/invitations")



