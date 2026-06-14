from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from app.api.users.models import User
from app.middleware.auth import get_current_user


def require_roles(*allowed_roles: str) -> Callable[[User], User]:
    normalized_roles = {role.lower() for role in allowed_roles}

    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role.lower() not in normalized_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "message": "Permission denied",
                    "error": {"required_roles": sorted(normalized_roles)},
                },
            )
        return current_user

    return dependency

