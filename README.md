# Проект 3. Поиск информации с подключением БД

Курсовая работа модуля 5 «Работа с базами данных» курса Skypro
«Python-разработчик».

Программа получает координаты стран через Nominatim, собирает самолёты
в их воздушном пространстве через OpenSky и сохраняет данные в PostgreSQL.
Класс `DBManager` выполняет пять отчётов из технического задания.

## Стек

- Python 3.12+
- PostgreSQL 14+
- `requests` — запросы к API
- `psycopg2-binary` — работа с PostgreSQL
- `python-dotenv` — настройки из `.env`
- `pytest`, `responses` — тесты

## Установка и запуск

1. Создать виртуальное окружение и установить зависимости:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Скопировать `.env.sample` в `.env` и заполнить доступы к PostgreSQL:

```bash
cp .env.sample .env
```

3. Создать базу данных:

```bash
createdb airspace
```

4. Создать таблицы:

```bash
python main.py init-db
```

5. Загрузить данные по 10 странам:

```bash
python main.py load
```

Или только по выбранным странам:

```bash
python main.py load --country Germany --country France
```

6. Посмотреть отчёты:

```bash
python main.py report --keyword ACA
```

## Переменные окружения

| Переменная | Обязательна | По умолчанию |
| --- | --- | --- |
| `POSTGRES_DB` | да | — |
| `POSTGRES_USER` | да | — |
| `POSTGRES_PASSWORD` | нет | пустая строка |
| `POSTGRES_HOST` | нет | `localhost` |
| `POSTGRES_PORT` | нет | `5432` |

## Структура

```text
main.py              команды init-db, load, report
src/
  config.py          настройки и список стран
  geo.py             Nominatim: координаты и bounding box
  opensky.py         OpenSky: самолёты
  db.py              подключение, таблицы, сохранение
  manager.py         класс DBManager
tests/               тесты
.env.sample          образец настроек
requirements.txt     зависимости
```

## Таблицы

```sql
countries (
    id, name, display_name, latitude, longitude,
    bbox_min_lat, bbox_max_lat, bbox_min_lon, bbox_max_lon,
    created_at
)

aircraft (
    id, icao24, callsign, origin_country, country_id,
    longitude, latitude, baro_altitude, geo_altitude,
    velocity, true_track, vertical_rate, on_ground,
    squawk, spi, position_source, snapshot_time, created_at
)
```

`aircraft.country_id` ссылается на `countries.id`. Пара
`(icao24, country_id, snapshot_time)` уникальна, поэтому повторная
загрузка того же снимка не создаёт дублей.

## Класс DBManager

| Метод | Что возвращает |
| --- | --- |
| `get_countries_and_aeroplanes_count()` | Страны и количество самолётов в каждой |
| `get_all_aeroplanes()` | Все самолёты с названием страны |
| `get_avg_speed()` | Средняя скорость самолётов в воздухе |
| `get_aeroplanes_with_higher_speed()` | Самолёты со скоростью выше средней |
| `get_aeroplanes_with_keyword(keyword)` | Самолёты с фрагментом позывного |

Средняя скорость считается без `NULL` и самолётов на земле, иначе
показатель занижается.

## Пример вывода

```text
Страны и количество самолётов:
  Austria: 137
  Belgium: 65
  France: 9273
  Germany: 396
  Italy: 424
  Netherlands: 1418
  Poland: 93
  Spain: 451
  Switzerland: 115
  United Kingdom: 351

Средняя скорость: 182.33 м/с
Самолётов быстрее средней: 7300
  ACI500: 1773.30 м/с
  SVI1240: 743.54 м/с

Поиск по позывному «ACA»: 73
  ACA100 (France)
  ACA1002 (France)
```

Числа зависят от момента снимка. Важен формат отчётов и то, что в первом
отчёте есть все 10 стран.

## Тесты

```bash
pytest
```

Тесты базы данных используют отдельную базу `airspace_test` и создают её
автоматически.

## Особенности

- 10 стран: в ТЗ минимум 4, в критериях оценки — минимум 10 строк
  в таблице стран.
- Nominatim требует свой `User-Agent` и не больше одного запроса
  в секунду, поэтому между странами есть пауза.
- OpenSky используется без авторизации.
- Каждый запуск `load` сохраняет новый снимок. Уникальность
  `(icao24, country_id, snapshot_time)` не даёт дублей внутри снимка.
- Если по одной стране произошла ошибка, остальные страны загружаются.

## Автор

Кириллов Алексей, GitHub: [Lexa152](https://github.com/Lexa152).
