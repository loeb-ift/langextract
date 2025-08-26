# 更新日誌
# Changelog

本文檔記錄了新聞分析 API 的所有重要更改。

格式基於 [Keep a Changelog](https://keepachangelog.com/zh-TW/1.0.0/)，
並且本項目遵循 [語義化版本](https://semver.org/lang/zh-TW/)。

## [未發布] - Unreleased

### 移除
- 移除 Docker 支援與所有相關檔案，改為採用 Conda/原生執行方式。

### 新增
- 待添加的新功能

### 更改
- 待更改的現有功能

### 修復
- 待修復的錯誤

## [1.0.0] - 2024-01-20

### 新增
- 🎉 初始版本發布
- ✨ 新聞自動分類功能
  - 支援 17 種新聞類別
  - 基於 AI 模型的智能分類
  - 批量分類處理
- ✨ 新聞結構化分析功能
  - 提取關鍵信息
  - 情感分析
  - 重要性評分
- 🚀 FastAPI 框架
  - RESTful API 設計
  - 自動生成 OpenAPI 文檔
  - 異步處理支持
- 🤖 Ollama 整合
  - 支援多種 AI 模型
  - 可配置模型選擇
  - 自動模型健康檢查
- 📊 完整的監控和日誌
  - 結構化日誌記錄
  - 請求追蹤
  - 效能監控
- 🔧 管理腳本
  - 自動化啟動/停止腳本
  - 健康檢查腳本
  - 測試腳本
- 📚 完整文檔
  - API 使用指南
  - 部署說明
  - 故障排除指南

### 技術特性
- 框架: FastAPI 0.104.1
- AI 引擎: Ollama
- 預設模型: Gemma3 27B
- Python 版本: 3.8+
- API 版本: v1

### 支援的功能
- ✅ 單條新聞分類
- ✅ 批量新聞分類
- ✅ 新聞結構化分析
- ✅ 健康檢查
- ✅ 限流保護
- ✅ CORS 支持
- ✅ 錯誤處理
- ✅ 日誌記錄

### API 端點
- `GET /` - API 首頁
- `GET /api/v1/health` - 健康檢查
- `POST /api/v1/classify` - 新聞分類
- `POST /api/v1/classify/batch` - 批量分類
- `POST /api/v1/analyze` - 新聞分析
- `GET /docs` - API 文檔
- `GET /redoc` - ReDoc 文檔

### 版本說明
語義化版本號：`主版本.次版本.修訂版本`
- 主版本：不相容的 API 更改
- 次版本：向後相容的功能新增
- 修訂版本：向後相容的錯誤修復

維護者: News Analysis API Team  
最後更新: 2024-01-20
