from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

from .config import settings



SQLALCHEMY_DATABASE_URL = f"postgresql+psycopg2://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}"

# the engine is needed for establishing connections to the database. 
# The sessionmaker is a factory for creating new Session objects, which are used to interact with the database. 
# The SessionLocal variable is an instance of the sessionmaker that is configured to use the engine we created earlier. 
# This allows us to create new sessions that are connected to the database and can be used to perform database operations.
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()