from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.oauth2 import oauth2_scheme
from backend.app.routers.admin import admin_router as admin_manage_router, router as admin_router
from backend.app.routers.auth import router as auth_router
from backend.app.routers.student import router as student_router

origins = ["http://localhost:5173"]
app = FastAPI(title="Challenge_website")
app.security_scheme = oauth2_scheme

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def greeting():
    return "Hello world"


app.include_router(router=admin_router, prefix="/api")
app.include_router(router=admin_manage_router, prefix="/api")
app.include_router(router=auth_router, prefix="/api")
app.include_router(router=student_router, prefix="/api")
