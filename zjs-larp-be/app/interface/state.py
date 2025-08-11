from typing import Dict, List
from app.interface.scene import Scene
from pydantic import BaseModel, Field
from typing import Optional
class StateRes(BaseModel):
    msg_type: str = Field(default='state')
    state_full: bool = Field(default=True)
    state_obj: Optional[Dict[str, Dict | None]] = Field(default=[])
    order_maintain: bool = Field(default=False)
    order: Optional[List[str]] = Field(default=[])