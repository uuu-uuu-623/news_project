# 新闻模块的数据库操作
from sqlalchemy import select, func, update, and_
from sqlalchemy.ext.asyncio import AsyncSession

from models.news import NewsCategory,NewsList



# 获取新闻分类列表
async def get_categories(db:AsyncSession,skip: int = 0,limit:int = 50):
    stmt=select(NewsCategory).offset(skip).limit(limit)
    results = await db.execute(stmt)
    # 把查询到的所有结果返回
    return results.scalars().all()


# 获取新闻列表
async def get_news(db:AsyncSession,category_id:int,skip: int = 0,limit:int = 10):
    stmt=(
        select(NewsList)
        .where(NewsList.category_id == category_id)
        .order_by(NewsList.publish_time.desc())  # 可选：按发布时间倒序
        .offset(skip)
        .limit(limit)
    )
    results = await db.execute(stmt)
    return results.scalars().all()

# 使用 聚合函数 得到某个新闻分类下的total值
async def get_news_total(db:AsyncSession,categoryId:int) -> int:
    stmt=select(func.count()).where(NewsList.category_id== categoryId)
    results = await db.execute(stmt)
    # 因为这里只有一个数据 就是总数
    return results.scalar_one()



# 获取新闻详情
async def get_news_detail(db:AsyncSession,newsId:int):
    stmt=select(NewsList).where(NewsList.id==newsId)
    results = await db.execute(stmt)
    return results.scalar_one_or_none()

# 更新新闻详情浏览量
async def update_news_views(db:AsyncSession,newsId:int):
    try:
        # 必须指定更新的字段和计算逻辑
        stmt=update(NewsList).where(NewsList.id==newsId).values(views=NewsList.views + 1)
        res=await db.execute(stmt)
        await db.commit()
        return res.rowcount

    except Exception as e:
        # ⚠️ 发生异常时必须回滚，释放事务锁
        await db.rollback()
        # 将异常向上抛出，交由路由层或全局异常处理器处理
        raise e


# 查询相关推荐新闻
async def get_related_news(db:AsyncSession,newsId:int,categoryId:int,limit:int = 6):
    # 根据newsId 查询相同的分类id的新闻(排除正在看的新闻) 再根据发布时间和浏览量排序
    stmt= (
        select(
            NewsList.id,
            NewsList.title,
            NewsList.content,
            NewsList.image,
            NewsList.author,
            NewsList.category_id,
            NewsList.views,
            NewsList.publish_time,
        )
            .where(and_(
                NewsList.id!=newsId,
                NewsList.category_id==categoryId
            ))
            .order_by(NewsList.publish_time.desc(),NewsList.views.desc())
            .limit(limit)
           )


    related_news = await db.execute(stmt)

    # .scalars().all() 只会返回每行第一列的值
    # .mappings().all() 将每行转为键值对映射（字典）
    return related_news.mappings().all()

    # 在数据库查询中 直接查询对应字段就不用使用 ORM对象手动提取字段
    '''return [
        {
            'id': item.id,
            'title': item.title,
            'content': item.content,
            'image': item.image,
            'author': item.author,
            'category_id': item.category_id,
            'views': item.views,
            'publish_time': item.publish_time,
        } for item in related_news
    ]'''






