"""测试公共 fixture。"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# app.main 在导入时就装配日志，所以要在导入之前把目录指走，
# 否则每跑一次测试都往 backend/logs 里灌东西。
LOG_DIR = Path(tempfile.mkdtemp(prefix="medalong-test-logs-"))
os.environ["LOG_DIR"] = str(LOG_DIR)

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def log_dir() -> Path:
    """本次测试进程写日志的目录，供日志相关断言读取。"""
    return LOG_DIR


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
