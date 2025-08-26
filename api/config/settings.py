#!/usr/bin/env python3
"""
配置設定模組
Configuration Settings Module
"""

import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from dotenv import load_dotenv


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra='ignore')
    """應用程式設定"""
    
    # API 基本設定
    app_name: str = Field(default="新聞分析 API", description="應用程式名稱")
    app_version: str = Field(default="1.0.0", description="應用程式版本")
    app_description: str = Field(
        default="提供新聞自動分類和結構化提取服務的專業 API",
        description="應用程式描述"
    )
    
    # 服務器設定
    host: str = Field(default="0.0.0.0", description="服務器主機")
    port: int = Field(default=8085, description="服務器端口")
    debug: bool = Field(default=False, description="調試模式")
    reload: bool = Field(default=False, description="自動重載")
    
    # Ollama 設定
    ollama_host: str = Field(
        default="http://localhost:11434",
        description="Ollama 服務器地址",
        env="OLLAMA_HOST"
    )
    ollama_timeout: int = Field(default=300, description="Ollama API 超時時間(秒)")
    default_model: str = Field(
        default="gemma3:27b",
        description="默認 AI 模型",
        env="DEFAULT_MODEL"
    )
    
    # API 限制設定
    max_text_length: int = Field(default=10000, description="單條新聞最大長度")
    max_batch_size: int = Field(default=10, description="批量處理最大數量")
    rate_limit_per_minute: int = Field(default=60, description="每分鐘請求限制")
    
    # 日誌設定
    log_level: str = Field(default="INFO", description="日誌級別")
    log_file: Optional[str] = Field(default=None, description="日誌文件路徑")
    
    # CORS 設定
    cors_origins: list[str] = Field(
        default=["*"],
        description="允許的跨域來源"
    )
    

# 優先載入專案根目錄的 .env，其次載入 api/.env（如存在），再初始化設定
try:
    BASE_DIR = Path(__file__).resolve().parents[2]  # 專案根目錄: .../LAB/langextract
    root_env = BASE_DIR / '.env'
    api_env = BASE_DIR / 'api' / '.env'
    if root_env.exists():
        load_dotenv(dotenv_path=root_env, override=True)
    if api_env.exists():
        load_dotenv(dotenv_path=api_env, override=True)
except Exception:
    # 若路徑解析失敗，略過，依賴預設與系統環境變數
    pass

# 全局設定實例
settings = Settings()

# 規範化設定（自動補上協定）
try:
    if settings.ollama_host and not str(settings.ollama_host).lower().startswith(("http://", "https://")):
        settings.ollama_host = f"http://{settings.ollama_host}"
except Exception:
    pass


def get_settings() -> Settings:
    """獲取設定實例"""
    return settings


def update_ollama_host(new_host: str) -> None:
    """更新 Ollama 主機地址"""
    global settings
    settings.ollama_host = new_host
    print(f"✅ Ollama 主機已更新為: {new_host}")


def validate_settings() -> bool:
    """驗證設定有效性"""
    try:
        # 驗證 Ollama 連接
        import requests
        response = requests.get(f"{settings.ollama_host}/api/tags", timeout=5)
        if response.status_code != 200:
            print(f"❌ 無法連接到 Ollama 服務器: {settings.ollama_host}")
            return False
        
        print(f"✅ Ollama 服務器連接正常: {settings.ollama_host}")
        return True
        
    except Exception as e:
        print(f"❌ 設定驗證失敗: {e}")
        return False


if __name__ == "__main__":
    print("📋 當前設定:")
    print(f"   應用名稱: {settings.app_name}")
    print(f"   版本: {settings.app_version}")
    print(f"   服務器: {settings.host}:{settings.port}")
    print(f"   Ollama 主機: {settings.ollama_host}")
    print(f"   默認模型: {settings.default_model}")
    print(f"   調試模式: {settings.debug}")
    
    print("\n🔍 驗證設定...")
    if validate_settings():
        print("✅ 所有設定驗證通過")
    else:
        print("❌ 設定驗證失敗")