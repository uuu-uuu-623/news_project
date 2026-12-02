# 本文件为 新闻分类的路由
from fastapi import APIRouter,Depends,Query,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_db
# 注意别同名
from crud.news import get_categories as fetch_categories, get_news, get_news_total, \
    get_news_detail as fetch_news_detail, update_news_views,get_related_news
from schemas.news import CategoryListResponse,NewsListResponse,NewsDetailResponse


# 模块化路由
router = APIRouter(prefix='/api/news', tags=['新闻模块'])

# 获取新闻分类列表
@router.get('/categories',name='获取新闻分类列表')
async def get_categories_list(skip: int = 0, limit: int = 50,db:AsyncSession=Depends(get_db)):
    categories=await fetch_categories(db=db,skip=skip,limit=limit)
    return CategoryListResponse(data=categories)


# 获取新闻列表
@router.get('/list',name='获取新闻列表')
async def get_news_list(
    category_id: int = Query(...,alias='categoryId'),
    page: int = Query(1,ge=1),
    page_size: int = Query(10,alias='pageSize',ge=1, le=50),
    db:AsyncSession=Depends(get_db)
):
    offset = (page - 1) * page_size
    news_list = await get_news(db,category_id,offset,page_size)
    total = await get_news_total(db,category_id)
    has_more = offset + len(news_list) < total
    res={
        "list":news_list, # 这里是 List 类型
        "total":total,
        "page":page,
        "pageSize":page_size,
        "hasMore":has_more
    }
    return NewsListResponse(data=res)


# 获取新闻详情
@router.get('/detail',name='获取新闻详情')
async def get_news_detail(
    news_id: int = Query(...,alias='id'),
    db:AsyncSession=Depends(get_db)
):
    det=await fetch_news_detail(db,news_id)
    if not det:
        raise HTTPException(
            status_code=404,
            detail='未找到新闻'
        )

    res=await update_news_views(db,news_id)
    await db.commit()

    # 2. 判断是否成功（rowcount 为 0 说明 WHERE 条件没匹配到，即新闻不存在）
    if res == 0 :
        raise HTTPException(status_code=404, detail="未找到该新闻，更新失败")

    # 查询得到相关推荐新闻
    related_news=await get_related_news(db,news_id,det.category_id)


    res={
        "id":det.id,
        "title":det.title,
        "content":det.content,
        "categoryId":det.category_id,
        "image":det.image,
        "author":det.author,
        "publish_time":det.publish_time,
        "views":det.views,
        "relatedNews":related_news
    }
    return NewsDetailResponse(data=res)

