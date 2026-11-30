# 公共的返回值参数
from typing import Generic, TypeVar, Optional
from pydantic import BaseModel, Field

# 泛型 T
T = TypeVar("T")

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

