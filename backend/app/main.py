from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.api import auth, master_data, bom, purchase, production, inventory, shipping


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(master_data.router, prefix="/api/master-data", tags=["主数据管理"])
app.include_router(bom.router, prefix="/api/bom", tags=["BOM管理"])
app.include_router(purchase.router, prefix="/api/purchase", tags=["采购入库"])
app.include_router(production.router, prefix="/api/production", tags=["生产领料"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["库存管理"])
app.include_router(shipping.router, prefix="/api/shipping", tags=["发货管理"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.VERSION}
