from pydantic import BaseModel, ConfigDict


class UserPublic(BaseModel):
    """What clients may see about a user - never the password hash or 2FA secrets."""

    model_config = ConfigDict(from_attributes=True)

    user_id: int
    username: str
    email: str
    role: str
