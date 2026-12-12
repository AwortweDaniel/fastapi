from sqlalchemy import TIMESTAMP, Column, Integer, String, Boolean, ForeignKey
from .database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

class Post(Base):
    __tablename__ = "posts"

    id: int = Column(Integer, primary_key=True, index=True, nullable=False)
    title: str = Column(String, index=True, nullable=False)
    context: str = Column(String, nullable=False)
    published: bool = Column(Boolean, server_default="FALSE", nullable=False)
    created_at: TIMESTAMP = Column(TIMESTAMP, server_default=text('now()'), nullable=False)
    owner_id: int = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    owner = relationship("User")


class User(Base):
    __tablename__ = "users"

    id: int = Column(Integer, primary_key=True, index=True, nullable=False)
    email: str = Column(String, unique=True, index=True, nullable=False)
    password: str = Column(String, nullable=False)
    username: str = Column(String, unique=True, index=True, nullable=False)
    phone_number: str = Column(String, nullable=False)
    is_active: bool = Column(Boolean, server_default="TRUE", nullable=False)
    created_at: TIMESTAMP = Column(TIMESTAMP, server_default=text('now()'), nullable=False)
    # owner = relationship("Post", back_populates="owner")


class Vote(Base):
    __tablename__ = "votes"

    user_id: int = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    post_id: int = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)

    