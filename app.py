import logging
from config import CFG
from entities.database import database
from fastapi import Body, Depends, FastAPI, Form, Query, Request, WebSocket
from managers import online_manager, friend_manager, web_socket_manager
from sqlalchemy.orm import Session

# 配置日志
level = CFG.log.level.upper() if isinstance(CFG.log.level, str) else CFG.log.level
logging.basicConfig(level=level)
logging.getLogger().setLevel(level=level)
logger = logging.getLogger(__name__)

# 创建FastAPI应用实例
app = FastAPI(
    title="Social Service API",
    root_path=CFG.api.root_path,
    docs_url=CFG.api.docs_url,
    redoc_url=CFG.api.redoc_url,
)


###
# 用户上下线管理
###
@app.post("/api/v1/users/{user_id}/online", summary="用户上线", tags=["用户上下线管理"])
async def online_user(
    request: Request, user_id: str, session: Session = Depends(database.get_session)
):
    return online_manager.online_user(user_id, session)


@app.post("/api/v1/users/{user_id}/offline", summary="用户下线", tags=["用户上下线管理"])
async def offline_user(
    request: Request, user_id: str, session: Session = Depends(database.get_session)
):
    return online_manager.offline_user(user_id, session)


###
# 好友管理
###
@app.post("/api/v1/users/{user_id}/friends/{friend_id}", summary="添加好友", tags=["好友管理"])
async def add_friend(
    request: Request,
    user_id: str,
    friend_id: str,
    notes: str = Form(""),
    session: Session = Depends(database.get_session),
):
    return friend_manager.add_friend(user_id, friend_id, notes, session)


@app.delete(
    "/api/v1/users/{user_id}/friends/{friend_id}", summary="删除好友", tags=["好友管理"]
)
async def delete_friend(
    request: Request,
    user_id: str,
    friend_id: str,
    session: Session = Depends(database.get_session),
):
    return friend_manager.delete_friend(user_id, friend_id, session)


@app.get("/api/v1/users/{user_id}/friends", summary="查询好友列表", tags=["好友管理"])
async def get_friends(
    request: Request,
    user_id: str,
    page_num: int = Query(1, description="页码，默认值为1"),
    page_size: int = Query(10, description="每页数量，默认值为10", ge=1, le=100),
    session: Session = Depends(database.get_session),
):
    return friend_manager.get_friends(user_id, page_num, page_size, session)


@app.put("/api/v1/users/{user_id}/friends/{friend_id}", summary="修改备注", tags=["好友管理"])
async def update_notes(
    request: Request,
    user_id: str,
    friend_id: str,
    notes: str = Form(""),
    session: Session = Depends(database.get_session),
):
    return friend_manager.update_notes(user_id, friend_id, notes, session)


@app.get("/api/v1/users/{user_id}/notes", summary="查询好友备注", tags=["好友管理"])
async def get_notes(
    request: Request, user_id: str, session: Session = Depends(database.get_session)
):
    return friend_manager.get_notes(user_id, session)


###
# 端侧工具调用
###
@app.websocket(
    "/api/v1/users/{user_id}/ws",
    name="开启WS连接为端侧工具调用做准备",
)
async def connect(websocket: WebSocket, user_id: str):
    return await web_socket_manager.connect(websocket, user_id)


@app.post(
    "/api/v1/users/{user_id}/tool_call",
    summary="调用端侧工具",
    tags=["端侧工具调用"],
)
async def call_tool(
    request: Request,
    user_id: str,
    arguments: dict = Body(
        ...,
        description="""{
            "tool_call_id": "string",
            "url": "string",
            "name": "string",
            "arguments": {},
        }""",
    ),
):
    return await web_socket_manager.call_tool(user_id, arguments)


# 启动FastAPI应用
if __name__ == "__main__":
    import uvicorn

    config = uvicorn.Config(app, host="0.0.0.0", port=5000, log_level=CFG.log.level)
    server = uvicorn.Server(config)
    server.run()
