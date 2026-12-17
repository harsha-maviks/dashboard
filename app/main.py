from fastapi import FastAPI

from app.core.error_handlers import register_exception_handlers


app = FastAPI(title="Scrum Work Item Management System")
register_exception_handlers(app)
