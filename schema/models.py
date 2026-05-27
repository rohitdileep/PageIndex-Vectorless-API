from schema.db_utils import Base
from sqlalchemy import Column , Integer , String , TIMESTAMP, func 

class user(Base):
    __tablename__ ="users"
    id = Column(Integer , primary_key=True , index = True)
    session_id = Column(String)
    question = Column(String)
    answer = Column(String)
    created_at = Column(TIMESTAMP(timezone=True),server_default=func.now(),nullable=False)
