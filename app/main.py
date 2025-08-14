from fastapi import FastAPI, Depends, HTTPException, Request # pyright: ignore[reportMissingImports]
from fastapi.responses import RedirectResponse, HTMLResponse # type: ignore
from fastapi.staticfiles import StaticFiles # pyright: ignore[reportMissingImports]
from fastapi.templating import Jinja2Templates # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import Session # pyright: ignore[reportMissingImports]
import os

from .db import Base, engine, get_db
from . import models, schemas, utils

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="URL Shortener")

# Static files (CSS, JS, images)
static_dir = os.path.join(os.path.dirname(__file__), "static")
#app.mount("/static", StaticFiles(directory=static_dir), name="static")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# HTML templates
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
templates = Jinja2Templates(directory=templates_dir)

def build_short_url(request: Request, code: str) -> str:
    base = str(request.base_url).rstrip("/")
    return f"{base}/{code}"

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    # Show recent links
    rows = db.query(models.ShortURL).order_by(models.ShortURL.id.desc()).limit(10).all()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "links": [
            {
                "short_url": build_short_url(request, r.short_code),
                "original_url": r.original_url
            } for r in rows
        ]
    })

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/shorten", response_model=schemas.ShortURLRead)
def create_short_url(payload: schemas.ShortenRequest, request: Request, db: Session = Depends(get_db)):
    if not utils.is_probably_url(payload.url):
        raise HTTPException(status_code=400, detail="Invalid URL")

    if payload.custom_code:
        code = payload.custom_code.strip()
        if not utils.is_valid_custom_code(code):
            raise HTTPException(status_code=400, detail="Custom code must be 3-20 chars: letters, numbers, _ or - only")
        exists = db.query(models.ShortURL).filter(models.ShortURL.short_code == code).first()
        if exists:
            raise HTTPException(status_code=409, detail="Custom code already taken")
        short_code = code
    else:
        short_code = utils.generate_code()
        while db.query(models.ShortURL).filter(models.ShortURL.short_code == short_code).first():
            short_code = utils.generate_code()

    existing = db.query(models.ShortURL).filter(models.ShortURL.original_url == payload.url).first()
    if existing and not payload.custom_code:
        short_url = build_short_url(request, existing.short_code)
        return {
            "id": existing.id,
            "short_code": existing.short_code,
            "original_url": existing.original_url,
            "short_url": short_url
        }

    obj = models.ShortURL(short_code=short_code, original_url=payload.url)
    db.add(obj)
    db.commit()
    db.refresh(obj)

    return {
        "id": obj.id,
        "short_code": obj.short_code,
        "original_url": obj.original_url,
        "short_url": build_short_url(request, obj.short_code)
    }

@app.get("/api/links")
def list_links(request: Request, db: Session = Depends(get_db)):
    rows = db.query(models.ShortURL).order_by(models.ShortURL.id.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "short_code": r.short_code,
            "original_url": r.original_url,
            "short_url": build_short_url(request, r.short_code),
        }
        for r in rows
    ]

@app.get("/{short_code}")
def redirect(short_code: str, db: Session = Depends(get_db)):
    row = db.query(models.ShortURL).filter(models.ShortURL.short_code == short_code).first()
    if not row:
        raise HTTPException(status_code=404, detail="Short code not found")
    return RedirectResponse(url=row.original_url, status_code=307)
