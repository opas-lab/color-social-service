from entities.base_model import BaseModel
from entities.database import Base
from sqlalchemy import Column, String


class Friend(Base, BaseModel):
    __tablename__ = "friend"

    user_id = Column(String(255), primary_key=True)
    friend_id = Column(String(255), primary_key=True)
    notes = Column(String(255))
