# ===========================
# AI Cover Studio - 用户 API
# ===========================
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User
from app.schemas.schemas import UserUpdate, UserOut, ApiResponse

router = APIRouter()


@router.get("/profile", response_model=UserOut, summary="获取用户资料")
async def get_profile(user_id: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取当前用户的详细资料"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserOut.model_validate(user)


@router.put("/profile", response_model=UserOut, summary="更新用户资料")
async def update_profile(
    data: UserUpdate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新当前用户的资料"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    if data.username and data.username != user.username:
        existing = db.query(User).filter(User.username == data.username).first()
        if existing:
            raise HTTPException(status_code=400, detail="用户名已存在")
        user.username = data.username

    if data.email and data.email != user.email:
        existing = db.query(User).filter(User.email == data.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="邮箱已被注册")
        user.email = data.email

    if data.avatar is not None:
        user.avatar = data.avatar
    if data.bio is not None:
        user.bio = data.bio

    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


@router.post("/avatar", response_model=UserOut, summary="上传头像")
async def upload_avatar(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """上传用户头像"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 保存头像文件
    import os, uuid
    ext = os.path.splitext(file.filename)[1] or ".png"
    filename = f"avatar_{user_id}{ext}"
    filepath = os.path.join("uploads", filename)
    os.makedirs("uploads", exist_ok=True)

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    user.avatar = f"/uploads/{filename}"
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


@router.get("/{user_id}", response_model=UserOut, summary="获取指定用户信息")
async def get_user(user_id: str, db: Session = Depends(get_db)):
    """获取指定用户的公开信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserOut.model_validate(user)
