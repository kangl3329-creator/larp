from fastapi import FastAPI, Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import JSONResponse
from typing import Dict, Optional
import hashlib
import hmac
import time
from app.utils.tools import get_config

class SignatureMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        exclude_paths: Optional[list] = None,
        ttl: int = 300,
    ):
        super().__init__(app)
        # 排除路径配置（默认排除文档路由）
        self.exclude_paths = exclude_paths or ["/test"]
        # 签名有效期（秒）
        self.ttl = ttl
        # 模拟数据库（生产环境应替换为真实数据源）
        self.api_key = get_config().get('sign').get('secret')
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        # 检查排除路径
        if request.method == "OPTIONS" or request.url.path in self.exclude_paths:
            return await call_next(request)
        
        try:
            # 执行验证逻辑
            await self._verify_signature(request)
        except HTTPException as exc:
            # 将 HTTPException 转换为 JSONResponse
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail}
            )
        
        return await call_next(request)

    async def _verify_signature(self, request: Request):
        """核心验证逻辑"""
        # 1. 获取请求头
        headers = request.headers
        timestamp = headers.get("x-timestamp")
        nonce = headers.get("x-nonce")
        client_sign = headers.get("x-signature")
        
        # 2. 验证必要头信息存在
        if not all([timestamp, nonce, client_sign]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing authentication headers"
            )

        # 3. 验证时间戳格式和有效期
        self._validate_timestamp(timestamp)

        # 4. 获取 API Secret
        api_secret = self.api_key
        if not api_secret:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API Key"
            )

        # 5. 读取请求体
        body = await request.body()

        # 6. 生成服务端签名
        server_sign = self._generate_signature(
            secret=api_secret,
            request=request,
            body=body,
            timestamp=timestamp,
            nonce=nonce
        )

        # 7. 安全比较签名
        if not hmac.compare_digest(server_sign, client_sign):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid signature"
            )

        # 8. 重新注入请求体（可选）
        request.state.body = body

    def _validate_timestamp(self, timestamp: str):
        """验证时间戳有效性"""
        try:
            ts = int(timestamp)
            if abs(time.time() - ts) > self.ttl:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Request expired"
                )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid timestamp format"
            )

    def _generate_signature(self, secret: str, request: Request, body: bytes, timestamp: str, nonce: str) -> str:
        """生成服务端签名"""
        sign_str = self._build_sign_string(request, body, timestamp, nonce)
        hmac_obj = hmac.new(
            secret.encode("utf-8"),
            sign_str.encode("utf-8"),
            digestmod=hashlib.sha256
        )
        return hmac_obj.hexdigest()

    @staticmethod
    def _build_sign_string(request: Request, body: bytes, timestamp: str, nonce: str) -> str:
        """构建签名字符串"""
        # 处理查询参数
        query_params = sorted(request.query_params.items())
        query_str = "&".join([f"{k}={v}" for k, v in query_params])

        # 构建要素列表
        elements = [
            query_str,
            body.decode(errors='replace'),
            timestamp,
            nonce
        ]
        return "\n".join(elements)