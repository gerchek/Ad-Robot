import argparse
import sys
import time
import urllib.request
from http.client import HTTPException
from urllib.error import URLError

MB = 1_000_000
DEFAULT_URL = "https://speed.cloudflare.com/__down?bytes=10000000"


def measure(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": "speedtest"})
    start = time.perf_counter()
    size = 0
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            size += len(chunk)
    return time.perf_counter() - start, size


def main():
    parser = argparse.ArgumentParser(
        description="Замер скорости скачивания: N последовательных запросов к адресу."
    )
    parser.add_argument("url", nargs="?", default=DEFAULT_URL)
    parser.add_argument("-n", "--requests", type=int, default=10)
    parser.add_argument("-t", "--timeout", type=int, default=60)
    args = parser.parse_args()

    print(f"URL: {args.url}")
    print(f"Запросов: {args.requests}\n")

    total_time = 0.0
    total_size = 0
    done = 0

    for i in range(1, args.requests + 1):
        try:
            elapsed, size = measure(args.url, args.timeout)
        except (URLError, HTTPException, OSError) as e:
            print(f"[{i}/{args.requests}] ошибка: {e}")
            continue

        total_time += elapsed
        total_size += size
        done += 1
        speed = size / MB / elapsed if elapsed else 0
        print(f"[{i}/{args.requests}] {elapsed:.3f} c, {size / MB:.2f} МБ, {speed:.2f} МБ/с")

    if not done:
        print("\nНи один запрос не прошёл.")
        return 1

    avg_time = total_time / done
    avg_speed = total_size / MB / total_time if total_time else 0

    print()
    print(f"Среднее время запроса: {avg_time:.3f} c")
    print(f"Скачано всего: {total_size / MB:.2f} МБ")
    print(f"Средняя скорость: {avg_speed:.2f} МБ/с ({avg_speed * 8:.2f} Мбит/с)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
