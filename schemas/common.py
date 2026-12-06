# 公共的返回值参数
import re
from datetime import datetime
from typing import Generic, TypeVar, Optional,Annotated
from pydantic import BaseModel, Field,ConfigDict,AfterValidator

# 泛型 T
T = TypeVar("T")

# 所有类的公共配置
class BaseCommon(BaseModel):
    model_config = ConfigDict(
        from_attributes=True, # 允许从 ORM 对象属性直接构造
        # 允许用 snake_case 赋值
        alias_generator=lambda s: ''.join(word.capitalize() if i else word for i, word in enumerate(s.split('_'))),
        # 序列化时自动输出驼峰
        populate_by_name=True,
    )


# 返回值公共参数
class common(BaseModel,Generic[T]):
    code: int=Field(default=200, description="业务状态码")
    msg: str=Field(default="success", description="提示信息")
    data:Optional[T]=None


    # cls 就是 common 这个类。
    # 当子类继承并重写时，cls 会自动变为子类，而非父类 common。

    @classmethod
    def success(cls, data: T = None, msg: str = "success") -> "common[T]":
        return cls(code=200, msg=msg, data=data)

    @classmethod
    def fail(cls, code: int = 400, msg: str = "操作失败", data: T = None) -> "common[T]":
        return cls(code=code, msg=msg, data=data)



# 通用密码校验
def _check_password_complexity(v: str) -> str:
    """密码复杂度校验：必须同时包含大写字母、小写字母和数字"""
    if not re.search(r"[A-Z]", v):
        raise ValueError("密码需包含至少一个大写字母")
    if not re.search(r"[a-z]", v):
        raise ValueError("密码需包含至少一个小写字母")
    if not re.search(r"\d", v):
        raise ValueError("密码需包含至少一个数字")
    return v

# 通用密码类型：6-20位 + 大小写字母 + 数字
Password = Annotated[
    str,
    Field(min_length=6, max_length=20, description="密码"),
    AfterValidator(_check_password_complexity),
]


# 收藏模块和浏览历史模块和新闻模块 公共的参数
class CommonNewsItemData(BaseCommon):
    id: int
    title: str
    content: str
    image: str
    author: str
    category_id: int
    views: int
    publish_time: datetime
