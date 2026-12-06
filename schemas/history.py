# 本文件为浏览历史模块的 请求响应数据类型定义文件
from datetime import datetime

from pydantic import Field

from schemas.common import BaseCommon, common, CommonNewsItemData


# 添加浏览记录
class AddHistoryReq(BaseCommon):
    news_id:int=Field(...,alias="newsId")

# 添加浏览记录的data响应值
class AddHistoryOut(BaseCommon):
    id:int
    user_id:int
    news_id:int
    view_time:datetime

# 响应值
class AddHistoryRes(common[AddHistoryOut]):
    pass


# 获取浏览历史列表
class ListItem(CommonNewsItemData):
    his_id:int
    view_time: datetime

# data响应值
class HistoryListData(BaseCommon):
    list:list[ListItem]
    total:int
    has_more:bool

class HistoryListRes(common[HistoryListData]):
    pass


# 批量删除
# 批量删除请求参数
class BatchDelHistoryReq(BaseCommon):
    his_ids:list[int]=Field(...,min_length=1,alias="hisIds")

# data响应值
class BatchDelHistoryOut(BaseCommon):
    count:int

class BatchDelHistoryRes(common[BatchDelHistoryOut]):
    pass