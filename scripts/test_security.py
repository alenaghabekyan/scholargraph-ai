from uuid import uuid4

from backend.app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


password = "ExamplePassword123!"

hashed = hash_password(password)

assert hashed != password
assert verify_password(password, hashed)
assert not verify_password("wrong_password", hashed)

print("Password hashing: PASSED")


user_id = uuid4()

token = create_access_token(user_id)

decoded_user_id = decode_access_token(token)

assert decoded_user_id == user_id

print("JWT generation and validation: PASSED")