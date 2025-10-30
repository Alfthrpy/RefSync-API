from fastapi import FastAPI
from api.v1.router import api_router

app = FastAPI(title="Mendeley Importer API")

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Welcome to Mendeley Importer API"}
