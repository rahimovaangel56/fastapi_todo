from databases import Database
from sqlalchemy import create_engine
import models

DATABASE_URL = "sqlite:///./tasks.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
models.metadata.create_all(bind=engine)

database = Database(DATABASE_URL)