import json
from dataclasses import asdict

import pytest

from .catalog import Catalog
from .errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidItemError,
    ItemNotFoundError,
    UnsupportedFormatVersionError,
)
from .models import Book


def make_books():
    # Каждый вызов создаёт две книги для теста.
    first = Book(
        "book-001",
        "Гарри Поттер и философский камень",
        "Фэнтези",
        2014,
        "Джоан Роулинг",
        352,
    )
    second = Book(
        "book-002",
        "Вино из одуванчиков",
        "Роман",
        1985,
        "Рэй Брэдбери",
        256,
    )
    return first, second


def test_valid_book():
    first, second = make_books()

    assert first.item_id == "book-001"
    assert second.name == "Вино из одуванчиков"
    assert second.pages == 256


def test_invalid_book():
    # Книга с пустым названием должна вызвать ошибку при создании.
    with pytest.raises(InvalidItemError):
        Book("bad", "   ", "Роман", 1985, "Рэй Брэдбери", 256)


def test_add_get_remove():
    catalog = Catalog()
    book, other_book = make_books()

    catalog.add(book)
    assert len(catalog) == 1
    assert book.item_id in catalog
    assert catalog.get(book.item_id) == book

    catalog.remove(book.item_id)
    assert len(catalog) == 0
    assert book.item_id not in catalog

    # Второй раз удалить ту же книгу уже нельзя.
    with pytest.raises(ItemNotFoundError):
        catalog.remove(book.item_id)


def test_duplicate_id():
    catalog = Catalog()
    book, other_book = make_books()
    catalog.add(book)

    with pytest.raises(DuplicateIdError):
        catalog.add(book)

    # Неудачное добавление не меняет количество книг.
    assert len(catalog) == 1


def test_search():
    catalog = Catalog()
    first, second = make_books()
    catalog.add(first)
    catalog.add(second)

    found = catalog.find_by_category("Роман")
    assert found == [second]

    # Очистка списка результатов не должна удалять книги из каталога.
    found.clear()
    assert len(catalog) == 2

    # Ищем часть названия, написанную заглавными буквами.
    assert catalog.find_by_name("ОДУВАНЧИК") == [second]


def test_iteration_order():
    catalog = Catalog()
    first, second = make_books()

    # Добавляем book-002 раньше book-001, чтобы отличить
    # порядок добавления от сортировки по ID.
    catalog.add(second)
    catalog.add(first)

    assert list(catalog) == [second, first]


def test_save_and_load(tmp_path):
    filename = tmp_path / "books.json"
    catalog = Catalog()
    first, second = make_books()
    catalog.add(first)
    catalog.add(second)

    # Записываем книги и читаем их обратно в другой каталог.
    catalog.save_json(filename)
    loaded = Catalog()
    loaded.read_json(filename)

    assert list(loaded) == [first, second]


def test_corrupted_json(tmp_path):
    filename = tmp_path / "broken.json"
    filename.write_text('{"books": [', encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        Catalog().read_json(filename)


def test_unsupported_version(tmp_path):
    filename = tmp_path / "unknown_version.json"
    filename.write_text('{"format_version": 99, "books": []}', encoding="utf-8")

    with pytest.raises(UnsupportedFormatVersionError):
        Catalog().read_json(filename)


def test_catalog_stays_unchanged_after_error(tmp_path):
    filename = tmp_path / "invalid_book.json"
    old_book, new_book = make_books()

    catalog = Catalog()
    catalog.add(old_book)

    # Первая запись в файле правильная, а у второй ноль страниц.
    # Даём второй записи отдельный ID, чтобы ошибка была именно в страницах.
    valid_record = asdict(new_book)
    invalid_record = valid_record.copy()
    invalid_record["item_id"] = "book-003"
    invalid_record["pages"] = 0

    data = {
        "format_version": 1,
        "books": [valid_record, invalid_record],
    }
    filename.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(InvalidItemError):
        catalog.read_json(filename)

    # Первая запись из файла тоже не попала в рабочий каталог.
    assert list(catalog) == [old_book]