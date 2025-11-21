# 好好做飯 Frontend

Bootstrap 5 + jQuery 前端介面，提供直覺的食材選擇與料理推薦功能。

## 快速開始

### 方法 1: 直接開啟 HTML（最簡單）

```bash
# 直接用瀏覽器開啟 index.html
# Windows:
start index.html

# macOS:
open index.html

# Linux:
xdg-open index.html
```

### 方法 2: 使用本地伺服器（建議）

**使用 Python:**
```bash
cd frontend
python -m http.server 8080
```
然後開啟瀏覽器訪問 `http://localhost:8080`

**使用 Node.js (http-server):**
```bash
# 安裝 http-server（只需執行一次）
npm install -g http-server

# 啟動伺服器
cd frontend
http-server -p 8080
```

**使用 Live Server (VS Code 擴充功能):**
1. 安裝 "Live Server" 擴充功能
2. 右鍵點擊 `index.html`
3. 選擇 "Open with Live Server"

## 專案結構

```
frontend/
├── index.html          # 主頁面
├── css/
│   └── style.css      # 自訂樣式
├── js/
│   └── app.js         # 應用程式邏輯
├── images/            # 圖片資源（預留）
└── README.md          # 本文件
```

## 功能說明

### 1. 食材選擇區（左側）

**功能：**
- 依分類顯示食材（可折疊的 Accordion）
- 勾選擁有的食材
- 顯示已選擇的食材標籤
- 清除所有選擇按鈕
- 已選食材會自動儲存到 localStorage

**分類：**
- 🌱 蔬菜類
- 🍖 肉類
- 🐟 海鮮類
- 🧂 調味料
- 🍚 主食
- ⚫ 其他

### 2. 料理推薦區（右側）

**顯示內容：**
- **完全匹配**：擁有所有必需食材的料理（綠色標籤）
- **部分匹配**：缺少部分食材的料理（黃色標籤）
- 顯示匹配百分比
- 顯示缺少的食材

**料理卡片資訊：**
- 料理名稱
- 難度（簡單/中等/困難）
- 烹飪時間
- 份量

### 3. 料理詳情 Modal

**點擊料理卡片後顯示：**
- 完整料理資訊
- 料理描述
- YouTube 教學影片（嵌入播放器）
- 所需食材列表（含數量）
- 詳細烹飪步驟

## 技術架構

### 前端技術

- **HTML5**: 語意化標籤
- **CSS3**: 自訂樣式與動畫
- **JavaScript (ES6+)**: 現代化語法
- **jQuery 3.7.1**: DOM 操作與 AJAX
- **Bootstrap 5.3.0**: UI 框架
- **Bootstrap Icons**: 圖示庫

### 響應式設計

支援各種裝置：
- 📱 手機（< 768px）
- 📱 平板（768px - 992px）
- 💻 桌面（> 992px）

### 瀏覽器支援

- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

## API 設定

### 修改 API 位址

編輯 `js/app.js` 的第 6 行：

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

**生產環境範例：**
```javascript
const API_BASE_URL = 'https://your-api-domain.com/api';
```

### API 端點使用

Frontend 會呼叫以下 API：

1. `GET /api/ingredients/by-category` - 載入食材列表
2. `POST /api/recipes/search` - 搜尋料理
3. `GET /api/recipes/{id}` - 取得料理詳情

## 功能特色

### 1. 智能儲存

使用 `localStorage` 自動儲存已選擇的食材，重新開啟網頁時會自動恢復選擇狀態。

```javascript
// 儲存位置
localStorage.setItem('selectedIngredients', JSON.stringify([1, 3, 5]));

// 清除儲存
localStorage.removeItem('selectedIngredients');
```

### 2. 即時互動

- 勾選/取消勾選食材即時更新
- 已選食材標籤可點擊移除
- 搜尋結果即時顯示
- 載入動畫提升使用者體驗

### 3. 平滑動畫

- 卡片懸停效果
- 淡入動畫
- 平滑滾動
- 心跳動畫（Footer）

### 4. 鍵盤快捷鍵

- `Ctrl/Cmd + Enter`: 搜尋料理
- `Esc`: 清除所有選擇（Modal 未開啟時）

## 自訂樣式

### 主題色彩

編輯 `css/style.css` 的 CSS 變數：

```css
:root {
    --primary-color: #0d6efd;   /* 主色 */
    --success-color: #198754;   /* 成功 */
    --warning-color: #ffc107;   /* 警告 */
    --danger-color: #dc3545;    /* 危險 */
    --info-color: #0dcaf0;      /* 資訊 */
}
```

### 自訂字體

在 `style.css` 中修改：

```css
body {
    font-family: 'Your Font', sans-serif;
}
```

## 開發指南

### 新增功能

**1. 新增食材篩選功能**

在 `index.html` 中新增搜尋框：
```html
<input type="text" class="form-control" id="ingredient-search" placeholder="搜尋食材...">
```

在 `app.js` 中新增篩選邏輯：
```javascript
$('#ingredient-search').on('input', function() {
    const keyword = $(this).val().toLowerCase();
    $('.ingredient-checkbox').each(function() {
        const text = $(this).text().toLowerCase();
        $(this).toggle(text.includes(keyword));
    });
});
```

**2. 新增收藏功能**

使用 `localStorage` 儲存收藏的料理：
```javascript
const favorites = JSON.parse(localStorage.getItem('favorites') || '[]');
favorites.push(recipeId);
localStorage.setItem('favorites', JSON.stringify(favorites));
```

### 除錯技巧

**1. 開啟 Console**

按 `F12` 開啟開發者工具，查看 Console 訊息。

**2. 檢查 API 呼叫**

在 Network 分頁查看 API 請求與回應。

**3. 常見問題**

**Q: 看不到食材列表**
```
A: 確認後端 API 是否正常運作
   檢查 Console 是否有 CORS 錯誤
   確認 API_BASE_URL 設定正確
```

**Q: 搜尋沒有結果**
```
A: 確認是否有選擇食材
   檢查 API 回應是否正常
   查看 Console 錯誤訊息
```

**Q: YouTube 影片無法播放**
```
A: 確認影片 URL 格式正確
   檢查是否為 embed 格式
   確認網路連線正常
```

## 效能優化

### 1. 圖片優化

如果新增料理圖片，建議：
- 使用 WebP 格式
- 壓縮圖片大小
- 使用 lazy loading

### 2. 減少 API 呼叫

- 快取食材列表
- 使用防抖 (debounce) 處理搜尋

### 3. 程式碼最小化

生產環境建議：
- 壓縮 CSS 和 JS
- 使用 CDN
- 啟用 gzip 壓縮

## 部署

### 靜態網站託管

**GitHub Pages:**
```bash
# 將 frontend 目錄內容推送到 gh-pages 分支
git subtree push --prefix frontend origin gh-pages
```

**Netlify:**
```bash
# 拖曳 frontend 資料夾到 Netlify
# 或使用 Netlify CLI
netlify deploy --dir=frontend --prod
```

**Vercel:**
```bash
cd frontend
vercel --prod
```

### 環境變數

如果需要不同環境的 API URL：

**開發環境：**
```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

**生產環境：**
```javascript
const API_BASE_URL = window.location.hostname === 'localhost'
    ? 'http://localhost:8000/api'
    : 'https://api.your-domain.com/api';
```

## 測試

### 手動測試清單

- [ ] 食材列表正常載入
- [ ] 勾選/取消勾選食材正常運作
- [ ] 已選食材標籤顯示正確
- [ ] 清除所有選擇功能正常
- [ ] localStorage 儲存/載入正常
- [ ] 搜尋料理功能正常
- [ ] 完全匹配料理顯示正確
- [ ] 部分匹配料理顯示缺少的食材
- [ ] 料理詳情 Modal 正常開啟
- [ ] YouTube 影片正常播放
- [ ] 響應式設計在各裝置正常運作
- [ ] 鍵盤快捷鍵正常運作

### 跨瀏覽器測試

使用 [BrowserStack](https://www.browserstack.com/) 或 [LambdaTest](https://www.lambdatest.com/) 進行跨瀏覽器測試。

## 未來擴充

### 短期

- [ ] 新增食材搜尋功能
- [ ] 新增料理排序（依時間、難度）
- [ ] 新增收藏功能
- [ ] 新增分享功能

### 中期

- [ ] 使用者帳號系統
- [ ] 我的收藏頁面
- [ ] 烹飪筆記
- [ ] 購物清單

### 長期

- [ ] PWA 支援（離線使用）
- [ ] 推播通知
- [ ] 多語言支援
- [ ] 深色模式

## 授權

MIT License

## 聯絡方式

如有問題或建議，歡迎開 Issue 討論！

---

**快樂烹飪，好好做飯！** 👨‍🍳👩‍🍳
