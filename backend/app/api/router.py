"""总路由：把各功能模块的 router 汇总挂到 /api/v1。"""

from fastapi import APIRouter

from app.api.v1 import agreements, families, hello, spike, users

api_router = APIRouter()
api_router.include_router(hello.router)
api_router.include_router(agreements.router)
api_router.include_router(families.router)
api_router.include_router(users.router)
# 长连接尖刺验证，结论确认后连同 app/api/v1/spike.py 一起删除
api_router.include_router(spike.router)

# 后续按 docs/api.md 依次接入：
# auth / users / families / patients / visits / prepare / live / summaries / medications / files
