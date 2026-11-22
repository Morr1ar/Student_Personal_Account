from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routers.academic_debts import router as academic_debts_router
from backend.app.routers.applications import router as application_router
from backend.app.routers.auth import router as auth_router
from backend.app.routers.disciplines import router as disciplines_router
from backend.app.routers.news import router as news_router
from backend.app.routers.notification import router as notification_router
from backend.app.routers.schedule import router as schedule_router
from backend.app.routers.student import router as student_router

origins = ["http://localhost:5173", "http://localhost:3000"]
app = FastAPI(title="Challenge_website")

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


app.include_router(router=auth_router, prefix="/api")
app.include_router(router=student_router, prefix="/api")
app.include_router(router=schedule_router, prefix="/api")
app.include_router(router=disciplines_router, prefix="/api")
app.include_router(router=notification_router, prefix="/api")
app.include_router(router=application_router, prefix="/api")
app.include_router(router=academic_debts_router, prefix="/api")
app.include_router(router=news_router, prefix="/api")
