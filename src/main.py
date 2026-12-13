from fastapi import FastAPI
from src.connectors import router 

app = FastAPI(title="API АО СЛПК")
app.include_router(router)