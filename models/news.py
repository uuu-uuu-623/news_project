# 新闻模块的模型类
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String, Integer, func, Text, ForeignKey, Index
from config.db_conf import Base
from sqlalchemy.orm import Mapped, mapped_column

# 新闻模块的公共字段
class news_common(Base):
    # 【关键】声明为抽象类，不生成独立表
    __abstract__ = True
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(),
        server_default=func.now(),
        comment='创建时间'
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(),
        onupdate=datetime.now(),
        server_default=func.now(),
        server_onupdate=func.now(),  # 推荐：数据库端更新默认值
        comment='更新时间'
    )

# 新闻分类 模块
class NewsCategory(news_common):
    __tablename__ = 'news_category'
    id :Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True,comment='分类id')
    name:Mapped[str] = mapped_column(String(50),unique=True,nullable=False,comment='分类名称')
    sort_order:Mapped[int]=mapped_column(Integer,default=0,nullable=False,comment='分类排序顺序')

    def __repr__(self):
        return f'<News(id={self.id},title={self.name})>'



# 新闻列表模块
class NewsList(news_common):
    __tablename__ = 'news'

    # 重要：创建索引 => 提高查询速度 (把常用的查询条件创建索引)
    __table_args__ = (
        Index('fk_news_category_idx','category_id'),
        Index('idx_publish_time', 'publish_time')
    )

    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment='新闻id')
    title:Mapped[str]=mapped_column(String(255),nullable=False,comment='新闻标题')
    description:Mapped[Optional[str]]=mapped_column(String(500),nullable=True,comment='新闻简介')
    content:Mapped[str]=mapped_column(Text,nullable=False,comment='新闻内容')
    image:Mapped[Optional[str]]=mapped_column(String(255),nullable=True,comment='封面图片url')
    author:Mapped[Optional[str]]=mapped_column(String(50),nullable=True,comment='作者')
    category_id:Mapped[int]=mapped_column(Integer,ForeignKey('new_category.id'),nullable=False,comment='新闻分类id')
    views:Mapped[int]=mapped_column(Integer,nullable=False,comment='浏览量')
    publish_time:Mapped[datetime]=mapped_column(DateTime,default=datetime.now,nullable=False,comment='发布时间')

    def __repr__(self):
        return f'<News(id={self.id},title={self.title},views={self.views})>'