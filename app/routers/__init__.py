from fastapi import APIRouter

from app.routers import admin, employee, query

api_router = APIRouter()
api_router.include_router(employee.router, prefix="/api/requests")
api_router.include_router(admin.router, prefix="/api/requests")
api_router.include_router(query.router, prefix="/api/requests")
