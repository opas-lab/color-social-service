import logging
from config import CFG
from core import Response, Singleton
from fastapi import WebSocket
from managers.web_socket_processor import WebSocketProcessor

logger = logging.getLogger(__name__)


class WebSocketManager(metaclass=Singleton):
    # Singleton class to manage web socket connections

    def __init__(self):
        self.web_socket_processors = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        wsp = WebSocketProcessor(websocket=websocket, user_id=user_id)
        self.web_socket_processors[user_id] = wsp
        return await wsp.process()

    async def call_tool(self, user_id: str, arguments: dict):
        try:
            wsp = self.web_socket_processors[user_id]

            logger.info(f"正在向用户 {user_id} 发送工具调用请求...{arguments}")
            await wsp.send_json(arguments)
            logger.info(f"成功向用户 {user_id} 发送工具调用请求")

            logger.info(f"正在等待来自用户 {user_id} 的工具调用结果...")
            result = await wsp.receive_json(CFG.api.timeout)
            logger.info(f"收到来自用户 {user_id} 的工具调用结果: {result}")
        except Exception as e:
            message = f"请求用户 {user_id} 执行工具调用时发生异常：{str(e)}"
            logger.error(message)
            result = {
                "tool_call_id": arguments["tool_call_id"],
                "isError": True,
                "result": {"content": [{"type": "text", "text": message}]},
            }
        return Response(data=result)


web_socket_manager = WebSocketManager()
