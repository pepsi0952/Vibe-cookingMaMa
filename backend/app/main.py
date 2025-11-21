"""
好好做飯 - FastAPI 主程式
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import ingredients, recipes
from app.database import init_db
import os

# 建立 FastAPI 應用
app = FastAPI(
    title="好好做飯 API",
    description="智能食譜推薦系統 - 根據現有食材推薦可製作的台灣家常料理",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 設定 CORS（允許前端跨域存取）
# 開發環境：允許所有來源
# 生產環境：應限制為特定網域
origins = os.getenv("CORS_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(ingredients.router)
app.include_router(recipes.router)


@app.on_event("startup")
async def startup_event():
    """
    應用啟動時執行
    初始化資料庫（建立資料表）
    """
    init_db()
    print("✓ 資料庫初始化完成")


@app.get("/")
async def root():
    """
    根路徑 - API 狀態檢查
    """
    return {
        "message": "歡迎使用好好做飯 API！",
        "status": "running",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """
    健康檢查端點
    """
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
