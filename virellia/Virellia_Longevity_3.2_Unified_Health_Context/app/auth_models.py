from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime, timezone
from .database import Base

class AccountRecord(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(254), unique=True, index=True, nullable=False)
    display_name = Column(String(100), nullable=False, default="")
    password_hash = Column(String(256), nullable=False)
    preferred_language = Column(String(5), nullable=False, default="ru")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
