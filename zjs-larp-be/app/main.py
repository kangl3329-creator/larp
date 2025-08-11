# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import game_api, login_api, reports_api
import uvicorn
from app.utils.log import init_log
from app.utils.tools import get_config
from app.middleware.sign import SignatureMiddleware
from app.middleware.log import LoggingMiddleware
from app.middleware.ws import WebSocketMiddleware

app = FastAPI()
init_log('larp-api')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.add_middleware(
    SignatureMiddleware,
    exclude_paths=["/test"],  # 自定义排除路径
    ttl=300,                         # 有效期 5 分钟
)

app.add_middleware(
    LoggingMiddleware
)

config = get_config()
if_verify = int(config.get('game', {}).get('verify_token', 0))
print(if_verify)
if if_verify:
    app.add_middleware(
        WebSocketMiddleware
    )

# 注册APIRouter
app.include_router(game_api.router, prefix="/game_api")
app.include_router(login_api.router, prefix="/game_api")
app.include_router(reports_api.router, prefix="/game_api")

@app.get("/test")
def read_root():
    return {"message": "welcome to 中经社"}


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8012)
    # uvicorn.run('main:app', host='0.0.0.0', port=8012, reload=True)
