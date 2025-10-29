from fastapi import APIRouter
from api.v1.endpoints import auth_mendeley
from api.v1.endpoints import import_ref

api_router = APIRouter()
api_router.include_router(auth_mendeley.router, prefix="/auth/mendeley", tags=["Mendeley Auth"])
api_router.include_router(import_ref.router, prefix="/references", tags=["Import References"])
