# 本文件为 浏览历史模块的数据库操作
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, and_, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from models.history import History
from models.news import NewsList


# 添加浏览历史
# 判断表中是否有这条记录 有则更新时间 没有则添加
async def add_history_record(db: AsyncSession,news_id:int,user_id:int):
    stmt=select(History).where(
        and_(
            History.news_id == news_id,
            History.user_id == user_id
        )
    )
    res_history=(await db.execute(stmt)).scalar_one_or_none()

    if not res_history:
        # 没有则新增
        his = History(
            news_id=news_id,
            user_id=user_id,
            view_time=datetime.now(timezone.utc),
        )
        db.add(his)
        await db.flush()
        await db.refresh(his)
        return his
    else:
        # 有则更新时间 res_history 为查询到的数据库数据
        res_history.view_time = datetime.now(timezone.utc)
        return res_history


# 获取浏览历史列表
# 查询该用户浏览历史总数、联表查询浏览的新闻 => 返回响应值
async def get_history_record_list(db: AsyncSession,user_id:int,skip:int,limit:int):
    # 查询总数
    stmt=select(func.count()).where(History.user_id == user_id)
    total=(await db.execute(stmt)).scalar_one()

    # 联表查询浏览数据
    query=(select(NewsList,History.id,History.view_time)
           .join(History,History.news_id==NewsList.id)
           .order_by(History.view_time.desc())
           .offset(skip)
           .limit(limit)
          )

    res=(await db.execute(query)).all()
    return total,res


# 批量删除
# id是否有效 => 批量删除 => 提交事务 => 返回响应值
async def batch_del_history(db: AsyncSession,user_id:int,his_ids:list[int]):
    stmt=select(History).where(
        and_(History.id.in_(his_ids),History.user_id == user_id))

    existing=(await db.execute(stmt)).scalars().all()
    if not existing:
        # 无效id
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='未找到浏览历史')

    query=delete(History).where(
        and_(History.id.in_(his_ids),
            History.user_id == user_id))

    res=await db.execute(query)

    return res.rowcount


