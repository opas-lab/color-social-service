from core import Response, Singleton
from http import HTTPStatus
from services import friend_service


class FriendManager(metaclass=Singleton):
    # Singleton class to manage friends
    def add_friend(self, user_id, friend_id, notes, session):
        """Add a new friend"""
        try:
            friend = friend_service.add_friend(user_id, friend_id, notes, session)
            return Response(data=friend.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_friend(self, user_id, friend_id, session):
        """Retrieve a friend"""
        try:
            friend = friend_service.get_friend(user_id, friend_id, session).to_dict()
            return Response(data=friend)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_friends(self, user_id: str, page_num: int, page_size: int, session):
        """Retrieve all friends"""
        try:
            friends = friend_service.get_friends(user_id, page_num, page_size, session)
            return Response(data=friends)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def delete_friend(self, user_id, friend_id, session):
        """Delete a friend"""
        try:
            friend = friend_service.delete_friend(user_id, friend_id, session).to_dict()
            return Response(data=friend)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def update_notes(self, user_id, friend_id, notes, session):
        try:
            friend = friend_service.update_notes(user_id, friend_id, notes, session)
            return Response(data=friend.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_notes(self, user_id, session):
        try:
            notes = friend_service.get_notes(user_id, session)
            return Response(data=notes)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))


friend_manager = FriendManager()
