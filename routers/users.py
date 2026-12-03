# 本文件为 用户模块的路由
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_conf import get_db
from crud.users import get_userinfo_by_username, create_user_if_not_exist, create_token
from schemas.users import UserInfoReq, UserLoginResponse

router=APIRouter(prefix='/api/user',tags=['用户模块'])


# 用户注册
@router.post('/register',name='用户注册',response_model=UserLoginResponse)
async def user_register(
    userInfo:UserInfoReq,
    db:AsyncSession=Depends(get_db)
):
    # 先查找该用户 是否已存在
    user_is_exist= await get_userinfo_by_username(db,userInfo.username)
    if user_is_exist:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='用户已存在')

    # 不存在则直接注册
    user=await create_user_if_not_exist(db,userInfo)

    # 获取用户的token值
    user_token=await create_token(db,user.id)

    await db.commit()

    return UserLoginResponse(data={
        'token':user_token.token,
        'userInfo':{
            'username': user.username,
            'id': user.id,
            'bio': user.bio,
            'avatar': user.avatar,
        }
    })



