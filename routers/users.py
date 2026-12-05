# 本文件为 用户模块的路由
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_conf import get_db
from crud.users import get_userinfo_by_username, create_user_if_not_exist, create_token, verify_pwd, update_userinfo, \
    update_user_pwd
from dependancies.auth import auth

from models.users import User
from schemas.users import UserInfoReq, UserLoginResponse, UserInfoResponse, UpdateUserDataReq, UpdateUserInfoResponse, \
    PwdReq, UpdateUserPwdResponse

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
            'id': user.id,
            'username': user.username,
            'bio': user.bio,
            'avatar': user.avatar,
            'nickname': user.nickname,
            'gender': user.gender,
        }
    })


# 用户登录
@router.post('/login',response_model=UserLoginResponse,name='用户登录')
async def login(userInfo:UserInfoReq,db:AsyncSession=Depends(get_db)):
    # 判断有没有这个用户 有->判断token有没有过期(401)->过期了就重新生成 --> 没有过期就校验密码值 => 没有这个用户就创建用户

    # 根据用户名获取用户信息
    user=await get_userinfo_by_username(db,userInfo.username)
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='用户名或密码错误')

    # 校验密码
    is_success = await verify_pwd(db, userInfo.password, user.id)
    if not is_success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='用户名或密码错误')

    # 密码正确，直接生成/刷新 Token
    is_exist_token=await create_token(db,user.id)
    await db.commit()

    return UserLoginResponse(data={
        'token': is_exist_token.token,
        'userInfo': {
            'id': user.id,
            'username': user.username,
            'bio': user.bio,
            'avatar': user.avatar,
            'nickname': user.nickname,
            'gender': user.gender,
        }
    })


# 获取用户信息 验证token有效 => 查询用户
@router.get('/info',response_model=UserInfoResponse,name='获取用户信息')
async def get_userinfo(user:User=Depends(auth)):
    return UserInfoResponse(data={
        'userInfo': {
            'id': user.id,
            'username': user.username,
            'bio': user.bio,
            'avatar': user.avatar,
            'nickname': user.nickname,
            'gender': user.gender,
        }
    })

# 更新用户信息
# 根据依赖注入获取当前用户的信息
@router.put('/update',response_model=UpdateUserInfoResponse,name='更新用户信息')
async def update_user_info(
    userInfo:UpdateUserDataReq,
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db),
):
    update_user=await update_userinfo(db,user.id,userInfo)
    await db.commit()
    return UpdateUserInfoResponse(data=update_user)


# 更新用户密码
# 前端携带token传来新密码和旧密码 => 校验token是否有效 => 校验旧密码是否正确 => 加密密码 => 更新密码
@router.put('/password',name='修改用户密码',response_model=UpdateUserPwdResponse)
async def update_password(
    new_and_old_pwd:PwdReq,
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db),
):
    await update_user_pwd(db,new_and_old_pwd.newPassword,new_and_old_pwd.oldPassword,user.id)
    await db.commit()
    return UpdateUserPwdResponse(data=None)