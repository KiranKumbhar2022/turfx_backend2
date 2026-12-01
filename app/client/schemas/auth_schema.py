from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

from app.core.response import SuccessResponse


class UserSignUpReqBody(BaseModel):
    name: str
    userName: str
    email: EmailStr
    password: str
    mobileNo: str


class UserResponse(BaseModel):
    name: str
    username: str
    created_at: datetime
    email: EmailStr
    id: int
    phone: str | None
    updated_at: datetime
    profile_image: str | None
    token: str | None = None

    class Config:
        from_attributes = True


class UserSignUpResponse(SuccessResponse[UserResponse]):
    pass


class LoginReqBody(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(SuccessResponse[UserResponse]):
    access_token: str
    token_type: str


class UserVerifyEmailRequest(BaseModel):
    email: EmailStr


class UserResetPasswordRequest(BaseModel):
    email: EmailStr

    new_password: str = Field(
        min_length=6,
        max_length=128
    )

    confirm_password: str = Field(
        min_length=6,
        max_length=128
    )


class UserProfileResponse(BaseModel):
    statusCode: int
    message: str
    response: UserResponse


class UserProfileUpdateResponse(BaseModel):
    statusCode: int
    message: str
    response: UserResponse