"""
User Service application module.

Provides user registration, authentication, profile retrieval,
and account management through asynchronous API endpoints.
Uses JWT-based authentication, password hashing, and SQLAlchemy
for database operations.
"""

from fastapi import FastAPI,HTTPException,status,Depends,Response
from fastapi.concurrency import run_in_threadpool
from fastapi.security import HTTPAuthorizationCredentials

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from contextlib import asynccontextmanager

from . import models
from .database import Base,get_user_db,engine
from .schemas import UserResponse,UserCreate,UserUpdate,UserLogin,Token
from .security import get_password_hashed,verify_password,create_access_token,verify_access_token,bearer_scheme

from ...configs import get_logger

logger = get_logger("user_service")

@asynccontextmanager
async def lifespan(app:FastAPI):
    "Manage User Service startup and shutdown operations, including database initialization and engine disposal."
    logger.info("Starting User Service.")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    logger.info("User database initialized.")
    yield

    await engine.dispose()
    logger.info("User Service shutdown completed.")

app = FastAPI(
    title="User Service",
    version="0.1.0",
    lifespan=lifespan,
    )

@app.get(path="/health")
async def user_health():
    "Return the health status of the User Service."
    logger.info("User Service health check requested.")
    return {"service" : "user-service","status":"healthy"}


async def get_current_user(credentials:HTTPAuthorizationCredentials | None=Depends(bearer_scheme),
                           db: AsyncSession=Depends(get_user_db)):
    "Validate the bearer token and retrieve the authenticated user from the database."
    logger.debug("Validating access token.")

    if credentials is None:
        logger.warning("Authentication failed: missing credentials.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"}
        )
    token = credentials.credentials
    user_id = verify_access_token(token)

    try:
        user_id = int(user_id)
    except (TypeError,ValueError):
        logger.warning("Authentication failed: invalid access token.")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Not authenticated",headers={"WWW-Authenticate": "Bearer"})

    logger.debug("Collect user data from database.")
    result = await db.execute(select(models.User).where(models.User.user_id == user_id))
    current_user = result.scalar_one_or_none()

    if current_user is None:
        logger.warning("Authentication failed: user record not found.")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Unauthorized user is detected.")

    logger.debug("User authentication successful.")
    return current_user


@app.get("/users/me", response_model=UserResponse)
async def read_my_profile(current_user: models.User = Depends(get_current_user)):
    "Return the profile of the currently authenticated user."
    logger.info("Current user profile retrieved.")
    return UserResponse.model_validate(current_user)


@app.post("/users",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
async def register_user(user:UserCreate, db:AsyncSession=Depends(get_user_db)):
    "Register a new user after validating account details and hashing the password."
    logger.info("User registration requested.")
    new_user = models.User(
        username = user.username,
        email = user.email,
        full_name = user.full_name,
    )
    existing_username = await db.execute(select(models.User).where(models.User.username == new_user.username))
    existing_email = await db.execute(select(models.User).where(models.User.email == new_user.email))

    if existing_username.scalars().first():
        logger.warning("Registration rejected: duplicate username/email.")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="Username already exists.")
    if existing_email.scalars().first():
        logger.warning("Registration rejected: duplicate username/email.")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="Email already exists.")

    new_user.password_hash = await run_in_threadpool(get_password_hashed,user.password)

    db.add(new_user)
    try: 
        await db.commit()
        await db.refresh(new_user)
        logger.info("User registered successfully.")
        return new_user
    
    except IntegrityError:
        await db.rollback()
        logger.error("User registration failed due to database integrity error.")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="Username or email already exists.")


@app.post("/users/login",response_model=Token)
async def login_user(credentials: UserLogin,db:AsyncSession=Depends(get_user_db)):
    "Authenticate a user and issue a JWT access token when credentials are valid."
    result = await db.execute(select(models.User).where(models.User.username == credentials.username))
    user = result.scalars().first()

    if not user:
        logger.warning("Login failed: invalid credentials.")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Username or Password is incorrect.")

    is_valid = await run_in_threadpool(verify_password,credentials.password,user.password_hash)

    if is_valid:
        logger.info("User login successful.")
        access_token = await run_in_threadpool(create_access_token,str(user.user_id))
        return {"access_token":access_token,"token_type":"bearer"}

    logger.warning("Login failed: invalid credentials.")
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Username or Password is incorrect.")


@app.get("/users", response_model=list[UserResponse],)
async def list_users(db:AsyncSession = Depends(get_user_db),
                     current_user: models.User = Depends(get_current_user)):
    "Retrieve the registered user records from the database."
    result = await db.execute(select(models.User).order_by(models.User.user_id))
    users = result.scalars().all()
    logger.info("User list retrieved.")
    return users


@app.get("/users/{user_id}",response_model=UserResponse)
async def get_user(user_id:int,db:AsyncSession=Depends(get_user_db),
                   current_user: models.User = Depends(get_current_user)):
    "Retrieve a specific user by their ID."
    result = await db.execute(select(models.User).where(models.User.user_id == user_id))
    user = result.scalars().first()

    if user:
        user_data = UserResponse.model_validate(user).model_dump()
        logger.debug("User record retrieved.")
        return user_data

    logger.warning("Requested user record not found.")
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User Not Found")


@app.patch("/users/{user_id}",response_model=UserResponse)
async def update_user(user_id:int, user_data: UserUpdate, db: AsyncSession = Depends(get_user_db),
                      current_user: models.User = Depends(get_current_user)):
    "Update the authenticated user's account information."
    if current_user.user_id != user_id:
        logger.warning("User update rejected: ownership validation failed.")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="You are not allowed to modify this user.",headers={"WWW-Authenticate": "Bearer"})
        
    result = await db.execute(select(models.User).where(models.User.user_id == user_id))
    user = result.scalars().first()

    if not user:
        logger.warning(f"User Not Found {status.HTTP_404_NOT_FOUND}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User Not Found")

    update_data = user_data.model_dump(exclude_unset=True)

    for field,value in update_data.items():
        setattr(user,field,value)

    await db.commit()
    await db.refresh(user)
    logger.info("User profile updated successfully")
    return user
    

@app.delete("/users/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id:int, db: AsyncSession=Depends(get_user_db),
                      current_user: models.User = Depends(get_current_user)):
    "Delete the authenticated user's account from the database."
    if current_user.user_id != user_id:
        logger.warning("User deletion rejected: ownership validation failed.")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="You are not allowed to modify this user.",headers={"WWW-Authenticate": "Bearer"})
    
    result = await db.execute(select(models.User).where(models.User.user_id == user_id))
    user = result.scalars().first()

    if not user:
        logger.warning(f"User Not Found {status.HTTP_404_NOT_FOUND}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User Not Found")

    await db.delete(user)
    await db.commit()
    logger.info("User account deleted successfully.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)