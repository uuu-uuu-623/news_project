# 本文件用于鉴权 校验token是否有效
from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud.users import get_current_user_by_token
from models.users import User


async def auth(
        db: AsyncSession = Depends(get_db),
        authorization: str = Header(..., description='Bearer Token'),
) -> User:
    # 分解得到token
    token = authorization.replace("Bearer", "")
    return await get_current_user_by_token(db,token)
