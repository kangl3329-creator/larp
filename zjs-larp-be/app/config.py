from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GAME_STATES_FILE: str = "data/game_states.json"
    WEBSOCKET_PING_INTERVAL: int = 20
    WEBSOCKET_PING_TIMEOUT: int = 30

settings = Settings() 