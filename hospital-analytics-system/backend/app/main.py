from fastapi import FastAPI
from .routes import analytics, loader
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title='Hospital Analytics System', version='1.0.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(analytics.router)
app.include_router(loader.router)

@app.get('/')
def root():
    return {"service": "Hospital Analytics System", "status": "running"}
