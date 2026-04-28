from collections.abc import Collection

from fastapi import Depends, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy.orm import Session

import models
from database import get_db
from schemas.general_schema import AccessTokenModel
from utils.token_handler import get_bearer_token_from_request, verify_token


async def get_current_user(request: Request) -> AccessTokenModel:
    token = await get_bearer_token_from_request(request)
    payload = await verify_token(token)
    try:
        return AccessTokenModel(
          id=payload['id'],
          email=payload['email'],
          name=payload['name'],
        )
    except ValidationError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )


#here we did like this so that we can directly use the require_roles(["admin", "user"]) in the endpoints
def require_roles(required_roles: Collection[str]):
    allowed = frozenset(required_roles)
    async def dependency(
        org_id: str,
        current_user: AccessTokenModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> AccessTokenModel:
        membership = (
            db.query(models.UsersOrganizations)
            .filter(
                models.UsersOrganizations.user_id == current_user.id,
                models.UsersOrganizations.organization_id == org_id,
            )
            .first()
        )
        if not membership or membership.role not in allowed:
            raise HTTPException(
                status_code=403,
                detail=f"Insufficient permissions for this action",
            )
        return current_user

    return dependency

def check_user_id_match(user_id: str, current_user: AccessTokenModel = Depends(get_current_user)):
  if user_id != current_user.id:
    raise HTTPException(
      status_code=403,
      detail="You are not authorized to access this resource",
    )
  return current_user
