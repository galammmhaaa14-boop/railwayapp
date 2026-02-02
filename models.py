from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import datetime
import enum
import os

# Database URL - Use SQLite for local MVP testing if DATABASE_URL not set
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dot_app.db")

# Railway/Heroku sometimes use postgres:// which SQLAlchemy deprecated in favor of postgresql://
if SQLALCHEMY_DATABASE_URL and SQLALCHEMY_DATABASE_URL.startswith("postgres://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class UserRole(str, enum.Enum):
    USER = "user"
    DRIVER = "driver"
    ADMIN = "admin"

class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    PICKED_UP = "picked_up"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default=UserRole.USER)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    driver_profile = relationship("Driver", back_populates="user", uselist=False)
    orders = relationship("Order", back_populates="customer", foreign_keys="Order.user_id")

class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    national_id = Column(String)
    national_id_image_url = Column(String)
    is_approved = Column(Boolean, default=False)
    is_online = Column(Boolean, default=False)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)

    user = relationship("User", back_populates="driver_profile")
    orders = relationship("Order", back_populates="driver", foreign_keys="Order.driver_id")

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    
    pickup_lat = Column(Float)
    pickup_lng = Column(Float)
    pickup_address = Column(String, nullable=True)
    
    dropoff_lat = Column(Float)
    dropoff_lng = Column(Float)
    dropoff_address = Column(String, nullable=True)
    
    status = Column(String, default=OrderStatus.PENDING)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    customer = relationship("User", back_populates="orders", foreign_keys=[user_id])
    driver = relationship("Driver", back_populates="orders", foreign_keys=[driver_id])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
