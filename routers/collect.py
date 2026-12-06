# 本文件为收藏模块的路由
from idlelib.query import Query

from fastapi import APIRouter, Query, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_conf import get_db
from crud.collect import check_news_collection, add_news_collection, remove_news_collection, get_news_collection_list, \
    batch_del_news_collection
from dependancies.auth import auth
from models.users import User
from schemas.collect import CheckCollectResponse, AddCollectionResponse, RemoveCollectionResponse, \
    FavoriteCollectionListRes, FavoriteCollectionBatchDelRes, BatchDelList
from schemas.common import CommonNewsItemData

router = APIRouter(prefix='/api/favorite',tags=['收藏模块'])


# 检查收藏状态
# 前端携带token和newsId => 验证用户是否登录 => 检查用户是否收藏过该新闻 => 响应最终结果
@router.get('/check',name='检查新闻的收藏状态',response_model=CheckCollectResponse)
async def check_collection(
    news_id:int=Query(...,alias='newsId'),
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    is_collect=await check_news_collection(db, news_id, user.id)
    return CheckCollectResponse(data={'is_favorite':is_collect})


# 添加收藏
# 前端携带token和newsId => 验证用户是否登录 => 构建orm实例对象 => db.add() => 提交事务 and refresh
@router.post('/add',name='添加收藏',response_model=AddCollectionResponse)
async def add_collection(
    news_id:int=Query(...,alias='newsId'),
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    fav=await add_news_collection(db, news_id, user.id)
    try:
        await db.commit()
    except ValueError as v:
        # IntegrityError 已经在 service 层 rollback 过了
        # 这里不需要再 rollback，session 已经是干净的新事务起点
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(v))
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

    return AddCollectionResponse(data={
        'id':fav.id,
        'user_id':fav.user_id,
        'news_id':fav.news_id,
        'created_at':fav.created_at,
    })


# 取消收藏
# 前端携带token和newsId => 验证用户是否登录 => delete => 提交事务
@router.delete('/remove',name='取消收藏',response_model=RemoveCollectionResponse)
async def remove_collection(
    news_id:int=Query(...,alias='newsId'),
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    await remove_news_collection(db, news_id, user.id)
    await db.commit()
    return RemoveCollectionResponse(data=None)



# 获取收藏列表
# 前端携带token => 校验用户是否登录 => 联表查询 => 响应值
@router.get('/list',name='获取收藏的新闻列表',response_model=FavoriteCollectionListRes)
async def get_collection_list(
    page:int=Query(default=1,ge=1,alias='page'),
    page_size:int=Query(default=10,ge=1,le=50,alias='pageSize'),
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    skip=(page-1)*page_size
    total,collect_list=await get_news_collection_list(db,user.id,skip,page_size)
    has_more=page*page_size<total

    # 把collect_list转成字典
    # 这里的news 是命中的每行row对象的列表
    # 转成字典 更建议用pydantic中的 model.dump
    # 但是这里news是row对象列表 直接__dict__会导致 包含 _sa_instance_state 等 SQLAlchemy 内部属性，序列化时会报错或泄露脏数据
    # 所以要先用model_validate 先过滤清洗一遍 再使用model.dump 转成字典
    col_list=({
        **CommonNewsItemData.model_validate(news).model_dump(),
        'favorite_id': favorite_id,
        'favorite_time': favorite_time,
    } for news,favorite_id,favorite_time in collect_list)


    return FavoriteCollectionListRes(data={
        'list':col_list,
        'total':total,
        'has_more':has_more,
    })



# 批量删除
# 前端携带token和新闻id数组 => 校验登陆是否有效 => 批量删除 => 提交事务 => 返回响应值
@router.delete('/batch',name='批量取消收藏',response_model=FavoriteCollectionBatchDelRes)
async def batch_delete_collection(
    news_id_list:BatchDelList,
    user:User=Depends(auth),
    db:AsyncSession=Depends(get_db)
):
    # 先判断news_ids是否为空 在 BatchDelList 中已判断

    # news_ids数组去重
    # 先转为字典 再转为list数组
    ids=list(dict.fromkeys(news_id_list.news_ids))
    rowcount= await batch_del_news_collection(db,ids,user.id)
    # 是否有命中
    if rowcount==0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='未找到相关新闻')

    await db.commit() #提交事务
    return FavoriteCollectionBatchDelRes(data={'count':rowcount})





