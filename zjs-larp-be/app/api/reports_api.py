# --- 4. API 接口实现 ---
import warnings
from datetime import datetime

from fastapi import APIRouter, Body, Depends, Query
from sqlmodel import SQLModel, Field, Session, select, create_engine
from app.models.GameAction import GameAction
from app.models.User import User
from app.models.GameScore import GameScore
from typing import Dict, Tuple, Optional, List,Generic,TypeVar
from app.utils.sql_op import get_engine
from pydantic import BaseModel # <-- Import BaseModel for API-only models
from sqlalchemy import func
from app.models.Game import Game # 1. 确保导入了 Game 模型
from app.models.GameToken import GameToken

import logging
logging.getLogger("sqlalchemy.engine").setLevel(logging.ERROR)
warnings.simplefilter("ignore")

router = APIRouter()

# 数据库会话依赖项 (Dependency)
# 它为每个请求创建一个新的数据库会话，并在请求结束后关闭它
def get_session():
    with Session(get_engine()) as session:
        yield session
# --- 2. 定义 API 响应模型 ---
# 这个模型精确匹配 SQL 查询的 SELECT 子句，用于数据校验和 API 文档生成
class ReportQuery(BaseModel):
    """
    定义 POST 请求体的结构
    """
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    node_name: Optional[str] = None
    chapter: Optional[str] = None
    username: Optional[str] = None
    # --- ✨ 新增 class_name 字段 ✨ ---
    class_name: Optional[str] = None # 设为可选，支持模糊查询
    # 分页参数也放入请求体
    page: int = Field(1, ge=0)
    size: int = Field(100, ge=1, le=1000)

class ReportDetail(SQLModel):
    # --- ✨ 新增 class_name 字段 ✨ ---
    class_name: Optional[str]
    username: Optional[str]
    node_name: Optional[str]
    chapter: Optional[str]
    role_name: Optional[str]
    state_id: Optional[str]
    correct_state_id: Optional[str]
    user_choices: Optional[str]
    best_choices: Optional[str]
    score: Optional[int]
    create_at: datetime

T = TypeVar('T')
class Page(BaseModel, Generic[T]):
    """
    通用分页响应模型
    """
    items: List[T]
    total: int
# --- 4. API 接口实现 (已更新) ---
@router.post(
    "/reports-query",
    response_model=Page[ReportDetail],
    summary="通过 POST 请求查询详细的游戏报告记录"
)
def query_detailed_reports(
        *,
        session: Session = Depends(get_session),
        query_params: ReportQuery = Body(...)
):
    """
    ### 功能
    查询游戏记录，返回结果中包含班级名称 (class_name)。
    """

    # --- 1. 构建基础 JOIN 查询 (保持不变) ---
    base_stmt = (
        select(
            GameScore.node_name, GameScore.chapter, GameScore.role_name,
            GameScore.state_id, GameScore.correct_state_id, GameScore.user_choices,
            GameScore.best_choices, GameScore.score,
            GameAction.create_at,
            User.username,
            GameToken.class_name
        )
        .join(GameAction, GameScore.action_id == GameAction.id)
        .join(User, GameAction.user_id == User.id, isouter=True)
        .join(Game, GameAction.game_id == Game.game_id, isouter=True)
        .join(GameToken, Game.token == GameToken.token, isouter=True)
    )

    # --- 2. 动态应用筛选条件 (增加 class_name) ---
    if query_params.start_time:
        base_stmt = base_stmt.where(GameAction.create_at >= query_params.start_time)
    if query_params.end_time:
        base_stmt = base_stmt.where(GameAction.create_at <= query_params.end_time)
    if query_params.node_name:
        base_stmt = base_stmt.where(GameScore.node_name.like(f"%{query_params.node_name}%"))
    if query_params.chapter:
        base_stmt = base_stmt.where(GameScore.chapter.like(f"%{query_params.chapter}%"))
    if query_params.username:
        base_stmt = base_stmt.where(User.username.like(f"%{query_params.username}%"))

    # --- ✨ 新增：应用 class_name 筛选条件 ✨ ---
    if query_params.class_name:
        base_stmt = base_stmt.where(GameToken.class_name.like(f"%{query_params.class_name}%"))

    # --- 3. 修正 COUNT 查询 (增加 class_name) ---
    count_stmt = select(func.count(GameScore.id)).select_from(GameScore)
    # 重新应用与 base_stmt 相同的 JOIN 和 WHERE 条件
    count_stmt = count_stmt.join(GameAction, GameScore.action_id == GameAction.id) \
        .join(User, GameAction.user_id == User.id, isouter=True) \
        .join(Game, GameAction.game_id == Game.game_id, isouter=True) \
        .join(GameToken, Game.token == GameToken.token, isouter=True)  # <-- 确保 COUNT 查询也 JOIN 了 GameToken

    if query_params.start_time:
        count_stmt = count_stmt.where(GameAction.create_at >= query_params.start_time)
    if query_params.end_time:
        count_stmt = count_stmt.where(GameAction.create_at <= query_params.end_time)
    if query_params.node_name:
        count_stmt = count_stmt.where(GameScore.node_name.like(f"%{query_params.node_name}%"))
    if query_params.chapter:
        count_stmt = count_stmt.where(GameScore.chapter.like(f"%{query_params.chapter}%"))
    if query_params.username:
        count_stmt = count_stmt.where(User.username.like(f"%{query_params.username}%"))

    # --- ✨ 新增：在 COUNT 查询中也应用 class_name 筛选 ✨ ---
    if query_params.class_name:
        count_stmt = count_stmt.where(GameToken.class_name.like(f"%{query_params.class_name}%"))

    total = session.exec(count_stmt).one()

    if total == 0:
        return Page(items=[], total=0, page=query_params.page, size=query_params.size)

    # --- 4. & 5. 排序、分页和结果处理 (保持不变) ---
    skip = (query_params.page - 1) * query_params.size if query_params.page > 0 else 0
    data_stmt = (
        base_stmt
        .order_by(GameAction.create_at.desc())
        .offset(skip)
        .limit(query_params.size)
    )

    results = session.exec(data_stmt).mappings().all()
    report_list = [ReportDetail.model_validate(row) for row in results]

    return Page(
        items=report_list,
        total=total,
        page=query_params.page,
        size=query_params.size
    )

# --- ✨ 新增：为 Game 查询接口定义响应模型 ✨ ---
class GameDetail(SQLModel):
    id: Optional[int]
    user_id: str
    role_name: str
    token: str
    game_id: str
    create_at: datetime
    # --- ✨ 新增 username 字段 ✨ ---
    username: Optional[str] # 设为 Optional 以增加健壮


# --- ✨ 这里是修改后的接口 ✨ ---
@router.get(
    "/game-by-token",
    response_model=List[GameDetail],
    summary="根据 Token 查询游戏记录（包含用户名）"
)
def get_game_by_token(
        *,
        session: Session = Depends(get_session),
        token: str = Query(..., description="要查询的游戏令牌")
):
    """
    ### 功能
    根据提供的 token，查询所有匹配的 `t_game` 记录，
    并关联 `t_user` 表以获取 `username`。
    """
    # 1. 构建一个 JOIN 查询
    #    我们同时 select Game 对象和 User.username 字段
    statement = (
        select(Game, User.username)
        .join(User, Game.user_id == User.id, isouter=True)  # 使用 LEFT JOIN (isouter=True) 更安全
        .where(Game.token == token)
    )

    # 2. 执行查询，获取所有匹配的结果
    #    results 将是一个包含 (Game, username) 元组的列表
    results = session.exec(statement).all()

    # 3. 将查询结果组装成 GameDetail 对象列表
    response_list = []
    for game_record, username in results:
        # a. 将 Game ORM 对象转换为字典
        game_data = game_record.model_dump()
        # b. 将关联查询到的 username 添加到字典中
        game_data['username'] = username
        # c. 使用更新后的字典创建 GameDetail Pydantic 模型实例
        response_list.append(GameDetail(**game_data))

    return response_list