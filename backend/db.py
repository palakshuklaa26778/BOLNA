import os
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Text, ForeignKey, DateTime, Index, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./bolna.db')
connect_args={'check_same_thread':False} if DATABASE_URL.startswith('sqlite') else {'pool_pre_ping': True}
engine=create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={'check_same_thread':False} if DATABASE_URL.startswith('sqlite') else {})
SessionLocal=sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase): pass
class User(Base):
 __tablename__='users'
 id:Mapped[int]=mapped_column(primary_key=True)
 email:Mapped[str]=mapped_column(String(320),unique=True,index=True,nullable=False)
 name:Mapped[str]=mapped_column(String(80),nullable=False)
 password_hash:Mapped[str]=mapped_column(String(512),nullable=False)
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),nullable=False)
 is_admin:Mapped[bool]=mapped_column(Boolean,default=False,nullable=False)
 is_active:Mapped[bool]=mapped_column(Boolean,default=True,nullable=False)
class Session(Base):
 __tablename__='sessions'
 token_hash:Mapped[str]=mapped_column(String(64),primary_key=True)
 user_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True,nullable=False)
 expires_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),index=True,nullable=False)
class Entry(Base):
 __tablename__='entries'
 id:Mapped[int]=mapped_column(primary_key=True)
 user_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True,nullable=False)
 title:Mapped[str]=mapped_column(String(300),default='',nullable=False)
 content:Mapped[str]=mapped_column(Text,nullable=False)
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),nullable=False)
 updated_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),nullable=False,index=True)
 analysis_json:Mapped[str|None]=mapped_column(Text,nullable=True)
Index('ix_entries_user_updated',Entry.user_id,Entry.updated_at)
