# 本文件是用户模块的 请求响应参数的校验

from typing import Optional
import re
from pydantic import Field, BaseModel, field_validator

from models.users import GenderEnum
from schemas.common import common,BaseCommon

# 用户请求登录数据的校验
class UserInfoReq(BaseModel):
    # pattern=r"^[a-zA-Z0-9_]{2,50}$" 限制仅字母、数字、下划线
    username: str=Field(...,max_length=50,min_length=2,pattern=r"^[a-zA-Z0-9_]{2,50}$", description="用户名")
    password: str=Field(...,max_length=20,min_length=6,description="密码")

    # 3. 密码复杂度自定义校验
    @field_validator("password")
    @classmethod
    def check_password_complexity(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("密码需包含至少一个大写字母")
        if not re.search(r"[a-z]", v):
            raise ValueError("密码需包含至少一个小写字母")
        if not re.search(r"\d", v):
            raise ValueError("密码需包含至少一个数字")
        return v

# userInfo 返回值类型定义
class UserInfoData(BaseCommon):
    id: int
    username: str
    nickname:Optional[str]=None     # ← 允许为空
    bio:Optional[str] = None
    avatar:Optional[str] = None
    gender:Optional[GenderEnum] = GenderEnum.unknown

# 注册/登录成功的响应值data数据
class UserLoginOut(BaseCommon):
    token:str
    userInfo:UserInfoData

# 注册/登录成功响应值类型
class UserLoginResponse(common[UserLoginOut]):
    pass


# 返回用户信息的data
class userInfoOut(BaseCommon):
    userInfo:UserInfoData

# 返回用户信息响应值类型
class UserInfoResponse(common[userInfoOut]):
    pass


# 更新用户信息的可选值
class UpdateUserDataReq(BaseModel):
    nickname: Optional[str] = None  # ← 允许为空
    bio: Optional[str] = None
    avatar: Optional[str] = None
    gender: Optional[GenderEnum] = GenderEnum.unknown
    phone: Optional[str] = None

# 返回更新完后 用户信息响应值类型
class UpdateUserInfoResponse(common[userInfoOut]):
    pass
