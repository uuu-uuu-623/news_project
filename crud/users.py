# 本文件是用于 user表的crud 操作数据库
# 用户的操作：有账号则直接登录，没有账号的先注册 然后就可以直接登录了
# 直接在路由层提交事务了 - 既保持 CRUD 的可组合性，又保证事务原子性。

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
import secrets

from starlette import status

from models.users import User, UserToken
from schemas.users import UserInfoReq, UpdateUserDataReq
from utils.security import get_hash_password, verify_password


# 根据用户名查询数据库 返回用户的信息
async def get_userinfo_by_username(db:AsyncSession,username:str):
    stmt=select(User).where(User.username==username)
    result=await db.execute(stmt)
    return result.scalar_one_or_none()


# 如果没有用户则创建用户
async def create_user_if_not_exist(db:AsyncSession,user:UserInfoReq):
    # 要先加密用户的密码 然后才能加进数据库
    hashed_pwd = get_hash_password(user.password)

    # 赋值给orm实例
    new_user=User(username=user.username,password=hashed_pwd)
    db.add(new_user)

    try:
        await db.flush()  # 发送INSERT获取自增ID，但不提交事务
        await db.refresh(new_user)
        return new_user
    except IntegrityError:
        # IntegrityError - 完整性约束违反异常
        # await db.rollback()
        raise ValueError('用户已存在')
    except Exception as e:
        await db.rollback()
        # logger.error(f"创建用户失败: {e}", exc_info=True)
        raise RuntimeError('注册失败，请稍后重试')


# 生成用户的token 用secrets
async def create_token(db:AsyncSession,userId:int):
    # 创建token => 限制时间 => 查询该用户是否有token 有则更新，无则新建

    # token=str(uuid.uuid4())  # uuid.uuid4() 返回的是一个 UUID 对象，而不是字符串。
    # 由于py官方不推荐使用uuid 作为token
    # 所以 我使用了官方推荐的secrets
    token = secrets.token_urlsafe(32) # 生成 URL 安全的随机 Token（32字节 → 43字符 base64url）
    expires_at = datetime.now(timezone.utc) + timedelta(days=7) # ← 核心：当前时间 + 7天

    stmt=select(UserToken).where(UserToken.user_id==userId)
    result=await db.execute(stmt)
    is_existing_token=result.scalar_one_or_none()

    # 如果该用户已经有token
    if is_existing_token:
        # 直接修改 ORM 实例属性，SQLAlchemy 会在 flush/commit 时自动生成 UPDATE
        is_existing_token.expires_at=expires_at
        is_existing_token.token=token

        await db.flush()
        return is_existing_token
    else:
        #  用户不存在token 则创建
        new_token=UserToken(
            user_id=userId,
            token=token,
            expires_at=expires_at
        )
        # 新增操作 - 用flush()
        db.add(new_token)
        await db.flush()
        await db.refresh(new_token)
        return new_token



# 校验密码
async def verify_pwd(db:AsyncSession,pwd:str,userId:int):
    # 通过用户id 得到密码 => 校验密码是否正确
    stmt=select(User.password).where(User.id==userId)
    result=(await db.execute(stmt)).scalar_one()

    # 校验密码 返回结果
    return verify_password(pwd,result)


# 校验token是否有效、是否过期-401 => 都通过就用外键userid 得到当前的用户信息
async def get_current_user_by_token(db:AsyncSession,token:str):
    # 根据token获取得到userid
    stmt=select(UserToken).where(UserToken.token==token)
    result=(await db.execute(stmt)).scalar_one_or_none()

    if not result:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='无效的token')

    # 判断是否过期
    now = datetime.now(timezone.utc).replace(tzinfo=None) # 先取 aware UTC，再 .replace(tzinfo=None) 变成 naive UTC
    if result.expires_at < now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='登录已过期，请重新登录')

    # 通过userId 得到当前用户
    query =select(User).where(User.id==result.user_id)
    user=(await db.execute(query)).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='用户不存在')

    return user



# 更新用户信息 => update更新(解包) => 检查是否命中 => 获取更新后的用户返回
async def update_userinfo(db:AsyncSession,userId:int,user:UpdateUserDataReq):
    stmt=update(User).where(User.id==userId).values(**user.model_dump(exclude_none=True,exclude_unset=True))
    result=await db.execute(stmt)

    # rowcount 命中条数
    if result.rowcount==0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='用户不存在')

    # 获取用户最新的数据并返回
    stmt=select(User).where(User.id==userId)
    return (await db.execute(stmt)).scalar_one()


# 修改用户密码
# 校验旧密码是否正确 => 加密密码 => 更新密码
async def update_user_pwd(db:AsyncSession,new_pwd:str,old_pwd:str,userId:int):
    # 校验旧密码
    stmt=select(User.password).where(User.id==userId)
    result=await db.execute(stmt)
    user_pwd=result.scalar_one_or_none()

    is_same=verify_password(old_pwd,user_pwd)
    if not is_same:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='密码不正确')

    # 密码校验成功后 加密新密码
    new_user_pwd=get_hash_password(new_pwd)
    query=update(User).where(User.id==userId).values(password=new_user_pwd)
    res=await db.execute(query)

    # 极端兜底
    if res.rowcount==0:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail='密码修改失败')

