from fastapi import APIRouter, Depends, HTTPException, status

from ..auth import create_access_token, get_current_admin, verify_credentials
from ..schemas import AdminInfo, LoginRequest, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    if not verify_credentials(payload.username, payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    return TokenResponse(access_token=create_access_token(payload.username))


@router.get("/me", response_model=AdminInfo)
def me(username: str = Depends(get_current_admin)) -> AdminInfo:
    return AdminInfo(username=username)
