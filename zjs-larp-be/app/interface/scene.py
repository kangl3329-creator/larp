from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any


class Choice(BaseModel):
    btn: str
    state: int
    depends_on: Optional[Dict[str, Dict[str, object]]] = Field(default=[])


class ChoiceGroup(BaseModel):
    group: str
    choices: Optional[List[Choice]] = Field(default=[])


class SceneMsg(BaseModel):
    msg_type: Optional[str] = Field(default='scene')
    node_type: Optional[str] = Field(default='')
    node_name: Optional[str] = Field(default='')
    role: Optional[str] = Field(default='')
    title: Optional[str] = Field(default='')
    chapter: Optional[str] = Field(default='')
    texts: Optional[List[str]] = Field(default=[])
    texts_typewriter: Optional[bool] = Field(default=False)
    imgs: Optional[List[str]] = Field(default=[])
    attachment: Optional[Dict] = Field(default={})
    choice_limit: Optional[int] = Field(default=100)
    choice_type: Optional[str] = Field(default='single')
    choices: Optional[List[Choice]] = Field(default=[])
    best_choices: Optional[List[int]] = Field(default=[])
    reference: Optional[str] = Field(default='')
    choice_groups: Optional[List[ChoiceGroup]] = Field(default=[])


class Scene(BaseModel):
    node_type: Optional[str] = Field(default='')
    node_name: Optional[str] = Field(default='')
    order_maintain: Optional[bool] = Field(default=False)
    msg: Optional[List[SceneMsg]] = Field(default=[])
    transition: Optional[Dict[str, List[str]] | str] = Field(default={})
