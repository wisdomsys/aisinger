# ===========================
# AI Cover Studio - 认证 API
# ===========================
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    hash_password, verify_password, create_access_token, get_current_user
)
from app.models.models import User
from app.schemas.schemas import (
    UserRegister, UserLogin, UserOut, TokenResponse, ApiResponse
)

router = APIRouter()


@router.post("/register", response_model=TokenResponse, summary="用户注册")
async def register(data: UserRegister, db: Session = Depends(get_db)):
    """注册新用户"""
    # 检查用户名是否已存在
    existing_user = db.query(User).filter(User.username == data.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")

    # 检查邮箱是否已存在
    existing_email = db.query(User).filter(User.email == data.email).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="邮箱已被注册")

    # 创建用户
    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # 生成 Token
    token = create_access_token(data={"sub": user.id})

    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user)
    )


@router.post("/login", response_model=TokenResponse, summary="用户登录")
async def login(data: UserLogin, db: Session = Depends(get_db)):
    """用户登录，返回 JWT Token"""
    # 支持用户名或邮箱登录
    user = db.query(User).filter(
        (User.username == data.username) | (User.email == data.username)
    ).first()

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="账户已被禁用")

    token = create_access_token(data={"sub": user.id})

    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user)
    )


@router.get("/me", response_model=UserOut, summary="获取当前用户信息")
async def get_me(user_id: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取当前登录用户的信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserOut.model_validate(user)
