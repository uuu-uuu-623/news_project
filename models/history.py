from sqlalchemy import Integer, ForeignKey, Index, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

from config.db_conf import Base


class History(Base):
    __tablename__ = "history"

    __table_args__ = (
        Index("fk_history_news_idx", "news_id"),
        Index("fk_history_user_idx", "user_id"),
        Index("idx_view_time", "view_time"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="历史ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False, comment="用户ID")
    news_id: Mapped[int] = mapped_column(Integer, ForeignKey("news.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False, comment="新闻ID")
    view_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default="CURRENT_TIMESTAMP", comment="浏览时间")

