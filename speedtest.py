#!/usr/bin/env python3
"""Замерятель скорости интернета.

Делает N последовательных запросов к указанному URL (например, к тяжёлой
картинке), измеряет время каждого запроса и объём скачанных данных, после чего
печатает в консоль среднее время запроса, суммарный объём и скорость в МБ/с.

Зависимостей нет — используется только стандартная библиотека Python.
"""

import argparse
import sys
import time
import urllib.error
import urllib.request

# 1 мегабайт = 1 000 000 байт (десятичная система, как принято для скорости сети).
BYTES_IN_MB = 1_000_000
DEFAULT_URL = "https://speed.cloudflare.com/__down?bytes=10000000"
DEFAULT_REQUESTS = 10
DEFAULT_TIMEOUT = 60  # секунд на один запрос


def download_once(url: str, timeout: int) -> tuple[float, int]:
    """Скачивает ресурс один раз.

    Возвращает (затраченное время в секундах, объём скачанных данных в байтах).
    """
    request = urllib.request.Request(url, headers={"User-Agent": "speedtest/1.0"})
    start = time.perf_counter()
    downloaded = 0
    with urllib.request.urlopen(request, timeout=timeout) as response:
        # Читаем потоком, чтобы корректно засчитать всё тело ответа и не
        # держать гигантские файлы целиком в памяти.
        while True:
            chunk = response.read(64 * 1024)
            if not chunk:
                break
            downloaded += len(chunk)
    elapsed = time.perf_counter() - start
    return elapsed, downloaded


def run(url: str, count: int, timeout: int) -> int:
    print(f"Адрес:       {url}")
    print(f"Запросов:    {count}")
    print("-" * 60)

    total_time = 0.0
    total_bytes = 0
    ok = 0

    for i in range(1, count + 1):
        try:
            elapsed, downloaded = download_once(url, timeout)
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as exc:
            print(f"Запрос {i:>2}/{count}: ОШИБКА — {exc}")
            continue

        speed_mb = (downloaded / BYTES_IN_MB) / elapsed if elapsed > 0 else 0.0
        total_time += elapsed
        total_bytes += downloaded
        ok += 1
        print(
            f"Запрос {i:>2}/{count}: "
            f"{elapsed:6.3f} с, "
            f"{downloaded / BYTES_IN_MB:8.2f} МБ, "
            f"{speed_mb:7.2f} МБ/с"
        )

    print("-" * 60)
    if ok == 0:
        print("Все запросы завершились ошибкой — нечего измерять.")
        return 1

    avg_time = total_time / ok
    avg_speed_mb = (total_bytes / BYTES_IN_MB) / total_time if total_time > 0 else 0.0

    print(f"Успешных запросов:        {ok}/{count}")
    print(f"Среднее время запроса:    {avg_time:.3f} с")
    print(f"Всего скачано данных:     {total_bytes / BYTES_IN_MB:.2f} МБ")
    print(f"Средняя скорость:         {avg_speed_mb:.2f} МБ/с  "
          f"({avg_speed_mb * 8:.2f} Мбит/с)")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Замерятель скорости интернета: N последовательных запросов к URL."
    )
    parser.add_argument(
        "url",
        nargs="?",
        default=DEFAULT_URL,
        help=f"Адрес, к которому стучаться (по умолчанию: {DEFAULT_URL})",
    )
    parser.add_argument(
        "-n", "--requests",
        type=int,
        default=DEFAULT_REQUESTS,
        help=f"Количество запросов (по умолчанию: {DEFAULT_REQUESTS})",
    )
    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"Таймаут одного запроса в секундах (по умолчанию: {DEFAULT_TIMEOUT})",
    )
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args(sys.argv[1:])
    if args.requests < 1:
        print("Количество запросов должно быть >= 1")
        return 2
    try:
        return run(args.url, args.requests, args.timeout)
    except KeyboardInterrupt:
        print("\nПрервано пользователем.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
