from pathlib import Path
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from .models import Application, ApplicationInput, JOBS
from .storage import make_repository

ROOT = Path(__file__).parent

def create_app(repository=None):
    app = FastAPI(title="OpenHire API", version="5.0.0", description="Independent recruitment demonstration. Synthetic data only.", redoc_url=None)
    repository = repository if repository is not None else make_repository()
    templates = Jinja2Templates(directory=ROOT / "templates")
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

    @app.get("/", response_class=HTMLResponse)
    def home(request: Request):
        return templates.TemplateResponse(request, "index.html", {"jobs": JOBS})

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/apply", response_class=HTMLResponse)
    def apply(request: Request, name: str = Form(...), email: str = Form(...), job_id: str = Form(...), note: str = Form(""), consent: str = Form("")):
        try:
            form = ApplicationInput(name=name,email=email,job_id=job_id,note=note,consent=consent=="yes")
        except ValidationError:
            return templates.TemplateResponse(request,"index.html",{"jobs":JOBS,"error":"Check your name, email, role, message and consent."},status_code=422)
        item = Application(**form.model_dump())
        repository.add(item)
        return templates.TemplateResponse(request,"success.html",{"reference":item.id},status_code=201)

    from .admin import configure_admin
    configure_admin(app,repository,templates)
    from .api import api_router
    app.include_router(api_router(repository))
    return app

app = create_app()
