import os
import secrets

from dotenv import load_dotenv
from fastapi import Header, HTTPException, status

load_dotenv()

# 本地默认值便于开发；正式部署必须在 .env 中替换。
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "local-dev-token")


def validate_admin_token(token: str | None) -> None:
    if token is None or not secrets.compare_digest(token, ADMIN_TOKEN):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="管理密钥无效",
        )


def require_admin(
    x_admin_token: str | None = Header(default=None, alias="X-Admin-Token"),
) -> None:
    validate_admin_token(x_admin_token)
