# 本文件为收藏模块的 请求响应数据类型定义文件
from datetime import datetime

from pydantic import Field

from schemas.common import BaseCommon, common, CommonNewsItemData


# 检查收藏状态的返回值类型
class CheckCollect(BaseCommon):
    is_favorite:bool

class CheckCollectResponse(common[CheckCollect]):
    pass


# 新增收藏的返回值类型定义
# data
class AddCollectionOut(BaseCommon):
    id:int
    user_id:int
    news_id:int
    created_at:datetime

class AddCollectionResponse(common[AddCollectionOut]):
    pass


# 取消收藏
class RemoveCollectionResponse(common[None]):
    pass


# 获取收藏列表
# list 数组存放的是收藏的新闻列表
# 每个新闻列表item存放
# 1.收藏的新闻(CommonNewsItemData)
# 2.收藏id 收藏时间
class FavoriteCollectionListItem(CommonNewsItemData):
    favorite_id: int
    favorite_time: datetime

# data响应值
class FavoriteCollectionListOut(BaseCommon):
    list:list[FavoriteCollectionListItem]
    total:int # 收藏总数
    has_more:bool

class FavoriteCollectionListRes(common[FavoriteCollectionListOut]):
    pass


# 批量取消收藏
# 请求批量取消收藏的数组
class BatchDelList(BaseCommon):
    news_ids:list[int] = Field(...,min_length=1, alias='newsIds')

# data 响应值
class FavoriteCollectionBatchDelOut(BaseCommon):
    count:int

class FavoriteCollectionBatchDelRes(common[FavoriteCollectionBatchDelOut]):
    pass
