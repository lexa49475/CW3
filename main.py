"""Точка входа: загрузка данных и отчёты."""

import argparse
import time

from src.config import COUNTRIES
from src.db import create_tables, get_connection, save_aircraft, save_country
from src.geo import get_country
from src.manager import DBManager
from src.opensky import get_aircraft


def init_db() -> None:
    """Создаёт таблицы в базе данных."""
    connection = get_connection()
    create_tables(connection)
    connection.close()
    print("Таблицы созданы")


def load_data(countries: list) -> None:
    """Собирает страны и самолёты, сохраняет их в базу."""
    connection = get_connection()
    create_tables(connection)
    total = 0

    for name in countries:
        try:
            country = get_country(name)
            aircraft = get_aircraft(country)

            with connection:
                country_id = save_country(connection, country)
                save_aircraft(connection, country_id, aircraft)

            total += len(aircraft)
            print(f"{name}: {len(aircraft)} самолётов")
        except Exception as error:
            print(f"{name}: ошибка — {error}")

        time.sleep(1)

    connection.close()
    print(f"Самолётов получено: {total}")


def show_report(keyword: str) -> None:
    """Печатает все отчёты DBManager."""
    manager = DBManager()

    print("Страны и количество самолётов:")
    for row in manager.get_countries_and_aeroplanes_count():
        print(f"  {row['name']}: {row['aeroplanes_count']}")

    avg_speed = manager.get_avg_speed()
    print(f"\nСредняя скорость: {avg_speed:.2f} м/с")

    fast = manager.get_aeroplanes_with_higher_speed()
    print(f"Самолётов быстрее средней: {len(fast)}")
    for row in fast[:5]:
        print(f"  {row['callsign']}: {row['velocity']:.2f} м/с")

    found = manager.get_aeroplanes_with_keyword(keyword)
    print(f"\nПоиск по позывному «{keyword}»: {len(found)}")
    for row in found[:5]:
        print(f"  {row['callsign']} ({row['country']})")

    manager.close()


def main() -> None:
    """Разбирает аргументы и запускает команду."""
    parser = argparse.ArgumentParser(description="Самолёты над странами")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("init-db", help="создать таблицы")

    load_parser = subparsers.add_parser("load", help="загрузить данные")
    load_parser.add_argument("--country", action="append", dest="countries")

    report_parser = subparsers.add_parser("report", help="показать отчёты")
    report_parser.add_argument("--keyword", default="ACA")

    args = parser.parse_args()

    if args.command == "init-db":
        init_db()
    elif args.command == "load":
        load_data(args.countries or COUNTRIES)
    elif args.command == "report":
        show_report(args.keyword)
    else:
        parser.print_help()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Ошибка: {error}")
