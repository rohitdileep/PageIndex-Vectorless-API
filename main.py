from fastapi import FastAPI, HTTPException, Depends 
from pydantic import BaseModel, Field
from typing import Optional
from uuid import uuid4
from vectorless_rag import ask_que
from schema.db_schema import db_base
from schema.db_service import create_user , get_user_by_session_id
from schema.db_utils import get_db
from sqlalchemy.orm import Session
import logging 

## Setting Up Logger ##
logging.basicConfig(handlers = [ logging.FileHandler(filename='logs/app.log'), logging.StreamHandler() ] , level = logging.INFO , format = '%(asctime)s - %(levelname)s - %(message)s')
logger =logging.getLogger(__name__)

app = FastAPI()

## Pydantic models for Post request
class UserQuery(BaseModel):
    user_question : str = Field(... , description = 'Question from the user')
    session_id : Optional[str] = Field(None , description = "Session ID for tracking user interactions ")

## Pydantic model for updating session ID
class SessionIDUpdate(BaseModel):
    new_session_id : str = Field(... , description = "New session ID to replace the existing one")

## Health Check Endpoint
@app.get('/health')
def health_check():
    return {"status": 'ok'}

## Endpoint for user question ##
@app.post('/ask')
async def ask_question(user_query : UserQuery , db : Session = Depends(get_db)):
    question = user_query.user_question
    session_id = user_query.session_id or str(uuid4())
    try:
        answer = await ask_que(question)
        create_user(db = db , user_data = db_base(session_id  = session_id , question = question , answer = answer) )
        logger.info(f"Answer generated and stored for session ID: {session_id}")
        return { session_id : session_id , "answer" : answer}
    except Exception as e:
        logger.error(f"Error processing the question: {str(e)}")
        raise HTTPException(status_code = 500 , 
        detail = f"Error processing the question: {str(e)}")
    
## Endpoint to retrieve chat history for a session ID ##
@app.get('/history/{session_id}')
async def get_history(session_id : str , db : Session = Depends(get_db)):
    try:
        messages , _= get_user_by_session_id(db = db , session_id = session_id)
        logger.info(f"Retrieving history for session ID: {session_id}")
        return {"session_id" : session_id , "messages" : messages}
    except Exception as e:
        logger.error(f"Error retrieving history: {str(e)}")
        raise HTTPException(status_code = 500 , 
        detail = f"Error retrieving history: {str(e)}")
    
## Endpoint to clear chat history for a session ID ##
@app.delete('/clear_chat/{session_id}')
def delete_chat(session_id : str , db : Session = Depends(get_db)):
    _ , records  = get_user_by_session_id(db = db , session_id = session_id)
    if not records:
        raise HTTPException(status_code = 404 , detail = f"Session ID : {session_id} not found")
    try:
        for record in records:
            db.delete(record)
            db.commit()
            logger.info(f"Deleted record for session ID: {session_id}")
            return {"message" : f"Chat history for session ID : {session_id} has been cleared"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error clearing chat history: {str(e)}")
        raise HTTPException(status_code = 500 , detail = f"Error clearing chat history: {str(e)}")
    

## Endpoint to update session ID for existing records ##
@app.put('/update_chat/{session_id}')
def update_session_id(session_id : str , new_session_id : SessionIDUpdate , db :Session =Depends(get_db)):
    new_session_id = new_session_id.new_session_id
    try :
        _ , records  = get_user_by_session_id(db = db , session_id = session_id)
        if not records:
            raise HTTPException(status_code = 404 , detail = f"Session ID : {session_id} not found")

        for record in records:
            record.session_id = new_session_id
            db.add(record)
            db.commit()
            logger.info(f"Updated session ID from {session_id} to {new_session_id}")
        return {"message" : f"Session ID updated from {session_id} to {new_session_id}"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating session ID: {str(e)}")
        raise HTTPException(status_code = 500 , detail = f"Error updating session ID: {str(e)}")
    
    

    