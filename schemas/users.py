# 本文件是用户模块的 请求响应参数的校验
import enum
from datetime import datetime
from typing import Optional

from pydantic import Field

from models.users import GenderEnum
from schemas.common import common,BaseCommon

# 用户请求登录数据的校验
class UserInfoReq(BaseCommon):
    username: str=Field(...,max_length=20,min_length=2, description="用户名")
    password: str=Field(...,max_length=20,min_length=6,description="密码")


# userInfo 返回值类型定义
class UserInfoData(BaseCommon):
    id: int
    username: str
    nickname:Optional[str]=None     # ← 允许为空
    bio:Optional[str] = None
    avatar:Optional[str] = None
    gender:Optional[GenderEnum] = None

# 注册成功的响应值data数据
class UserLoginOut(BaseCommon):
    token:str
    userInfo:UserInfoData

# 注册成功的 响应值类型
class UserLoginResponse(common[UserLoginOut]):
    pass
