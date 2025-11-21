# CLAUDE.md - AI 開發文檔

> 本文件記錄「好好做飯」專案的開發脈絡、技術決策、架構設計及 AI 協助開發的經驗。

## 專案背景

### 開發動機
使用者想要建立一個實用的食譜推薦網站，解決「冰箱有食材，但不知道能煮什麼」的日常困擾。專案定位為台灣家庭導向的料理推薦系統。

### 核心需求
1. 食材選擇功能（使用台灣市場常見名稱）
2. 根據選擇的食材推薦可製作的料理
3. 提供完整食譜與 YouTube 影片教學

### 技術限制與選擇
- **Backend**: 使用者指定 FastAPI (Python)
- **Frontend**: Bootstrap 5 + jQuery
- **目錄結構**: backend/ 與 frontend/ 分離

## 技術決策

### 為什麼選擇 FastAPI？

1. **高效能**: 基於 Starlette 和 Pydantic，效能接近 Node.js
2. **自動化文件**: 內建 Swagger UI 和 ReDoc
3. **型別檢查**: 利用 Python type hints 提供更好的開發體驗
4. **非同步支援**: 原生支援 async/await
5. **易於學習**: Python 語法簡潔，適合快速開發

### 為什麼選擇 Bootstrap 5？

1. **快速開發**: 提供完整的 UI 組件
2. **響應式設計**: 內建 Grid 系統，輕鬆支援各種裝置
3. **社群支援**: 大量文件和範例
4. **現代化**: Bootstrap 5 移除 jQuery 依賴（但我們另外引入 jQuery 用於互動）

### 為什麼使用 jQuery？

雖然現代前端更傾向使用 React/Vue，但：
1. **簡單直接**: 對於小型專案，jQuery 夠用且學習曲線低
2. **AJAX 簡化**: 處理 API 請求非常方便
3. **DOM 操作**: 簡化選擇器和事件處理
4. **快速原型**: 不需要建置工具，可直接在 HTML 中使用

### 資料庫選擇：SQLite

**開發階段使用 SQLite 的原因**:
1. **零配置**: 不需要額外安裝資料庫伺服器
2. **輕量級**: 適合中小型資料量
3. **可攜性**: 單一檔案，易於備份和遷移
4. **SQLAlchemy 支援**: 可輕鬆切換到 PostgreSQL

**生產環境建議**:
- 如果資料量增大或需要多用戶並發存取，應切換至 PostgreSQL

## 架構設計

### 系統架構圖

```
┌─────────────┐          HTTP/JSON          ┌─────────────┐
│             │ ◄─────────────────────────► │             │
│  Frontend   │                             │  Backend    │
│  (HTML/JS)  │  POST /api/recipes/search   │  (FastAPI)  │
│             │  GET  /api/recipes/:id      │             │
└─────────────┘  GET  /api/ingredients      └──────┬──────┘
                                                    │
                                                    │ SQLAlchemy
                                                    ▼
                                             ┌─────────────┐
                                             │   SQLite    │
                                             │  Database   │
                                             └─────────────┘
```

### 資料模型設計

#### 核心實體關係

```
Ingredient (食材)
    ├── id (PK)
    ├── name (名稱)
    ├── category (分類)
    └── common_names (別名，JSON)

Recipe (料理)
    ├── id (PK)
    ├── name (名稱)
    ├── description (描述)
    ├── difficulty (難度)
    ├── cooking_time (時間)
    ├── servings (份量)
    ├── steps (步驟，JSON)
    ├── youtube_url (影片連結)
    └── image_url (圖片)

RecipeIngredient (關聯表)
    ├── recipe_id (FK)
    ├── ingredient_id (FK)
    ├── amount (數量)
    └── is_required (是否必需)
```

**設計考量**:
1. **多對多關係**: Recipe 和 Ingredient 透過 RecipeIngredient 關聯
2. **彈性欄位**: steps 和 common_names 使用 JSON 儲存，方便擴充
3. **is_required 欄位**: 區分必需食材和可選食材，提升推薦精準度

### API 設計原則

#### RESTful 設計

```
GET    /api/ingredients          # 列表
GET    /api/ingredients/:id      # 單筆
POST   /api/recipes/search        # 搜尋（使用 POST 因為需要 body）
GET    /api/recipes               # 列表
GET    /api/recipes/:id           # 單筆
```

#### 回應格式標準化

所有 API 回應使用統一格式：

**成功回應**:
```json
{
    "success": true,
    "data": { ... }
}
```

**錯誤回應**:
```json
{
    "success": false,
    "error": {
        "code": "ERROR_CODE",
        "message": "錯誤描述"
    }
}
```

### 食材匹配演算法

**核心邏輯**:
```python
def search_recipes(selected_ingredient_ids: List[int]):
    # 1. 取得所有料理及其所需食材
    # 2. 對每道料理計算匹配度
    # 3. 分類為「完全匹配」和「部分匹配」
    # 4. 計算缺少的食材
    # 5. 排序並回傳

    for recipe in all_recipes:
        required = recipe.get_required_ingredients()
        matched = required.intersection(selected_ids)
        missing = required - matched

        if len(missing) == 0:
            exact_matches.append(recipe)
        elif len(matched) >= threshold:  # 例如：至少匹配 70%
            partial_matches.append({
                "recipe": recipe,
                "missing": missing
            })
```

**優化考量**:
1. **快取**: 料理清單可快取，減少資料庫查詢
2. **索引**: ingredient_id 建立索引加速查詢
3. **分頁**: 如果料理數量多，應支援分頁

## 前端設計

### 使用者介面流程

```
1. 載入頁面
   └─► 呼叫 GET /api/ingredients
       └─► 渲染食材清單（依分類分組）

2. 勾選食材
   └─► 更新已選清單（視覺回饋）
       └─► 儲存到 localStorage（保留選擇）

3. 點擊「搜尋料理」
   └─► 呼叫 POST /api/recipes/search
       └─► 渲染料理卡片
           ├─► 完全匹配（綠色標籤）
           └─► 部分匹配（黃色標籤 + 缺少食材）

4. 點擊料理卡片
   └─► 呼叫 GET /api/recipes/:id
       └─► 顯示 Modal（食譜詳情 + YouTube 嵌入）
```

### Bootstrap 組件應用

- **Navbar**: 頂部導航列
- **Accordion**: 食材分類（可折疊）
- **Card**: 料理展示卡片
- **Modal**: 料理詳情彈出視窗
- **Badge**: 標籤（難度、時間、匹配度）
- **Form Check**: 勾選框
- **Button**: 各種按鈕
- **Spinner**: 載入動畫

### jQuery 互動實作重點

```javascript
// 使用事件委派處理動態生成的元素
$(document).on('click', '.recipe-card', function() {
    const recipeId = $(this).data('recipe-id');
    loadRecipeDetail(recipeId);
});

// AJAX 錯誤處理
$.ajax({
    url: API_URL,
    type: 'GET',
    success: function(data) { /* ... */ },
    error: function(xhr, status, error) {
        showErrorMessage('載入失敗，請稍後再試');
    }
});

// localStorage 使用
localStorage.setItem('selectedIngredients', JSON.stringify(selectedIds));
const saved = JSON.parse(localStorage.getItem('selectedIngredients') || '[]');
```

## 台灣食材與料理資料

### 食材命名原則

使用台灣市場常見名稱，避免中國或其他地區用語：

| 正確（台灣） | 避免使用 |
|------------|----------|
| 空心菜 | 蕹菜、通菜 |
| 青江菜 | 小白菜、青梗菜 |
| 高麗菜 | 包菜、捲心菜 |
| 馬鈴薯 | 土豆 |
| 洋蔥 | 蔥頭 |
| 番茄 | 西紅柿 |
| 玉米 | 包穀 |
| 豬絞肉 | 豬肉沫 |

### 食材分類建議

1. **蔬菜類** (vegetables)
   - 葉菜：空心菜、青江菜、高麗菜、大白菜、菠菜
   - 根莖：馬鈴薯、地瓜、紅蘿蔔、白蘿蔔、芋頭
   - 瓜果：絲瓜、苦瓜、小黃瓜、茄子、青椒
   - 其他：番茄、玉米、洋蔥、蒜頭、薑

2. **肉類** (meat)
   - 豬肉：五花肉、里肌肉、豬排、豬絞肉、豬腳
   - 雞肉：雞腿、雞胸、雞翅、全雞
   - 牛肉：牛腱、牛排、牛絞肉

3. **海鮮類** (seafood)
   - 魚：鯛魚、鮭魚、鱈魚、虱目魚
   - 蝦蟹：蝦子、螃蟹
   - 貝類：蚵仔、蛤蜊、淡菜
   - 其他：花枝、魷魚、小卷

4. **調味料** (seasonings)
   - 基本：醬油、米酒、香油、白醋、糖、鹽、胡椒粉
   - 醬料：辣椒醬、豆瓣醬、沙茶醬、蠔油
   - 香料：八角、花椒、五香粉

5. **主食** (staples)
   - 白米、糙米、糯米、麵條、冬粉、米粉

6. **其他** (others)
   - 雞蛋、豆腐、豆芽菜、木耳、香菇

### 精選料理清單

**必備台灣家常菜**（至少實作 20-30 道）:

- 三杯雞：雞肉、九層塔、蒜頭、薑、醬油、米酒、香油
- 番茄炒蛋：番茄、雞蛋、蔥、糖、鹽
- 麻婆豆腐：豆腐、豬絞肉、辣豆瓣醬、蔥、蒜
- 宮保雞丁：雞腿肉、花生、辣椒、蔥、蒜、醬油
- 蒜泥白肉：五花肉、蒜頭、醬油膏、香油
- 糖醋排骨：豬小排、番茄醬、糖、醋、太白粉
- 蔥爆牛肉：牛肉片、蔥、醬油、米酒
- 炒空心菜：空心菜、蒜頭、辣椒、鹽
- 控肉飯：五花肉、雞蛋、醬油、米酒、八角、糖
- 蚵仔煎：蚵仔、雞蛋、地瓜粉、小白菜、甜辣醬
- 薑絲炒大腸：豬大腸、薑絲、醬油、米酒
- 紅燒獅子頭：豬絞肉、大白菜、雞蛋、蔥、薑
- 魚香茄子：茄子、豬絞肉、蒜、薑、辣豆瓣醬
- 客家小炒：豬肉、魷魚、芹菜、豆干、蔥
- 菜脯蛋：雞蛋、菜脯（蘿蔔乾）
- 破布子蒸魚：魚、破布子、薑、蔥
- 蔥油雞：雞腿、蔥、薑、香油
- 瓜仔肉：豬絞肉、蔭瓜、蒜
- 鹹蛋苦瓜：苦瓜、鹹蛋、蒜
- 九層塔炒蛤蜊：蛤蜊、九層塔、辣椒、蒜、米酒

## 開發階段與里程碑

### Phase 1: Backend 基礎 (預估 2-3 天)

**目標**: 建立完整的 API 和資料庫

**任務清單**:
- [x] 建立專案目錄結構
- [ ] 初始化 Python 虛擬環境
- [ ] 安裝 FastAPI、SQLAlchemy、Pydantic、Uvicorn
- [ ] 設計並實作資料庫模型 (models.py)
- [ ] 設定資料庫連線 (database.py)
- [ ] 定義 Pydantic schemas (schemas.py)
- [ ] 實作 CRUD 操作 (crud.py)
- [ ] 實作 API 路由:
  - [ ] GET /api/ingredients
  - [ ] POST /api/recipes/search
  - [ ] GET /api/recipes/:id
  - [ ] GET /api/recipes
- [ ] 實作食材匹配演算法
- [ ] 準備初始資料 (data/ingredients.json, data/recipes.json)
- [ ] 撰寫資料庫初始化腳本 (init_db.py)
- [ ] 測試所有 API 端點 (使用 Swagger UI)
- [ ] 設定 CORS 允許前端存取

**驗收標準**:
- 所有 API 端點正常運作
- 資料庫包含至少 50 種食材、20 道料理
- Swagger UI 可正常訪問並測試

### Phase 2: Frontend 開發 (預估 2-3 天)

**目標**: 建立完整的使用者介面

**任務清單**:
- [ ] 建立 HTML 基礎結構 (index.html)
- [ ] 整合 Bootstrap 5 CDN
- [ ] 整合 jQuery CDN
- [ ] 設計 Navbar 導航列
- [ ] 實作食材選擇區塊:
  - [ ] Accordion 分類顯示
  - [ ] Checkbox 勾選功能
  - [ ] 已選食材顯示區
  - [ ] 清除所有選擇按鈕
- [ ] 實作料理推薦區塊:
  - [ ] Card 卡片佈局
  - [ ] 完全/部分匹配標籤
  - [ ] 缺少食材提示
  - [ ] 載入動畫
- [ ] 實作料理詳情 Modal:
  - [ ] 完整食譜資訊
  - [ ] YouTube 影片嵌入
  - [ ] 烹飪步驟清單
  - [ ] 食材與數量表格
- [ ] 撰寫 JavaScript 邏輯 (js/app.js):
  - [ ] 載入食材列表
  - [ ] 處理食材勾選事件
  - [ ] localStorage 儲存已選食材
  - [ ] 搜尋料理 AJAX 請求
  - [ ] 渲染料理卡片
  - [ ] 載入料理詳情
  - [ ] 錯誤處理與提示
- [ ] 自訂 CSS 樣式 (css/style.css)
- [ ] 響應式設計調整（手機版）

**驗收標準**:
- 可正常勾選食材並搜尋料理
- 料理詳情 Modal 正常顯示
- 響應式設計在各裝置正常運作
- 錯誤處理友善且清楚

### Phase 3: 資料填充與整合 (預估 1-2 天)

**目標**: 完整的食材與料理資料

**任務清單**:
- [ ] 整理 50+ 種台灣常見食材
- [ ] 撰寫 20-30 道台灣家常料理資料
- [ ] 為每道料理找尋合適的 YouTube 教學影片
- [ ] 製作或找尋料理圖片
- [ ] 將資料匯入資料庫
- [ ] 測試各種食材組合的推薦結果
- [ ] 調整匹配演算法參數
- [ ] 前後端整合測試

**驗收標準**:
- 至少 50 種食材、20 道料理
- 每道料理都有 YouTube 影片連結
- 食材匹配推薦合理準確

### Phase 4: 測試與優化 (預估 1 天)

**任務清單**:
- [ ] 跨瀏覽器測試（Chrome, Firefox, Safari, Edge）
- [ ] 手機、平板、桌面裝置測試
- [ ] 效能優化（API 回應時間、前端載入速度）
- [ ] 使用者體驗改善
- [ ] Bug 修復
- [ ] 程式碼整理與註解
- [ ] 撰寫部署文件

**驗收標準**:
- 無明顯 Bug
- 所有主流瀏覽器正常運作
- API 回應時間 < 500ms
- 使用者體驗流暢

## 開發注意事項

### Backend 開發要點

1. **環境變數管理**
   - 使用 `.env` 檔案管理設定
   - 不要將 `.env` 提交到 Git
   - 範例：
     ```
     DATABASE_URL=sqlite:///./cooking_mama.db
     CORS_ORIGINS=http://localhost:8080,http://127.0.0.1:8080
     ```

2. **CORS 設定**
   ```python
   from fastapi.middleware.cors import CORSMiddleware

   app.add_middleware(
       CORSMiddleware,
       allow_origins=["*"],  # 開發環境，生產環境應限制網域
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

3. **錯誤處理**
   - 使用 HTTPException 回傳標準錯誤
   - 記錄錯誤日誌
   - 不要暴露敏感錯誤資訊

4. **效能優化**
   - 使用 SQLAlchemy 的 eager loading 減少 N+1 查詢
   - 考慮加入快取機制（如 Redis）
   - 使用資料庫索引加速查詢

### Frontend 開發要點

1. **API 端點設定**
   ```javascript
   const API_BASE_URL = 'http://localhost:8000/api';
   ```
   建議寫在設定區塊，方便切換環境

2. **錯誤處理**
   - 所有 AJAX 請求都要有 error callback
   - 顯示使用者友善的錯誤訊息
   - 網路錯誤時提示重試

3. **使用者體驗**
   - 載入資料時顯示 Spinner
   - AJAX 請求時禁用按鈕，避免重複點擊
   - 使用防抖 (debounce) 處理搜尋輸入

4. **效能優化**
   - 避免不必要的 DOM 操作
   - 使用事件委派處理動態元素
   - 適當使用快取（localStorage）

### Git 使用建議

**分支策略**:
- `main`: 主分支，穩定版本
- `develop`: 開發分支
- `feature/*`: 功能分支
- `bugfix/*`: Bug 修復分支

**Commit 訊息規範**:
```
feat: 新增食材搜尋功能
fix: 修正料理詳情顯示錯誤
docs: 更新 README 說明
style: 調整 CSS 樣式
refactor: 重構匹配演算法
test: 新增 API 測試
chore: 更新依賴套件
```

**.gitignore 必備項目**:
```
# Python
__pycache__/
*.py[cod]
venv/
*.db
.env

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
```

## 後續擴充方向

### 短期 (1-2 週)

1. **搜尋與篩選**
   - 料理名稱關鍵字搜尋
   - 依難度篩選
   - 依烹飪時間篩選
   - 依分類篩選（中式、日式、西式等）

2. **使用者體驗改善**
   - 食材快速選擇（常用組合）
   - 料理收藏功能（localStorage）
   - 瀏覽歷史
   - 分享功能（複製連結）

3. **資料擴充**
   - 增加至 100+ 種食材
   - 增加至 50+ 道料理
   - 加入季節性食材標籤
   - 加入料理圖片

### 中期 (1-2 月)

1. **使用者系統**
   - 註冊/登入功能
   - 個人收藏清單
   - 我的食譜（使用者上傳）
   - 烹飪筆記

2. **社群功能**
   - 料理評分
   - 使用者評論
   - 上傳成品照片
   - 料理排行榜

3. **智能推薦**
   - 依使用者偏好推薦
   - 依季節推薦
   - 依天氣推薦
   - 依營養均衡推薦

4. **購物清單**
   - 自動生成缺少的食材清單
   - 匯出 / 列印購物清單
   - 食材價格參考
   - 購物提醒

### 長期 (3-6 月)

1. **AI 功能**
   - 圖片識別食材
   - 智能菜單規劃（一週菜單）
   - 營養分析與建議
   - 個人化推薦引擎

2. **行動應用**
   - React Native / Flutter App
   - 推播通知
   - 離線模式
   - 語音搜尋

3. **進階功能**
   - 多國語言支援
   - 特殊飲食需求（素食、低醣、無麩質等）
   - 卡路里計算
   - 營養師專欄
   - 直播烹飪教學整合

4. **商業模式**
   - 廣告整合
   - 食材電商合作
   - 會員訂閱制
   - 線上課程

## 常見問題與解決方案

### Q1: FastAPI CORS 錯誤

**問題**: 前端無法存取 Backend API，出現 CORS 錯誤

**解決**:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Q2: SQLAlchemy 關聯查詢效能問題

**問題**: 料理列表查詢時，出現 N+1 查詢問題

**解決**: 使用 joinedload 或 selectinload
```python
recipes = session.query(Recipe)\
    .options(joinedload(Recipe.ingredients))\
    .all()
```

### Q3: Frontend 無法載入 YouTube 影片

**問題**: Modal 中 YouTube 影片無法顯示

**解決**: 使用 embed 格式的 URL
```javascript
const embedUrl = youtubeUrl.replace('watch?v=', 'embed/');
$('#video-iframe').attr('src', embedUrl);
```

### Q4: localStorage 容量限制

**問題**: 儲存過多資料導致 localStorage 滿了

**解決**: 只儲存必要資料（如 ingredient IDs），不儲存完整物件

### Q5: 手機版畫面跑版

**問題**: 手機版某些元素顯示異常

**解決**: 使用 Bootstrap 的響應式 class
```html
<div class="col-12 col-md-6 col-lg-4">
    <!-- 手機佔滿版，平板佔一半，桌面佔 1/3 -->
</div>
```

## 效能指標與監控

### 目標指標

- **API 回應時間**: < 500ms (平均)
- **首次內容繪製 (FCP)**: < 1.5s
- **可互動時間 (TTI)**: < 3s
- **累積佈局偏移 (CLS)**: < 0.1
- **最大內容繪製 (LCP)**: < 2.5s

### 監控工具建議

1. **Backend**: FastAPI + Prometheus + Grafana
2. **Frontend**: Google Analytics + Lighthouse
3. **錯誤追蹤**: Sentry
4. **效能監控**: New Relic / Datadog

## 安全性考量

### Backend 安全

1. **輸入驗證**: 使用 Pydantic 驗證所有輸入
2. **SQL Injection**: 使用 SQLAlchemy ORM，避免原始 SQL
3. **CORS**: 生產環境限制允許的來源網域
4. **Rate Limiting**: 使用 slowapi 限制 API 請求頻率
5. **HTTPS**: 生產環境強制使用 HTTPS

### Frontend 安全

1. **XSS 防護**: 避免直接插入未處理的 HTML
2. **CSRF**: API 使用 token 驗證（如有登入功能）
3. **敏感資料**: 不在前端儲存敏感資訊

## 部署指南

### Backend 部署 (Heroku 範例)

```bash
# 安裝 Heroku CLI
# 登入 Heroku
heroku login

# 建立應用
heroku create cooking-mama-api

# 設定環境變數
heroku config:set DATABASE_URL=postgresql://...

# 部署
git push heroku main

# 初始化資料庫
heroku run python -m app.init_db
```

### Frontend 部署 (Netlify 範例)

```bash
# 安裝 Netlify CLI
npm install -g netlify-cli

# 部署
cd frontend
netlify deploy --prod
```

### Docker 部署 (建議)

**Dockerfile (Backend)**:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml**:
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./cooking_mama.db
    volumes:
      - ./backend:/app

  frontend:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./frontend:/usr/share/nginx/html
```

## 學習資源

### FastAPI
- 官方文件: https://fastapi.tiangolo.com/
- Tutorial: https://fastapi.tiangolo.com/tutorial/

### Bootstrap 5
- 官方文件: https://getbootstrap.com/docs/5.0/
- Examples: https://getbootstrap.com/docs/5.0/examples/

### jQuery
- 官方文件: https://api.jquery.com/
- Learn jQuery: https://learn.jquery.com/

### SQLAlchemy
- 官方文件: https://docs.sqlalchemy.org/

## AI 協助開發經驗總結

### Claude Code 的優勢

1. **快速原型**: 可快速生成專案架構和初始程式碼
2. **最佳實踐**: 提供符合業界標準的程式碼結構
3. **文件生成**: 自動產生詳細的開發文件
4. **除錯協助**: 幫助找出潛在問題並提供解決方案
5. **學習輔助**: 解釋技術選擇和設計決策

### 與 AI 協作的建議

1. **明確需求**: 清楚描述想要的功能和限制
2. **逐步開發**: 不要一次要求太多，分階段實作
3. **審查程式碼**: AI 生成的程式碼需要人工審查
4. **測試驗證**: 務必測試所有功能
5. **客製調整**: 依實際需求調整 AI 建議的方案

### 適合 AI 協助的任務

- ✅ 專案架構規劃
- ✅ Boilerplate 程式碼生成
- ✅ API 端點實作
- ✅ 資料模型設計
- ✅ 前端 HTML/CSS 佈局
- ✅ 文件撰寫
- ✅ 除錯與優化建議

### 需要人工處理的任務

- ❌ 使用者體驗細節調整
- ❌ 視覺設計（配色、排版等）
- ❌ 商業邏輯的最終決策
- ❌ 安全性稽核
- ❌ 實際資料收集（食材、料理資訊）

## 版本歷史

- **v0.1.0** (2025-11-21): 專案初始化，完成規劃文件

---

**文件維護**: 本文件應隨專案發展持續更新
**最後更新**: 2025-11-21
**作者**: Claude Code + User
