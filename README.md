# 好好做飯 🍳

> 一個智能食譜推薦網站，讓你用現有食材輕鬆找到可以煮的料理！

## 專案簡介

「好好做飯」是一個實用的食譜推薦系統，專為台灣家庭設計。只要勾選你冰箱裡現有的食材，系統就會推薦你可以煮的料理，並提供詳細的食譜說明和 YouTube 教學影片。

### 核心功能

- ✅ **食材選擇**: 勾選手邊擁有的食材（使用台灣常見食材名稱）
- ✅ **智能推薦**: 根據選擇的食材推薦可製作的料理
- ✅ **完全匹配 / 部分匹配**: 顯示完全可煮的料理，也提示只差幾樣食材的料理
- ✅ **詳細食譜**: 每道料理都有完整的食材清單與烹飪步驟
- ✅ **影片教學**: 整合 YouTube 教學影片，跟著做更輕鬆
- ✅ **響應式設計**: 支援手機、平板、電腦各種裝置

## 技術架構

### Backend
- **框架**: FastAPI (Python)
- **資料庫**: SQLite
- **API 文件**: Swagger UI (自動生成)
- **特色**: RESTful API 設計，快速、現代化

### Frontend
- **CSS 框架**: Bootstrap 5
- **JavaScript 函式庫**: jQuery
- **設計風格**: 清新、直覺、易用
- **響應式**: 支援各種螢幕尺寸

## 快速開始

### 環境需求

- Python 3.8 或以上
- Node.js (可選，用於前端開發工具)
- 現代化瀏覽器（Chrome, Firefox, Safari, Edge）

### 安裝步驟

#### 1. Clone 專案
```bash
git clone <repository-url>
cd Vibe-cookingMaMa
```

#### 2. 設定 Backend

```bash
# 進入 backend 目錄
cd backend

# 建立虛擬環境
python -m venv venv

# 啟動虛擬環境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安裝依賴套件
pip install -r requirements.txt

# 初始化資料庫（載入初始食材與料理資料）
python -m app.init_db

# 啟動 Backend 伺服器
uvicorn app.main:app --reload
```

Backend 將運行在 `http://localhost:8000`

API 文件位於 `http://localhost:8000/docs`

#### 3. 設定 Frontend

```bash
# 回到專案根目錄
cd ..

# 開啟 frontend/index.html
# 可以直接用瀏覽器開啟，或使用本地伺服器
# 使用 Python 簡易伺服器：
cd frontend
python -m http.server 8080
```

Frontend 將運行在 `http://localhost:8080`

### 開發模式

Backend 和 Frontend 需要同時運行：

1. **Terminal 1**: 啟動 Backend (`cd backend && uvicorn app.main:app --reload`)
2. **Terminal 2**: 啟動 Frontend 伺服器或直接開啟 HTML 檔案

## 專案結構

```
Vibe-cookingMaMa/
├── backend/                 # FastAPI 後端
│   ├── app/
│   │   ├── main.py         # 主程式
│   │   ├── models.py       # 資料模型
│   │   ├── schemas.py      # API schemas
│   │   ├── database.py     # 資料庫設定
│   │   └── api/            # API 路由
│   ├── data/               # 初始資料檔案
│   └── requirements.txt    # Python 依賴
│
├── frontend/               # 前端介面
│   ├── index.html         # 主頁面
│   ├── css/               # 樣式檔案
│   ├── js/                # JavaScript 檔案
│   └── images/            # 圖片資源
│
├── PLAN.md                # 詳細實作計畫
├── README.md              # 本文件
└── CLAUDE.md              # AI 開發文檔
```

## API 端點

### 取得所有食材（依分類）
```
GET /api/ingredients
```

### 搜尋可製作的料理
```
POST /api/recipes/search
Body: {
    "ingredient_ids": [1, 3, 5, 10]
}
```

### 取得料理詳情
```
GET /api/recipes/{recipe_id}
```

### 取得所有料理
```
GET /api/recipes
```

詳細 API 文件請參考：`http://localhost:8000/docs`

## 使用說明

1. **選擇食材**: 在左側（或上方）勾選你現有的食材
2. **查看推薦**: 系統會即時顯示可以煮的料理
3. **完全匹配**: 綠色標籤表示你有所有需要的食材
4. **部分匹配**: 黃色標籤表示只差幾樣食材，會列出缺少的項目
5. **查看食譜**: 點擊料理卡片查看完整食譜與影片教學
6. **開始烹飪**: 跟著步驟和影片，輕鬆完成美味料理！

## 內建料理範例

系統預設包含多道台灣家常料理：

- 三杯雞
- 番茄炒蛋
- 麻婆豆腐
- 宮保雞丁
- 蒜泥白肉
- 炒空心菜
- 蚵仔煎
- 控肉飯
- 糖醋排骨
- 蔥爆牛肉
- ...更多料理持續新增中

## 食材分類

- **蔬菜類**: 高麗菜、空心菜、青江菜、番茄、洋蔥、蒜頭、薑等
- **肉類**: 豬肉、雞肉、牛肉（各部位）
- **海鮮類**: 蝦子、魚、蚵仔、花枝、蛤蜊
- **調味料**: 醬油、米酒、香油、醋、糖、鹽等
- **主食**: 白米、麵條、冬粉
- **其他**: 雞蛋、豆腐、豆芽菜等

## 開發計畫

詳細的實作計畫請參考 [PLAN.md](PLAN.md)

## 貢獻指南

歡迎貢獻！你可以：

1. 新增更多料理資料
2. 改善 UI/UX 設計
3. 優化食材匹配演算法
4. 新增進階功能（收藏、搜尋、篩選等）
5. 修復 Bug 或提出建議

## 授權

MIT License

## 聯絡方式

如有問題或建議，歡迎開 Issue 討論！

---

**快樂烹飪，好好做飯！** 👨‍🍳👩‍🍳
