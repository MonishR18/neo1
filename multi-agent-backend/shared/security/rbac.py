"""Role-based access control."""

from enum import StrEnum
from functools import wraps
from typing import Any, Callable

from fastapi import HTTPException, status


class Role(StrEnum):
    ADMIN = "admin"
    OPERATOR = "operator"
    USER = "user"
    AGENT = "agent"


class Permission(StrEnum):
    WORKFLOW_CREATE = "workflow:create"
    WORKFLOW_READ = "workflow:read"
    WORKFLOW_EXECUTE = "workflow:execute"
    AGENT_MANAGE = "agent:manage"
    MEMORY_READ = "memory:read"
    MEMORY_WRITE = "memory:write"
    TOOL_EXECUTE = "tool:execute"
    ADMIN_ALL = "admin:all"


ROLE_PERMISSIONS: dict[Role, set[Permission]] = {
    Role.ADMIN: set(Permission),
    Role.OPERATOR: {
        Permission.WORKFLOW_CREATE,
        Permission.WORKFLOW_READ,
        Permission.WORKFLOW_EXECUTE,
        Permission.AGENT_MANAGE,
        Permission.MEMORY_READ,
        Permission.MEMORY_WRITE,
        Permission.TOOL_EXECUTE,
    },
    Role.USER: {
        Permission.WORKFLOW_CREATE,
        Permission.WORKFLOW_READ,
        Permission.WORKFLOW_EXECUTE,
        Permission.MEMORY_READ,
    },
    Role.AGENT: {
        Permission.MEMORY_READ,
        Permission.MEMORY_WRITE,
        Permission.TOOL_EXECUTE,
    },
}


def user_has_permission(roles: list[str], permission: Permission) -> bool:
    if Role.ADMIN.value in roles:
        return True
    for role_name in roles:
        try:
            role = Role(role_name)
            if permission in ROLE_PERMISSIONS.get(role, set()):
                return True
        except ValueError:
            continue
    return False


def require_permission(permission: Permission) -> Callable:
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            user = kwargs.get("current_user") or kwargs.get("user")
            if not user:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
            if not user_has_permission(user.get("roles", []), permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing permission: {permission.value}",
                )
            return await func(*args, **kwargs)

        return wrapper

    return decorator
