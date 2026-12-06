# 本文件为 浏览历史模块的路由
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud.history import add_history_record, get_history_record_list, batch_del_history
from dependancies.auth import auth
from models.users import User
from schemas.common import CommonNewsItemData
from schemas.history import AddHistoryRes, AddHistoryReq, HistoryListRes, BatchDelHistoryRes, BatchDelHistoryReq

router=APIRouter(prefix="/api/history", tags=["浏览历史模块"])

# 添加浏览历史记录
# 前端携带token和新闻id => 校验登陆是否有效 => add进浏览历史表 => 提交事务 => 返回响应值
@router.post("/add",name='添加浏览记录',response_model=AddHistoryRes)
async def add_history(
    payload:AddHistoryReq,
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    history= await add_history_record(db,payload.news_id,user.id)
    await db.commit()

    return AddHistoryRes(data={
        'id': history.id,
        'user_id': history.user_id,
        'news_id': history.news_id,
        'view_time': history.view_time,
    })


# 获取浏览历史列表
# 前端携带token和分页数据 => 校验登陆是否有效 => 查询该用户浏览历史总数、联表查询浏览的新闻 => 返回响应值
@router.get('/list',name='获取浏览历史列表',response_model=HistoryListRes)
async def get_history_list(
    page: int = Query(default=1,ge=1),
    page_size: int = Query(default=10,ge=1,le=100,alias='pageSize'),
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    offset=(page-1)*page_size
    total,his_list=await get_history_record_list(db,user.id,offset,page_size)

    # 现在his_list是一个数据库返回的命中对象 不可以直接赋给list
    # 所以要把历史列表 转成字典
    history_list=({
        **CommonNewsItemData.model_validate(h_list).model_dump(),
        'his_id':h_id,
        'view_time':v_time
    } for h_list,h_id,v_time in his_list)


    return HistoryListRes(data={
        'list':history_list,
        'total':total,
        'has_more':False,
    })


# 批量删除浏览记录 单选/多选/全选 都走这个接口
# 前端携带token和浏览历史id数组 => 校验登陆是否有效 => 校验id数组是否有效 => 批量删除 => 提交事务 => 返回响应值
@router.delete('/batch',name='批量删除浏览历史',response_model=BatchDelHistoryRes)
async def batch_delete_history(
    payload:BatchDelHistoryReq,
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    # 数组去重
    ids=list(dict.fromkeys(payload.his_ids))
    count= await batch_del_history(db,user.id,ids)
    await db.commit()

    return BatchDelHistoryRes(data={'count':count})
