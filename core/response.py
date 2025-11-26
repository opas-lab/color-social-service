from http import HTTPStatus
from typing import Any, Optional
from pydantic import BaseModel


class Response(BaseModel):
    code: int = HTTPStatus.OK
    message: str = HTTPStatus.OK.phrase
    data: Optional[Any] = None
