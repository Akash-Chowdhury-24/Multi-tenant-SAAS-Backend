from dotenv import load_dotenv
from fastapi import FastAPI
from database import engine, Base
import models
from fastapi.middleware.cors import CORSMiddleware
from routes.main_route import mainRouter

load_dotenv()

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    # allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(mainRouter)

@app.get("/")
async def root():
  return {"message": "Hello World"}