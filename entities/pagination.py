from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate


class Pagination(Page):

    def __init__(self, items, page_num, page_size):
        paginated = paginate(items, Params(page=page_num, size=page_size))
        super().__init__(
            items=[item.to_dict() for item in paginated.items],
            total=paginated.total,
            page=paginated.page,
            size=paginated.size,
            pages=paginated.pages
        )
