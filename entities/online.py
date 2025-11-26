from entities.base_model import BaseModel
from entities.database import Base
from sqlalchemy import Column, DateTime, String, func


class Online(Base, BaseModel):
    __tablename__ = "online"

    user_id = Column(String(255), primary_key=True)
    heart_beat = Column(DateTime, default=func.now())
