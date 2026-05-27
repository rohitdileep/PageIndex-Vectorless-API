from sqlalchemy.orm import Session 
from schema.models import user
from schema.db_schema import db_base

def create_user(db : Session , user_data : db_base):
    session_id = user_data.session_id
    question = user_data.question
    answer = user_data.answer
    try:
        db_user = user(session_id = session_id, question = question, answer = answer)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except Exception as e:
        db.rollback()
        raise ValueError(f"Error creating user record: {str(e)}")

def get_user_by_session_id(db : Session , session_id : str):
    records =  db.query(user).filter(user.session_id == session_id).order_by(user.created_at.desc()).all()
    messages = []
    for record in records:
        messages.extend([{"role" : "user" , "content" : record.question } ,
                        {"role" : "assistant" , "content" : record.answer}])
    return messages , records





   
