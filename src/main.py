from fastapi import FastAPI
from src.connectors import router 

app = FastAPI(title="API ОКПП АО СЛПК")
app.include_router(router)