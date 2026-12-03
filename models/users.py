# 本文件用于用户信息相关的数据库orm
import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, func, Integer, String, Enum, Index, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from config.db_conf import Base


class UserCommon(Base):
    __abstract__ = True
    created_at:Mapped[datetime]=mapped_column(
        DateTime,
        nullable=False,
        # 下面的default 适合一起出现
        default=datetime.now,
        server_default=func.now(),
        comment='创建时间'
    )


# 用户表中的性别枚举类
class GenderEnum(str, enum.Enum):
    male='male'
    female='female'
    unknown='unknown'

# 用户表 - 用户信息的orm
class User(UserCommon):
    __tablename__ = 'user'

    # 索引
    # __table_args__ = (
    #     Index('phone_UNIQUE','phone'),
    #     Index('username_UNIQUE', 'username')
    # )

    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment='用户id')
    username:Mapped[str]=mapped_column(String(50),nullable=False,unique=True,comment='用户名')
    password:Mapped[str]=mapped_column(String(255),nullable=False,comment='密码')
    nickname:Mapped[Optional[str]]=mapped_column(String(50),nullable=True,comment='昵称')
    avatar:Mapped[Optional[str]]=mapped_column(String(255),nullable=True,comment='头像')
    gender:Mapped[Optional[GenderEnum]]=mapped_column(Enum(GenderEnum),nullable=True,default=GenderEnum.unknown,comment='性别')
    bio:Mapped[Optional[str]]=mapped_column(String(500),nullable=True,comment='个人简介')
    phone:Mapped[Optional[str]]=mapped_column(String(20),nullable=True,unique=True,comment='手机号')
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
        server_default=func.now(),
        onupdate=datetime.now,
        comment='更新时间'
    )


# 用户token表
class UserToken(UserCommon):
    __tablename__ = 'user_token'

    # 索引
    __table_args__ = (
        Index('fk_user_token_user_idx','user_id'),
    )

    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment='token表id')
    user_id:Mapped[int]=mapped_column(Integer,ForeignKey('user.id'),nullable=False,comment='用户id')
    token:Mapped[str]=mapped_column(String(255),nullable=False,unique=True,comment='token')
    expires_at:Mapped[datetime]=mapped_column(DateTime,nullable=False)



