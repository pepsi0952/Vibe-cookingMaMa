# 好好做飯 Backend API

FastAPI 後端服務，提供食材與料理推薦 API。

## 快速開始

### 1. 安裝依賴

```bash
# 建立虛擬環境
python -m venv venv

# 啟動虛擬環境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安裝依賴套件
pip install -r requirements.txt
```

### 2. 初始化資料庫

```bash
# 執行初始化腳本，載入食材和料理資料
python init_db.py
```

這會：
- 建立 SQLite 資料庫（cooking_mama.db）
- 建立所有資料表
- 載入 64 種台灣常見食材
- 載入 20 道台灣家常料理

### 3. 啟動 API 伺服器

```bash
# 開發模式（支援熱重載）
uvicorn app.main:app --reload

# 或指定主機和埠號
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

伺服器將運行在 `http://localhost:8000`

### 4. 查看 API 文件

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 專案結構

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 主程式
│   ├── database.py          # 資料庫連線設定
│   ├── models.py            # SQLAlchemy 資料模型
│   ├── schemas.py           # Pydantic schemas
│   ├── crud.py              # CRUD 操作與業務邏輯
│   └── api/
│       ├── __init__.py
│       ├── ingredients.py   # 食材 API 路由
│       └── recipes.py       # 料理 API 路由
├── data/
│   ├── ingredients.json     # 初始食材資料
│   └── recipes.json         # 初始料理資料
├── init_db.py               # 資料庫初始化腳本
├── requirements.txt         # Python 依賴套件
├── .env                     # 環境變數設定
└── README.md                # 本文件
```

## API 端點

### 食材 API

#### 取得所有食材
```
GET /api/ingredients
```

#### 依分類取得食材
```
GET /api/ingredients/by-category
```
回傳格式：
```json
{
  "vegetables": [...],
  "meat": [...],
  "seafood": [...],
  "seasonings": [...],
  "staples": [...],
  "others": [...]
}
```

#### 取得單一食材
```
GET /api/ingredients/{ingredient_id}
```

#### 建立新食材
```
POST /api/ingredients
Body: {
  "name": "食材名稱",
  "category": "分類",
  "common_names": ["別名1", "別名2"]
}
```

### 料理 API

#### 取得所有料理
```
GET /api/recipes
```

#### 取得單一料理詳情
```
GET /api/recipes/{recipe_id}
```

#### 搜尋可製作的料理
```
POST /api/recipes/search
Body: {
  "ingredient_ids": [1, 3, 5, 10]
}
Query: ?match_threshold=0.5  (可選，預設 0.5)
```

回傳格式：
```json
{
  "exact_matches": [
    {
      "recipe": {...},
      "match_percentage": 100,
      "missing_ingredients": [],
      "is_exact_match": true
    }
  ],
  "partial_matches": [
    {
      "recipe": {...},
      "match_percentage": 75,
      "missing_ingredients": [...],
      "is_exact_match": false
    }
  ],
  "total_exact": 5,
  "total_partial": 8
}
```

#### 建立新料理
```
POST /api/recipes
Body: {
  "name": "料理名稱",
  "description": "描述",
  "difficulty": "簡單",
  "cooking_time": 30,
  "servings": 2,
  "steps": ["步驟1", "步驟2"],
  "youtube_url": "https://...",
  "image_url": "https://...",
  "ingredients": [
    {
      "ingredient_id": 1,
      "amount": "200g",
      "is_required": true
    }
  ]
}
```

## 環境變數設定

編輯 `.env` 檔案：

```env
# 資料庫 URL
DATABASE_URL=sqlite:///./cooking_mama.db

# CORS 允許的來源（用逗號分隔）
CORS_ORIGINS=http://localhost:8080,http://127.0.0.1:8080
```

## 資料庫

### 資料模型

#### Ingredient（食材）
- id: 食材 ID
- name: 食材名稱
- category: 分類（蔬菜、肉類、海鮮、調味料、主食、其他）
- common_names: 別名列表（JSON）

#### Recipe（料理）
- id: 料理 ID
- name: 料理名稱
- description: 描述
- difficulty: 難度（簡單、中等、困難）
- cooking_time: 烹飪時間（分鐘）
- servings: 份量（人份）
- steps: 烹飪步驟（JSON 陣列）
- youtube_url: YouTube 影片連結
- image_url: 料理圖片 URL

#### RecipeIngredient（料理-食材關聯）
- id: 關聯 ID
- recipe_id: 料理 ID（外鍵）
- ingredient_id: 食材 ID（外鍵）
- amount: 數量（如：200g、2顆、適量）
- is_required: 是否必需

### 重新初始化資料庫

如果需要清空資料庫並重新載入：

```bash
# 刪除資料庫檔案
rm cooking_mama.db  # Linux/macOS
del cooking_mama.db  # Windows

# 重新執行初始化
python init_db.py
```

## 開發提示

### 新增食材

1. 編輯 `data/ingredients.json`
2. 執行 `python init_db.py` 重新載入

### 新增料理

1. 編輯 `data/recipes.json`
2. 確保所有食材名稱都存在於 `ingredients.json` 中
3. 執行 `python init_db.py` 重新載入

### 測試 API

使用 Swagger UI (`http://localhost:8000/docs`) 可以：
- 查看所有 API 端點
- 直接測試 API 呼叫
- 查看請求/回應格式

### 常見問題

**Q: 啟動伺服器時出現 "Module not found" 錯誤**
A: 確認已啟動虛擬環境並安裝所有依賴：`pip install -r requirements.txt`

**Q: 初始化資料庫時找不到食材**
A: 確認 `data/recipes.json` 中的食材名稱與 `data/ingredients.json` 完全一致

**Q: CORS 錯誤**
A: 確認 `.env` 中的 `CORS_ORIGINS` 包含前端的 URL

**Q: 如何切換到 PostgreSQL？**
A: 修改 `.env` 中的 `DATABASE_URL`：
```
DATABASE_URL=postgresql://user:password@localhost/cooking_mama
```

## 依賴套件

- **fastapi**: Web 框架
- **uvicorn**: ASGI 伺服器
- **sqlalchemy**: ORM
- **pydantic**: 資料驗證
- **python-dotenv**: 環境變數管理

完整清單請參考 `requirements.txt`

## 授權

MIT License
