# 本文件为收藏模块的 数据层
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, and_, delete, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from models.collect import Favorite
from models.news import NewsList


# 检查新闻的收藏状态
# 检查用户是否收藏过该新闻 => 响应最终结果
async def check_news_collection(db:AsyncSession,news_id:int,user_id:int):
    stmt=select(Favorite).where(
        and_(
            Favorite.news_id==news_id,
            Favorite.user_id==user_id
        )
    )
    result=await db.execute(stmt)
    return result.scalar_one_or_none() is not None


# 添加新闻收藏
#  构建orm实例对象 => db.add()
async def add_news_collection(db:AsyncSession,news_id:int,user_id:int):
    fav=Favorite(
        news_id=news_id,
        user_id=user_id,
        created_at=datetime.now(timezone.utc)
    )
    db.add(fav)

    try:
        await db.flush()
        await db.refresh(fav)
    except IntegrityError:
        # IntegrityError 这个异常必须在这里处理
        await db.rollback()
        raise ValueError('收藏已存在')

    return fav


# 取消新闻收藏
async def remove_news_collection(db:AsyncSession,news_id:int,user_id:int):
    stmt=delete(Favorite).where(
        and_(
            Favorite.news_id==news_id,
            Favorite.user_id==user_id
        )
    )
    res=await db.execute(stmt)
    if res.rowcount==0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='找不到收藏记录')


# 获取收藏新闻的列表
# 联表查询 => 响应值
async def get_news_collection_list(db:AsyncSession,user_id:int,skip:int=0,limit:int=10):
    # 获取用户的收藏总数
    stmt=select(func.count()).where(Favorite.user_id==user_id)
    result=await db.execute(stmt)
    total=result.scalar_one()

    # 给 Favorite 起别名
    # fav = aliased(Favorite)

    # 联表查询 得到新闻列表+收藏数据
    # 根据收藏时间排序
    query=(select(NewsList,Favorite.id,Favorite.created_at)
           .join(Favorite,Favorite.news_id==NewsList.id)
           .order_by(Favorite.created_at.desc())
           .offset(skip).limit(limit)
          )
    res=await db.execute(query)
    collect_list=res.all()

    return total,collect_list



# 批量取消收藏新闻 (删除数据库操作)
async def batch_del_news_collection(db:AsyncSession,news_ids:list[int],user_id:int):
    stmt=delete(Favorite).where(
        and_(
            Favorite.user_id==user_id,
            Favorite.news_id.in_(news_ids)
        )
    )
    res=await db.execute(stmt)

    return res.rowcount


