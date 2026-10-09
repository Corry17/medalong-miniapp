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

    # ---------- 日志 ----------
    log_level: str = "INFO"
    # 相对路径按进程工作目录解析：本机是 backend/logs，容器里是 /app/logs（compose 挂到宿主机盘）
    log_dir: str = "logs"
    log_to_file: bool = True
    # 控制台是否也用 JSON。留空时按环境定：local 走人读的彩色对齐格式，其余环境给 JSON
    log_json_console: bool | None = None
    # 按天切分后保留的天数，磁盘占用的唯一开关
    log_retention_days: int = 14
    # 同一份日志目录被多个进程写时，切分那一刻会抢同一个 inode，导致某个副本整天的日志丢失。
    # 留空时：非 local 环境取容器名（HOSTNAME）拆成 app.<实例>.log，local 就用 app.log。
    log_instance: str = ""
    # access 日志里请求体的截取上限，超出的部分只记长度
    log_body_max_bytes: int = 2048
    # 关掉后 access 日志只剩 URL 与查询参数，排查写接口会瞎
    log_request_body: bool = True

    # 腾讯云云数据库 MySQL 8.0：mysql+asyncmy://用户:密码@内网地址:3306/库名
    # 密码含 @ # % 等字符时必须做 URL 编码。
    database_url: str = "mysql+asyncmy://medalong:medalong_dev_pwd@127.0.0.1:3306/medalong"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # arq 队列。本机 docker-compose 是 redis://redis:6379/0，.env.example 里给的是 127.0.0.1
    redis_url: str = "redis://127.0.0.1:6379/0"


settings = Settings()
