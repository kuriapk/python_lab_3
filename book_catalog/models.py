from dataclasses import dataclass

from .errors import InvalidItemError


@dataclass(frozen=True)
class Book:
    item_id: str
    name: str
    category: str
    year: int
    author: str
    pages: int

    def __post_init__(self):
        text_fields = {
            "ID": self.item_id,
            "Название": self.name,
            "Категория": self.category,
            "Автор": self.author,
        }

        for field_name, value in text_fields.items():
            if not isinstance(value, str):
                raise InvalidItemError(f"{field_name}: нужна строка")

            if value.strip() == "":
                raise InvalidItemError(f"{field_name}: строка не должна быть пустой")

        if type(self.year) is not int or self.year <= 0:
            raise InvalidItemError("Год должен быть положительным целым числом")

        if type(self.pages) is not int or self.pages <= 0:
            raise InvalidItemError("Число страниц должно быть положительным целым числом")