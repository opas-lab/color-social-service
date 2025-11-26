import logging
from datetime import datetime, timedelta
from entities import Online
from sqlalchemy.orm import Session
from sqlalchemy import delete, func
from services.base_service import BaseService
from services.user_service import user_service

logger = logging.getLogger(__name__)


class OnlineService(BaseService):
    def online_user(self, user_id, session: Session = None) -> Online:
        with self._get_session(session) as session:
            try:
                online = self.get_online(user_id, session)
                if online:
                    online.heart_beat = func.now()
                else:
                    online = Online(user_id=user_id)
                    session.add(online)
                    try:
                        user_service.add_user(user_id)
                    except:
                        pass
                session.commit()
                return online
            except Exception as e:
                session.rollback()
                raise e

    def offline_user(self, user_id, session: Session = None) -> Online:
        with self._get_session(session) as session:
            try:
                online = self.get_online(user_id, session)
                if not online:
                    raise ValueError("User is offline")
                # If the user is online, delete the record
                session.delete(online)
                session.commit()
                return online
            except Exception as e:
                session.rollback()
                raise e

    def get_online(self, user_id, session: Session = None) -> Online:
        with self._get_session(session) as session:
            try:
                user = session.query(Online).filter_by(user_id=user_id).first()
                return user
            except Exception as e:
                session.rollback()
                raise e

    def delete_online_before(self, seconds: float, session: Session = None) -> int:
        with self._get_session(session) as session:
            try:
                if seconds <= 0:
                    raise ValueError("时间必须大于0")

                threshold = datetime.now() - timedelta(seconds=seconds)
                stmt = delete(Online).where(Online.heart_beat < threshold)
                result = session.execute(stmt)
                session.commit()
                deleted_count = result.rowcount
                logger.debug(
                    f"已删除 {deleted_count} 条 {seconds} 秒前的记录（阈值时间: {threshold}）"
                )
                return deleted_count
            except Exception as e:
                session.rollback()
                raise e


online_service = OnlineService()
