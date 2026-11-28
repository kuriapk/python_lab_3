from .catalog import Catalog
from .models import Book


def main():
    catalog = Catalog()

    # Создаём две книги с разными ID.
    first_book = Book(
        item_id="book-001",
        name="Гарри Поттер и философский камень",
        category="Фэнтези",
        year=2014,
        author="Джоан Роулинг",
        pages=352,
    )
    second_book = Book(
        item_id="book-002",
        name="Вино из одуванчиков",
        category="Роман",
        year=1985,
        author="Рэй Брэдбери",
        pages=256,
    )

    # Добавляем книги в каталог и сохраняем его в файл.
    catalog.add(first_book)
    catalog.add(second_book)
    catalog.save_json("books.json")

    # Выводим книги в порядке добавления.
    print(f"Книг в каталоге: {len(catalog)}")
    for book in catalog:
        print(f"{book.item_id}: {book.name} — {book.author}")


# Вызываем main() при запуске модуля.
if __name__ == "__main__":
    main()