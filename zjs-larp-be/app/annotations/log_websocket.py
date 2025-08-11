from fastapi import WebSocket
from contextlib import asynccontextmanager
import time
import logging


@asynccontextmanager
async def log_websocket(websocket: WebSocket):
    start_time = time.time()
    try:
        await websocket.accept()
        logging.info(f"WebSocket连接已建立: {websocket.url}")
        yield
    except Exception as e:
        process_time = time.time() - start_time
        logging.error(f"WebSocket异常: {e} (耗时: {process_time:.2f}s)")
    finally:
        await websocket.close()
        logging.info("WebSocket连接已关闭")
