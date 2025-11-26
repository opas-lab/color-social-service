from sqlalchemy.orm import Session
from entities import Friend
from entities.pagination import Pagination
from services.base_service import BaseService
from services.user_service import user_service


class FriendService(BaseService):
    def add_friend(self, user_id, friend_id, notes, session: Session = None) -> Friend:
        with self._get_session(session) as session:
            try:
                if user_id == friend_id:
                    raise ValueError("User_id should not be same as friend_id")
                friend = friend_service.get_friend(user_id, friend_id, session)
                if friend:
                    return friend
                users = user_service.get_users([user_id, friend_id])
                if len(users.items) < 2:
                    raise ValueError("User not found")
                friend1 = Friend(user_id=user_id, friend_id=friend_id, notes=notes)
                friend2 = Friend(user_id=friend_id, friend_id=user_id)
                session.add_all([friend1, friend2])
                session.commit()
                return friend1
            except Exception as e:
                session.rollback()
                raise e

    def get_friends(
        self,
        user_id: str = None,
        page_num: int = 1,
        page_size: int = 10,
        session: Session = None,
    ) -> Pagination:
        with self._get_session(session) as session:
            try:
                friends = session.query(Friend)
                if user_id:
                    friends = friends.filter(Friend.user_id == user_id)
                friends = friends.order_by(Friend.user_id)
                paginated_friends = Pagination(friends, page_num, page_size)
                friend_ids = [friend["friend_id"] for friend in paginated_friends.items]
                try:
                    if friend_ids:
                        users = user_service.get_users(friend_ids)
                        user_map = {user["id"]: user for user in users.items}
                        for friend in paginated_friends.items:
                            if user := user_map.get(friend["friend_id"]):
                                if user["name"]:
                                    friend["name"] = user["name"]
                                else:
                                    friend["name"] = friend["friend_id"]
                except:
                    pass
                return paginated_friends
            except Exception as e:
                session.rollback()
                raise e

    def get_friend(self, user_id, friend_id, session: Session = None) -> Friend:
        with self._get_session(session) as session:
            try:
                friend = (
                    session.query(Friend)
                    .filter(
                        ((Friend.user_id == user_id) & (Friend.friend_id == friend_id))
                        | (
                            (Friend.user_id == friend_id)
                            & (Friend.friend_id == user_id)
                        )
                    )
                    .first()
                )
                return friend
            except Exception as e:
                session.rollback()
                raise e

    def delete_friend(self, user_id, friend_id, session: Session = None):
        with self._get_session(session) as session:
            try:
                if user_id == friend_id:
                    raise ValueError("User_id should not be same as friend_id")
                friend = self.get_friend(
                    user_id=user_id, friend_id=friend_id, session=session
                )
                if not friend:
                    raise ValueError("Friend not found")
                session.delete(friend)
                friend1 = self.get_friend(
                    user_id=friend_id, friend_id=user_id, session=session
                )
                if friend1:
                    session.delete(friend1)
                session.commit()
                return friend
            except Exception as e:
                session.rollback()
                raise e

    def update_notes(
        self, user_id, friend_id, notes, session: Session = None
    ) -> Friend:
        with self._get_session(session) as session:
            try:
                friend = (
                    session.query(Friend)
                    .filter(
                        (Friend.user_id == user_id) & (Friend.friend_id == friend_id)
                    )
                    .first()
                )
                if not friend:
                    raise ValueError("Friend not found")
                friend.notes = notes
                session.merge(friend)
                session.commit()
                return friend
            except Exception as e:
                session.rollback()
                raise e

    def get_notes(self, user_id, session: Session = None) -> list:
        with self._get_session(session) as session:
            try:
                notes_list = (
                    session.query(Friend.notes)
                    .filter(Friend.friend_id == user_id)
                    .all()
                )
                notes = [
                    row.notes
                    for row in notes_list
                    if row.notes is not None and row.notes.strip() != ""
                ]
                return notes
            except Exception as e:
                session.rollback()
                raise e


friend_service = FriendService()
