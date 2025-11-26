import asyncio
import logging
import json
from abc import ABC
from core import Response
from http import HTTPStatus
from fastapi import WebSocket, WebSocketDisconnect
from services import online_service
from typing import Dict, Any

logger = logging.getLogger(__name__)


class WebSocketProcessor(ABC):
    def __init__(self, websocket: WebSocket, user_id: str):
        self.websocket = websocket
        self.user_id = user_id
        self.send_queue = asyncio.Queue()  # 发送消息队列（非阻塞发送）
        self.receive_queue = asyncio.Queue()  # 接收消息队列（存储非心跳消息）
        self.is_running = False

    async def process(self) -> Response:
        """主处理入口，启动收发协程并管理连接生命周期"""
        self.is_running = True
        response = Response()

        try:
            await self.websocket.accept()  # 建立WebSocket连接

            # 启动发送和接收消息的协程（独立运行，互不阻塞）
            send_task = asyncio.create_task(self._send_messages())
            receive_task = asyncio.create_task(self._receive_messages())

            # 等待任一任务结束（连接断开或异常）
            done, pending = await asyncio.wait(
                [send_task, receive_task], return_when=asyncio.FIRST_COMPLETED
            )

            # 取消未完成的任务，避免资源泄漏
            for task in pending:
                task.cancel()

            # 传播任务中的异常
            for task in done:
                if task.exception():
                    raise task.exception() from None

        except WebSocketDisconnect:
            logger.info(f"用户 {self.user_id} 断开WebSocket连接")
            response.code = HTTPStatus.NOT_FOUND
            response.message = "连接已断开"
        except Exception as e:
            logger.error(f"用户 {self.user_id} 的WebSocket发生未知异常{type(e)}: {str(e)}", exc_info=True)
            response.code = HTTPStatus.INTERNAL_SERVER_ERROR
            response.message = str(e)
        finally:
            self.is_running = False  # 标记连接已关闭

        return response

    async def _receive_messages(self):
        """持续接收消息，处理心跳ping，并将普通消息存入队列"""
        while self.is_running:
            try:
                # 接收客户端消息（阻塞直到收到消息）
                message = await self.websocket.receive_text()

                # 解析消息并处理
                data = json.loads(message)

                # 处理ping心跳：直接回复pong（不经过队列，确保及时响应）
                if "message" in data and data["message"] == "ping":
                    await self.websocket.send_text(json.dumps({"message": "pong"}))
                    logger.debug(f"用户 {self.user_id} 发送心跳")
                    # 更新在线状态
                    try:
                        online_service.online_user(self.user_id)
                    except:
                        pass
                    continue  # 跳过后续处理，继续等待下一条消息

                # 非心跳消息：存入接收队列，供外部读取
                await self.receive_queue.put(data)
                logger.info(f"用户 {self.user_id} 发送消息：{data}")

            except json.JSONDecodeError:
                logger.error(f"用户 {self.user_id} 发送的消息格式无效（非JSON）")
                await self.send_json({"error": "无效的JSON格式", "success": False})
            except WebSocketDisconnect:
                logger.info(f"用户 {self.user_id} 断开WebSocket连接")
                self.is_running = False
            except Exception as e:
                logger.error(f"用户 {self.user_id} 的WebSocket接收消息异常: {str(e)}", exc_info=True)
                if self.is_running:
                    raise  # 仅在连接正常时传播异常

    async def _send_messages(self):
        """从发送队列中取消息并发送（非阻塞发送）"""
        while self.is_running:
            try:
                # 从队列取消息（超时1秒用于检查连接状态）
                message = await asyncio.wait_for(self.send_queue.get(), timeout=1.0)
                logger.info(f"从发送队列取到消息：{message}，准备发送给用户 {self.user_id}")
                # 发送消息
                await self.websocket.send_text(json.dumps(message))
                logger.info(f"成功将消息 '{message}' 发送给用户 {self.user_id}")
                self.send_queue.task_done()  # 标记消息已处理
            except asyncio.TimeoutError:
                continue  # 超时不处理，继续循环检查连接状态
            except Exception as e:
                logger.error(f"用户 {self.user_id} 的WebSocket发送消息异常: {str(e)}", exc_info=True)
                if self.is_running:
                    raise  # 仅在连接正常时传播异常

    async def send_json(self, data: Dict[str, Any]):
        """发送消息（非阻塞，将消息存入发送队列）"""
        if not self.is_running:
            raise RuntimeError(f"用户 {self.user_id} 已离线，无法向该用户发送消息")
        await self.send_queue.put(data)

    async def receive_json(self, timeout: float = None) -> Dict[str, Any]:
        """从接收队列读取消息（可设置超时）"""
        if not self.is_running:
            raise RuntimeError(f"用户 {self.user_id} 已离线，无法接收来自该用户的消息")
        if timeout:
            return await asyncio.wait_for(self.receive_queue.get(), timeout=timeout)
        else:
            return await self.receive_queue.get()
