from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import categories, tasks
from database import database
import uvicorn

app = FastAPI(
    title="Todo API",
    description="API для управления задачами на FastAPI",
    version="1.0.0",
    docs_url="/swagger",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router)
app.include_router(categories.router)  

@app.on_event("startup")
async def startup():
    await database.connect()
    print("База данных подключена")
    
    from models import metadata
    from sqlalchemy import create_engine
    engine = create_engine("sqlite:///./tasks.db", connect_args={"check_same_thread": False})
    metadata.create_all(bind=engine)

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()
    print("База данных отключена")

@app.get("/")
async def root():
    return {
        "message": "Todo API",
        "docs": "/swagger",
        "alternative_docs": "/redoc"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,  
        reload=True
    )