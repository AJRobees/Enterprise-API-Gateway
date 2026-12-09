"""
User API Gateway routes.

Forwards user registration, login, profile retrieval,
and account-management requests to the User Service.
"""

from fastapi import APIRouter,Depends
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer

from ..schemas.users_schemas import UserResponse,UserCreate,UserUpdate,UserLogin,Token

from ..core.service_client import forward_service
from ..core.config import USER_SERVICE_URL

router = APIRouter(prefix="/api/users")
bearer_scheme = HTTPBearer(auto_error=False)

@router.get("/health")
async def forward_user_health():
    """Forward the User Service health-check request."""
    response =  await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="GET",
        endpoint="/health",
        payload=None,
        authorization=None
    )
    return response

@router.get("/me",response_model=UserResponse)
async def forward_get_my_profile(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    """Forward the authenticated user's profile request to the User Service."""
    authorization = None
    if credentials:
        authorization =f"Bearer {credentials.credentials}"

    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="GET",
        endpoint=f"/users/me",
        payload=None,
        authorization=authorization
    )
    return response

@router.get("",response_model=list[UserResponse])
async def forward_list_users(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    """Forward the authenticated user-list request to the User Service."""
    authorization = None
    if credentials:
        authorization =f"Bearer {credentials.credentials}"
            
    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="GET",
        endpoint="/users",
        payload=None,
        authorization=authorization
    )
    return response

@router.post("",response_model=UserResponse)
async def forward_register_user(user_data:UserCreate):
    """Forward a new user registration request to the User Service."""
    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="POST",
        endpoint="/users",
        payload=user_data.model_dump(),
        authorization=None
    )
    return response

@router.get("/{user_id}",response_model=UserResponse)
async def forward_get_users(user_id:int,credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    """Forward a request to retrieve a specific user by ID."""
    authorization = None
    if credentials:
        authorization =f"Bearer {credentials.credentials}"
        
    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="GET",
        endpoint=f"/users/{user_id}",
        payload=None,
        authorization=authorization
    )

    return response


@router.patch("/{user_id}",response_model=UserResponse)
async def forward_update_user(user_id:int, user_data:UserUpdate,
                              credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    """Forward an authenticated user account update request."""
    authorization = None
    if credentials:
        authorization =f"Bearer {credentials.credentials}"
        
    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="PATCH",
        endpoint=f"/users/{user_id}",
        payload=user_data.model_dump(exclude_unset=True),
        authorization=authorization
    )
    return response

@router.delete("/{user_id}")
async def forward_delete_user(user_id:int,credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    """Forward an authenticated user account deletion request."""
    authorization = None
    if credentials:
        authorization =f"Bearer {credentials.credentials}"
        
    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="DELETE",
        endpoint=f"/users/{user_id}",
        payload=None,
        authorization=authorization
    )
    return response

@router.post("/login",response_model=Token)
async def forward_user_login(credentials:UserLogin):
    """Forward user login credentials and return the authentication token."""
    response = await forward_service(
        service_url=USER_SERVICE_URL,
        service_method="POST",
        endpoint=f"/users/login",
        payload=credentials.model_dump(),
        authorization=None
    )
    return response