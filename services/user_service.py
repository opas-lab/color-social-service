import requests
from config import CFG
from core import Singleton
from fastapi_pagination import Page
from http import HTTPStatus
from typing import List



class UserService(metaclass=Singleton):
    def get_users(
        self,
        user_ids: List[str] = None,
        page_num: int = 1,
        page_size: int = 100,
    ) -> Page:
        params = {
            "user_ids": user_ids,
            "page_num": page_num,
            "page_size": page_size,
        }
        response = requests.get(
            url=f"{CFG.store.api_base}/api/v1/users", params=params
        )
        response.raise_for_status()
        response = response.json()
        if response["code"] != HTTPStatus.OK:
            raise RuntimeError(response["message"])
        return Page(**(response["data"]))

    def add_user(
        self,
        user_id: str
    ) -> dict:
        response = requests.post(
            url=f"{CFG.store.api_base}/api/v1/users/{user_id}"
        )
        response.raise_for_status()
        response = response.json()
        if response["code"] != HTTPStatus.OK:
            raise RuntimeError(response["message"])
        return response["data"]


user_service = UserService()
