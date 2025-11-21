# 好好做飯 - 實作計畫

## 專案概述
「好好做飯」是一個智能食譜推薦網站，使用者可以勾選手邊擁有的食材，系統會推薦可以製作的料理，並提供詳細食譜與 YouTube 教學影片。

## 技術架構

### Backend (FastAPI)
- **框架**: FastAPI (Python 3.8+)
- **目錄**: `backend/`
- **資料庫**: SQLite (開發階段) / PostgreSQL (生產環境可選)
- **API 文件**: 自動生成 Swagger UI

### Frontend
- **目錄**: `frontend/`
- **CSS 框架**: Bootstrap 5
- **JavaScript**: jQuery
- **互動方式**: AJAX 呼叫 Backend API

## 資料結構設計

### 1. 食材 (Ingredients)
```python
{
    "id": int,
    "name": str,           # 食材名稱（台灣常見名稱）
    "category": str,       # 分類：蔬菜、肉類、海鮮、調味料、主食等
    "common_names": list   # 別名
}
```

### 2. 料理 (Recipes)
```python
{
    "id": int,
    "name": str,              # 料理名稱
    "description": str,       # 料理描述
    "difficulty": str,        # 難度：簡單、中等、困難
    "cooking_time": int,      # 烹飪時間（分鐘）
    "servings": int,          # 份量
    "ingredients": list,      # 所需食材列表（含數量）
    "steps": list,            # 烹飪步驟
    "youtube_url": str,       # YouTube 影片連結
    "image_url": str          # 料理圖片
}
```

### 3. 食材-料理關聯 (Recipe_Ingredients)
```python
{
    "recipe_id": int,
    "ingredient_id": int,
    "amount": str,         # 數量（如：200g、2顆、適量）
    "is_required": bool    # 是否必需
}
```

## 實作階段

### Phase 1: Backend 基礎架構
1. **設定 FastAPI 專案**
   - 初始化 Python 虛擬環境
   - 安裝依賴套件（FastAPI、Uvicorn、SQLAlchemy、Pydantic）
   - 建立專案結構

2. **資料庫設計與初始化**
   - 定義 SQLAlchemy Models
   - 建立資料庫 schema
   - 準備初始食材資料（台灣常見食材）
   - 準備範例料理資料

3. **API 端點開發**
   - `GET /api/ingredients` - 取得所有食材列表（依分類）
   - `POST /api/recipes/search` - 根據選擇的食材搜尋料理
   - `GET /api/recipes/{recipe_id}` - 取得特定料理的完整資訊
   - `GET /api/recipes` - 取得所有料理列表
   - `GET /api/categories` - 取得食材分類

4. **商業邏輯實作**
   - 食材匹配演算法（找出可製作的料理）
   - 支援部分匹配（顯示缺少哪些食材）
   - 料理排序（依匹配度、難度、時間）

### Phase 2: Frontend 開發
1. **頁面結構設計**
   - `index.html` - 主頁面
   - 響應式設計（支援手機、平板、桌面）
   - Bootstrap 5 組件應用

2. **食材選擇區塊**
   - 依分類顯示食材（可折疊的手風琴式介面）
   - 勾選框（Checkbox）互動
   - 已選擇食材的即時顯示
   - 清除所有選擇功能

3. **料理推薦區塊**
   - 卡片式料理列表
   - 顯示料理名稱、圖片、難度、時間
   - 匹配度指示（完全匹配/部分匹配）
   - 缺少食材提示

4. **料理詳情模態框 (Modal)**
   - 完整食譜資訊
   - 嵌入 YouTube 影片
   - 烹飪步驟清單
   - 所需食材與數量

5. **JavaScript 互動實作**
   - jQuery AJAX 呼叫 API
   - 動態 DOM 更新
   - 載入動畫與錯誤處理
   - 本地儲存已選擇的食材（localStorage）

### Phase 3: 資料填充
1. **台灣常見食材整理**
   - 蔬菜類：高麗菜、空心菜、青江菜、花椰菜、玉米、馬鈴薯、洋蔥、蒜頭、薑等
   - 肉類：豬肉（五花肉、里肌肉、絞肉）、雞肉（雞腿、雞胸）、牛肉
   - 海鮮：蝦子、魚、蚵仔、花枝、蛤蜊
   - 調味料：醬油、米酒、香油、白醋、糖、鹽、胡椒粉等
   - 主食：白米、麵條、冬粉
   - 其他：雞蛋、豆腐、豆芽菜

2. **台灣家常料理資料**
   - 三杯雞
   - 宮保雞丁
   - 蒜泥白肉
   - 番茄炒蛋
   - 麻婆豆腐
   - 蔥爆牛肉
   - 糖醋排骨
   - 蚵仔煎
   - 控肉飯
   - 炒空心菜
   - （至少 20-30 道料理）

3. **YouTube 影片連結整合**
   - 為每道料理找尋合適的教學影片
   - 優先選擇台灣 YouTuber

### Phase 4: 進階功能（可選）
1. **搜尋與篩選**
   - 料理名稱搜尋
   - 依難度篩選
   - 依烹飪時間篩選

2. **使用者收藏功能**
   - 使用 localStorage 儲存收藏的料理
   - 我的收藏頁面

3. **購物清單功能**
   - 列出缺少的食材
   - 可匯出購物清單

4. **營養資訊**
   - 顯示熱量、營養成分

## 專案目錄結構

```
Vibe-cookingMaMa/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 應用主程式
│   │   ├── models.py            # SQLAlchemy 資料模型
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── database.py          # 資料庫連線設定
│   │   ├── crud.py              # 資料庫操作
│   │   └── api/
│   │       ├── __init__.py
│   │       ├── ingredients.py   # 食材相關 API
│   │       └── recipes.py       # 料理相關 API
│   ├── data/
│   │   ├── ingredients.json     # 初始食材資料
│   │   └── recipes.json         # 初始料理資料
│   ├── requirements.txt         # Python 依賴套件
│   ├── .env                     # 環境變數設定
│   └── README.md
│
├── frontend/
│   ├── index.html               # 主頁面
│   ├── css/
│   │   └── style.css            # 自訂樣式
│   ├── js/
│   │   └── app.js               # 主要 JavaScript 邏輯
│   └── images/                  # 圖片資源
│
├── PLAN.md                      # 本文件
├── README.md                    # 專案說明
└── CLAUDE.md                    # Claude AI 開發文檔
```

## 開發流程

1. ✅ 建立專案目錄結構
2. ⬜ 初始化 Backend（FastAPI + 資料庫）
3. ⬜ 開發 API 端點
4. ⬜ 測試 API（使用 Swagger UI）
5. ⬜ 開發 Frontend 介面
6. ⬜ 整合 Frontend 與 Backend
7. ⬜ 填充食材與料理資料
8. ⬜ 測試與除錯
9. ⬜ 優化與部署

## API 端點規格

### 1. 取得食材列表
```
GET /api/ingredients
Response: {
    "vegetables": [...],
    "meat": [...],
    "seafood": [...],
    "seasonings": [...],
    "staples": [...]
}
```

### 2. 搜尋料理
```
POST /api/recipes/search
Body: {
    "ingredient_ids": [1, 3, 5, 10]
}
Response: {
    "exact_matches": [...],      # 完全匹配的料理
    "partial_matches": [...]     # 部分匹配的料理（含缺少食材資訊）
}
```

### 3. 取得料理詳情
```
GET /api/recipes/{recipe_id}
Response: {
    "id": 1,
    "name": "三杯雞",
    "description": "...",
    "ingredients": [...],
    "steps": [...],
    "youtube_url": "...",
    ...
}
```

## 測試計畫

1. **Backend 測試**
   - API 端點功能測試
   - 食材匹配演算法測試
   - 邊界條件測試

2. **Frontend 測試**
   - 跨瀏覽器測試（Chrome, Firefox, Safari, Edge）
   - 響應式設計測試（手機、平板、桌面）
   - 使用者互動測試

3. **整合測試**
   - 前後端整合測試
   - 效能測試
   - 錯誤處理測試

## 部署建議

1. **Backend 部署**
   - 使用 Docker 容器化
   - 部署至 Heroku / Railway / Render
   - 設定 CORS 允許 Frontend 存取

2. **Frontend 部署**
   - 部署至 GitHub Pages / Netlify / Vercel
   - 或與 Backend 一起部署（FastAPI 可直接服務靜態檔案）

3. **資料庫**
   - 開發：SQLite
   - 生產：PostgreSQL（Heroku Postgres / Supabase）

## 時程預估

- Phase 1 (Backend): 2-3 天
- Phase 2 (Frontend): 2-3 天
- Phase 3 (資料填充): 1-2 天
- Phase 4 (測試與優化): 1 天
- **總計**: 約 6-9 天（依開發經驗調整）

## 後續擴充可能性

1. 使用者帳號系統
2. 上傳自己的食譜
3. 社群評分與評論
4. AI 推薦系統
5. 行動版 App（React Native / Flutter）
6. 多國語言支援
7. 營養師建議
8. 每週菜單規劃

---

**版本**: 1.0
**最後更新**: 2025-11-21
**狀態**: 規劃階段
