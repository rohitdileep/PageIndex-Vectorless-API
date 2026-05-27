from sqlalchemy import create_engine 
from sqlalchemy.orm import sessionmaker , declarative_base 

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:rohit200@localhost:5432/pageindex_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
Base = declarative_base()
SessionLocal = sessionmaker(autocommit = False , autoflush = False , bind = engine)
db = SessionLocal()

def get_db():
    try:
        yield db 
    finally:
        db.close()


def create_table():
    Base.metadata.create_all(bind = engine)

