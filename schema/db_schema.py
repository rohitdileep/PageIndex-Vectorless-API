from typing import List,  Optional
from pydantic import BaseModel, Field 

class db_base(BaseModel):
    id: Optional[int] = None
    session_id : str 
    question : str 
    answer : str
    class Config:
        from_attributes = True 

