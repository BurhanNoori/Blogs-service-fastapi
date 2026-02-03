from datetime import datetime, timedelta, timezone
from core import JWT_EXPIRATION_MINUTES, JWT_ALGORITHM, JWT_SECRET_KEY
from jose import jwt, JWTError


def create_jwt_token(user_id:int):
    payload = {
        'sub': str(user_id),
        'exp': datetime.now(timezone.utc) + timedelta(minutes = JWT_EXPIRATION_MINUTES),
    }

    jwt_token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

    return jwt_token


def verify_jwt_token(token):
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


