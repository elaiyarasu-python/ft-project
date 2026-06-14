from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.api.users.schema import UserResponseSchema


class LoginRequestSchema(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    model_config = ConfigDict(extra="forbid")


class TokenResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponseSchema

    model_config = ConfigDict(extra="forbid")


class RefreshTokenRequestSchema(BaseModel):
    refresh_token: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")
