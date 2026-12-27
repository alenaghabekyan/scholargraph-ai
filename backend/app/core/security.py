from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from backend.app.core.config import get_settings

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hasher.verify(
        plain_password,
        hashed_password
    )


settings = get_settings()

ALGORITHM = "HS256"


def create_access_token(user_id: UUID) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
        "token_type": "access",
        "iss": "scholargraph-ai",
        "aud": "scholargraph-api"
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=ALGORITHM
    )



def decode_access_token(token: str) -> UUID:
    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[ALGORITHM],
        issuer="scholargraph-ai",
        audience="scholargraph-api",
        options={
            "require": [
                "sub",
                "iat",
                "exp",
                "token_type",
                "iss",
                "aud"
            ]
        }
    )

    if payload["token_type"] != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    try:
        return UUID(payload["sub"])
    except (ValueError, TypeError) as exc:
        raise jwt.InvalidTokenError(
            "Invalid user identifier"
        ) from exc