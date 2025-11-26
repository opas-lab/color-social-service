import logging
import threading
from http import HTTPStatus
from core import Response, Singleton
from services import online_service
from config import CFG

logger = logging.getLogger(__name__)


class OnlineManager(metaclass=Singleton):
    # Singleton class to manage online users
    def __init__(self):
        self._start_cleanup_cycle()
        logger.info(f"在线用户清理任务已启动，间隔: {CFG.online.heart_beat * 2}秒")

    @classmethod
    def _start_cleanup_cycle(cls):
        def _cleanup():
            try:
                online_service.delete_online_before(
                    seconds=CFG.online.heart_beat
                )
            except Exception as e:
                logger.error(f"清理失败: {e}")
            finally:
                threading.Timer(CFG.online.heart_beat * 2, _cleanup).start()

        _cleanup()

    def online_user(self, user_id, session):
        """Online a user"""
        try:
            online = online_service.online_user(user_id, session).to_dict()
            return Response(data=online)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def offline_user(self, user_id, session):
        """Offline a user"""
        try:
            online = online_service.offline_user(user_id, session).to_dict()
            return Response(data=online)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))


online_manager = OnlineManager()
