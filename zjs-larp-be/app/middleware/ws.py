# middlewares/websocket.py
import time
from starlette.types import ASGIApp, Scope, Receive, Send
from urllib.parse import parse_qs
import logging
from app.utils.sql_op import get_engine
from sqlmodel import Session, select, func, update
from app.models.GameToken import GameToken
from datetime import datetime
from zoneinfo import ZoneInfo
utc8 = ZoneInfo("Asia/Shanghai")


class WebSocketMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.engine = get_engine()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # 仅处理 WebSocket 连接
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return

        start_time = time.time()
        query_string = scope["query_string"].decode("utf-8")
        logging.info(
            f"WebSocket 连接尝试建立: {scope['path']}, {scope['query_string']}")
        query_params = parse_qs(query_string)
        token = query_params.get("token", [None])[0]
        res = self.verify_token(token)
        if not res:
            logging.warning("WebSocket 连接失败: 缺少 token")

            try:
                # 接收客户端的握手请求
                message = await receive()
                if message["type"] == "websocket.connect":
                    # 先接受握手，再关闭连接
                    await send({
                        "type": "websocket.accept"
                    })
                    await send({
                        "type": "websocket.close",
                        "code": 4001,  # 合法的自定义关闭代码
                        "reason": "Missing token"
                    })
            except Exception as e:
                logging.error(f"处理 WebSocket 握手时出错: {e}")
            return

        try:
            # 调用下一个中间件或路由处理函数
            await self.app(scope, receive, send)
        finally:
            # 无论是否异常都会执行
            duration = time.time() - start_time
            logging.info(
                f"WebSocket 连接关闭: {scope['path']}, 持续时间: {duration:.2f}秒")

    def verify_token(self, token: str) -> bool:
        # 验证 token 的逻辑
        if not token:
            return False
        with Session(self.engine) as session:
            query = select(GameToken).where(GameToken.token == token)
            result = session.exec(query).first()
            if result is None:
                return False
            if result.expire_time < datetime.now():
                return False
            return True