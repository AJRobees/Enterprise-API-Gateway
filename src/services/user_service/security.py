"""
User authentication and security utilities.

Provides password hashing and verification, JWT access-token
generation, and token validation for the User Service.
"""

from pwdlib import PasswordHash
from pathlib import Path

from fastapi.security import HTTPBearer

import os,jwt
from dotenv import load_dotenv
from datetime import datetime,timedelta,timezone

load_dotenv(Path(__file__).with_name(".env"))
s_key = os.getenv("SECRET_KEY")
SECRET_KEY = s_key

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY environment variable is missing.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)

def get_password_hashed(password):
    "Hash a plain-text password using the configured password hashing algorithm."
    return password_hash.hash(password)

def verify_password(password,hashed_password):
    "Verify a plain-text password against its stored password hash."
    return password_hash.verify(password,hashed_password)

def create_access_token(subject:str):
    "Generate a signed JWT access token for the specified user subject."
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub":subject,
        "exp":expire,
    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

def verify_access_token(access_token:str):
    "Decode and validate a JWT access token, returning its subject when valid."
    try:
        payload = jwt.decode(
            access_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        subject = payload.get("sub")

        if not subject:
            return None

        return subject

    except jwt.InvalidTokenError:
        return None