from pydantic import BaseModel


class PageParams(BaseModel):
    page: int = 1
    page_size: int = 20

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class PageResult(BaseModel):
    total: int
    page: int
    page_size: int
    items: list

    @property
    def total_pages(self) -> int:
        return (self.total + self.page_size - 1) // self.page_size
