import json
from dataclasses import asdict

from .errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidItemError,
    ItemNotFoundError,
    UnsupportedFormatVersionError,
)
from .models import Book


FORMAT_VERSION = 1


class Catalog:
    """Хранит книги и перебирает их в порядке добавления."""

    def __init__(self):
        # Ключ словаря — ID, значение — книга.
        self._books = {}

    def add(self, book) -> None:
        if not isinstance(book, Book):
            raise InvalidItemError("В каталог можно добавить только книгу")

        # Занятый ключ нельзя перезаписывать.
        if book.item_id in self._books:
            raise DuplicateIdError(f"ID {book.item_id} уже занят")

        self._books[book.item_id] = book

    def get(self, item_id):
        if item_id not in self._books:
            raise ItemNotFoundError(f"Книга с ID {item_id} не найдена")

        return self._books[item_id]

    def remove(self, item_id):
        if item_id not in self._books:
            raise ItemNotFoundError(f"Книга с ID {item_id} не найдена")

        del self._books[item_id]

    def find_by_category(self, category):
        # Поиск каждый раз собирает новый список.
        found_books = []
        for book in self._books.values():
            if book.category == category:
                found_books.append(book)

        return found_books

    def find_by_name(self, query):
        found_books = []
        query = query.lower()

        # Ищем часть названия. Регистр запроса и книги приводим к одному виду.
        for book in self._books.values():
            if query in book.name.lower():
                found_books.append(book)

        return found_books

    def __len__(self):
        # Вызывается при len(catalog).
        return len(self._books)

    def __contains__(self, item_id):
        # Вызывается при проверке item_id in catalog.
        return item_id in self._books

    def __iter__(self):
        # Вызывается при переборе for book in catalog.
        return iter(self._books.values())

    def save_json(self, filename):
        records = []

        for book in self:
            # asdict превращает поля Book в обычный словарь.
            records.append(asdict(book))

        data = {"format_version": FORMAT_VERSION, "books": records}

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def read_json(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            raise CorruptedFileError("Не удалось прочитать JSON-файл")

        if not isinstance(data, dict) or "format_version" not in data:
            raise CorruptedFileError("В файле нет данных каталога с версией")

        version = data["format_version"]
        if type(version) is not int or version != FORMAT_VERSION:
            raise UnsupportedFormatVersionError("Неподдерживаемая версия формата")

        records = data.get("books")
        if not isinstance(records, list):
            raise CorruptedFileError("Поле books должно быть списком")

        # Проверяем все книги в отдельном каталоге.
        loaded_catalog = Catalog()

        for record in records:
            try:
                # Ключи словаря становятся именами аргументов Book.
                book = Book(**record)
            except TypeError:
                raise CorruptedFileError("Запись книги имеет неверный набор полей")

            loaded_catalog.add(book)

        # Меняем рабочий каталог только после успешной загрузки всех книг.
        self._books = loaded_catalog._books