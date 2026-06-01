import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse, TokenResponse, WxLoginRequest
from app.utils.security import hash_password, verify_password, create_access_token

router = APIRouter()


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Login with username/password. Auto-create admin (admin/admin123) if no users exist."""
    result = await db.execute(select(func.count()).select_from(User))
    count = result.scalar() or 0
    if count == 0:
        admin = User(
            username="admin",
            hashed_password=hash_password("admin123"),
            real_name="管理员",
            role="admin",
        )
        db.add(admin)
        await db.flush()

    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="用户已禁用")

    token = create_access_token(data={"sub": str(user.id)})
    return TokenResponse(access_token=token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info."""
    return UserResponse.model_validate(current_user)


@router.post("/register", response_model=UserResponse)
async def register(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create user (admin only)."""
    result = await db.execute(select(User).where(User.username == data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(
        username=data.username,
        hashed_password=hash_password(data.password),
        real_name=data.real_name,
        role=data.role,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.get("/users", response_model=dict)
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """List all users (admin only)."""
    result = await db.execute(select(User).order_by(User.id))
    users = result.scalars().all()
    return {"items": [UserResponse.model_validate(u) for u in users]}


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update user (admin only)."""
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户未找到")
    if data.real_name is not None:
        user.real_name = data.real_name
    if data.role is not None:
        user.role = data.role
    if data.is_active is not None:
        user.is_active = data.is_active
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


# ---------- WeChat Mini Program ----------

async def _wx_code2session(code: str) -> dict:
    """Exchange wx.login code for openid via WeChat API."""
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WX_APPID,
        "secret": settings.WX_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()
    if "errcode" in data and data["errcode"] != 0:
        raise HTTPException(status_code=400, detail=f"微信登录失败: {data.get('errmsg', '')}")
    return data


@router.post("/wx-login", response_model=TokenResponse)
async def wx_login(
    body: WxLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """WeChat Mini Program login. Auto-register on first login."""
    if not settings.WX_APPID or not settings.WX_SECRET:
        raise HTTPException(status_code=500, detail="微信小程序未配置 AppID/Secret")

    wx_data = await _wx_code2session(body.code)
    openid = wx_data.get("openid")
    if not openid:
        raise HTTPException(status_code=400, detail="未获取到 openid")

    result = await db.execute(select(User).where(User.wx_openid == openid))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            username=f"wx_{openid[:16]}",
            hashed_password=hash_password(openid),
            real_name="微信用户",
            role="user",
            wx_openid=openid,
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)

    if not user.is_active:
        raise HTTPException(status_code=401, detail="用户已禁用")

    token = create_access_token(data={"sub": str(user.id)})
    return TokenResponse(access_token=token, token_type="bearer")


@router.post("/wx-bind", response_model=UserResponse)
async def wx_bind(
    body: WxLoginRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Bind WeChat openid to an existing account (logged-in user)."""
    if not settings.WX_APPID or not settings.WX_SECRET:
        raise HTTPException(status_code=500, detail="微信小程序未配置 AppID/Secret")

    wx_data = await _wx_code2session(body.code)
    openid = wx_data.get("openid")
    if not openid:
        raise HTTPException(status_code=400, detail="未获取到 openid")

    existing = await db.execute(select(User).where(User.wx_openid == openid))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="该微信已绑定其他账号")

    current_user.wx_openid = openid
    await db.flush()
    await db.refresh(current_user)
    return UserResponse.model_validate(current_user)
