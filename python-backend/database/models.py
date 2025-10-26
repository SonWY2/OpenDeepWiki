import enum
from sqlalchemy import (
    create_engine,
    Column,
    String,
    DateTime,
    BigInteger,
    Boolean,
    Integer,
    Enum,
    Text,
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class WarehouseStatus(enum.Enum):
    Pending = "Pending"
    Processing = "Processing"
    Completed = "Completed"
    Failed = "Failed"


class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(String, primary_key=True)
    organization_name = Column(String, nullable=False)
    name = Column(String, nullable=False)
    description = Column(String)
    address = Column(String, nullable=False)
    git_user_name = Column(String)
    git_password = Column(String)
    email = Column(String)
    type = Column(String)
    branch = Column(String)
    status = Column(Enum(WarehouseStatus), default=WarehouseStatus.Pending)
    error = Column(Text)
    version = Column(String)
    is_embedded = Column(Boolean, default=False)
    is_recommended = Column(Boolean, default=False)
    classify = Column(String)  # Assuming ClassifyType is a string representation
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    user_id = Column(String)
    enable_sync = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True)
    warehouse_id = Column(String, nullable=False)
    last_update = Column(DateTime(timezone=True), default=func.now())
    description = Column(Text)
    like_count = Column(BigInteger, default=0)
    comment_count = Column(BigInteger, default=0)
    git_path = Column(String, nullable=False)
    status = Column(Enum(WarehouseStatus), default=WarehouseStatus.Pending)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
