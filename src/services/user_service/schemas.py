"""
User API schemas.

Defines Pydantic models for validating user registration,
authentication, profile responses, account updates, and JWT tokens.
"""
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field

class UserBase(BaseModel):
    """Define the common user fields and validation rules shared by user schemas."""
    username : str = Field(min_length=1,max_length=20)
    email : str = Field(min_length=1,max_length=50)
    full_name : str = Field(max_length=100)

class UserCreate(UserBase):
    """Validate the data required to register a new user."""
    model_config = ConfigDict(from_attributes=True)

    password : str = Field(min_length=8)

class UserResponse(UserBase):
    """Define the public user information returned by the API."""
    model_config = ConfigDict(from_attributes=True)

    user_id : int
    created_on : datetime

class UserUpdate(BaseModel):
    """Validate the optional fields allowed when updating a user account."""
    username : str | None = Field(default=None,min_length=1,max_length=20)
    full_name : str | None = Field(default=None,max_length=100)

class UserLogin(BaseModel):
    """Validate the credentials submitted during user authentication."""
    username : str
    password : str

class Token(BaseModel):
    """Define the structure of the JWT access-token response."""
    access_token : str
    token_type  : str