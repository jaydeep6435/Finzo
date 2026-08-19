import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.customers import router as customers_router
from app.api.recommendations import router as recommendations_router
from app.api.campaigns import router as campaigns_router
from app.api.dashboard import router as dashboard_router
from app.api.products import router as products_router
from app.api.integration import router as integration_router
from app.api.pipeline import router as pipeline_router
from app.api.datasets import router as datasets_router

app = FastAPI(
    title="Finzo — AI-Powered Banking Cross-Selling & Personalized Marketing Platform",
    version="2.0.0",
    description="End-to-end ML pipeline with GenAI campaign generation, Channel Engine routing, and safe demo delivery."
)

# Enable CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint. Indicates if the service is running.
    Does not depend on any database or ML services.
    """
    return {
        "status": "healthy",
        "service": "finzo-banking-platform"
    }

# Register individual sub-routers under "/api/v1" standard namespace
app.include_router(customers_router, prefix="/api/v1")
app.include_router(recommendations_router, prefix="/api/v1")
app.include_router(campaigns_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(integration_router, prefix="/api/v1")
app.include_router(pipeline_router, prefix="/api/v1")
app.include_router(datasets_router, prefix="/api/v1")

# Also alias to "/api" for backwards compatibility with existing test suites
app.include_router(customers_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")
app.include_router(campaigns_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(products_router, prefix="/api")
app.include_router(integration_router, prefix="/api")
app.include_router(pipeline_router, prefix="/api")
app.include_router(datasets_router, prefix="/api")

# Static assets mount for product images
assets_dir = os.path.join(os.path.dirname(__file__), "..", "data", "product_assets")
if os.path.exists(assets_dir):
    app.mount("/static/product_assets", StaticFiles(directory=assets_dir), name="product_assets")
