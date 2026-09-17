"""从环境变量加载运行配置。真实密钥只放 .env / 服务器 env，不入库。"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "local"
    debug: bool = True

    # 腾讯云云数据库 MySQL 8.0：mysql+asyncmy://用户:密码@内网地址:3306/库名
    # 密码含 @ # % 等字符时必须做 URL 编码。
    database_url: str = "mysql+asyncmy://medalong:medalong_dev_pwd@127.0.0.1:3306/medalong"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False


settings = Settings()
