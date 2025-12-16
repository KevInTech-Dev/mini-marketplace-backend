from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, users, categories, services, messages
from app.models.user import User
from app.models.password_reset import PasswordReset
from app.models.service import Category, Service
from app.models.message import Conversation, Message

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini Marketplace Étudiants", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Mini Marketplace Étudiants API", "version": "1.0.0"}

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(services.router)
app.include_router(messages.router)

# Serve static files (JS for Swagger customization)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    swag = get_swagger_ui_html(openapi_url=app.openapi_url, title=f"{app.title} - Swagger UI")
    html = swag.body.decode()
    # inject our custom JS before closing body
    injected = html.replace("</body>", '<script src="/static/swagger_token_persist.js"></script></body>')
    return HTMLResponse(content=injected, status_code=200)


@app.get(app.swagger_ui_oauth2_redirect_url, include_in_schema=False)
async def swagger_ui_redirect():
    return get_swagger_ui_oauth2_redirect_html()
