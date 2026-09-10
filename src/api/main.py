import os
# 1. 清除所有代理
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['ALL_PROXY'] = ''
os.environ['NO_PROXY'] = '*'

# 2. 使用国内镜像（已配置，但确保生效）
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 现在再导入 FastAPI 和 transformers
from fastapi import FastAPI
from transformers import AutoTokenizer, AutoModel


import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routers import document,chat,health



app = FastAPI(
    title='FastAPI RAG系统',
    description='基于FastAPI的RAG系统',
    version='0.1.0'
)

# 追加跨域解决
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],    # 允许的源
    allow_credentials=True,
    allow_methods=['*'],    # 允许的方法
    allow_headers=['*'],    # 允许的请求头
)

app.include_router(document.router,prefix='/api')     # 注册路由
app.include_router(chat.router,prefix='/api')
app.include_router(health.router,prefix='/api')

@app.get('/')
async def root():
    return {'message': 'Hello World'}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('src.api.main:app', port=8000,reload=True)