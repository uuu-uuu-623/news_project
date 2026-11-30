# 新闻模块的请求和响应值的校验
from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict
from schemas.common import common

class BaseCommon(BaseModel):
    model_config = ConfigDict(
        from_attributes=True, # 允许从 ORM 对象属性直接构造
        # 允许用 snake_case 赋值
        alias_generator=lambda s: ''.join(word.capitalize() if i else word for i, word in enumerate(s.split('_'))),
        # 序列化时自动输出驼峰
        populate_by_name=True,
    )


# Pydantic V2 不会递归自动转换列表内的 ORM 对象：
# 除非 data 的类型注解明确指定为 list[NewsCategoryOut]，
# 否则 Pydantic 会将列表元素视为未知类型，抛出 PydanticSerializationError

class NewsCategoryOut(BaseCommon):
    id: int
    name: str
    sort_order: int
    created_at: datetime
    updated_at: datetime


# 新闻分类列表的返回值
# 流程：
# 1.common中的泛型类型为 list[NewsCategoryOut]
# 2.NewsCategoryOut 配置了from_attributes=True -- 允许从 ORM 对象属性直接构造
# 3.在路由中 会把orm实例给到NewsCategoryOut 然后会批量赋值 最后再返回响应值
class CategoryListResponse(common[list[NewsCategoryOut]]):
    pass



# 新闻列表
# 单个新闻数据基本数据类型
class NewsListItemBase(BaseCommon):
    id: int
    title: str
    content: str
    image: str
    author: str
    category_id: int
    views: int
    publish_time:datetime




# 单个新闻列表内数据类型定义
class NewsListItem(NewsListItemBase):
    description:str



# 获取新闻列表的响应值 data 类型定义
class NewsListOut(BaseCommon):
    list:List[NewsListItem]
    total: int
    page: int
    pageSize: int
    hasMore: bool

# 新闻列表的返回值
class NewsListResponse(common[NewsListOut]):
    pass


# 新闻详情 data类型响应值
# List 是泛型 不指定类型默认List[Any]
# 这里要指定类型
# 这导致 Pydantic 无法在构造阶段对 relatedNews 进行类型校验和 ORM→Pydantic 转换，
# 错误延迟到 FastAPI 响应序列化阶段才暴露。
class NewsDetailOut(NewsListItemBase):
    relatedNews:List[NewsListItemBase]

# 新闻详情的返回值
class NewsDetailResponse(common[NewsDetailOut]):
    pass