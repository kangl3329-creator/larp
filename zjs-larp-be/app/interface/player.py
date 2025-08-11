from fastapi import WebSocket


class Player():
    def __init__(self, role_name: str = None, websocket: WebSocket = None):
        self.role_name: str = role_name
        self.websocket: WebSocket = websocket