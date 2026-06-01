"""
Бонусное задание: демонстрация многозадачности.
Вариант 8 — Math Server:
  А. Потоки принимают и ставят в очередь входящие TCP-запросы (имитация).
  Б. Поиск всех простых чисел в диапазоне до 10^6.
  В. Асинхронное вычисление первых 15 чисел ряда Фибоначчи.
"""
import asyncio
import logging
import time
import queue
import threading
import multiprocessing
from functools import partial
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
import json

logger = logging.getLogger('parallel')


# ─────────────────────────────────────────────────────────────
# Задача А — Threading: очередь запросов
# ─────────────────────────────────────────────────────────────

def task_a_threading(n_requests: int = 10):
    """
    Имитация сервера, принимающего TCP-запросы через очередь.
    Несколько потоков обрабатывают запросы параллельно.
    """
    results = []
    request_queue = queue.Queue()
    lock = threading.Lock()
    processed = []

    def worker(worker_id: int):
        while True:
            try:
                req = request_queue.get(timeout=0.5)
                if req is None:
                    break
                # Имитация обработки запроса
                time.sleep(0.05)
                result = f'W-{worker_id}: обработан запрос #{req} → результат={req ** 2}'
                with lock:
                    processed.append(result)
                request_queue.task_done()
            except queue.Empty:
                break

    # Наполняем очередь
    for i in range(1, n_requests + 1):
        request_queue.put(i)

    t_start = time.perf_counter()
    n_workers = 5
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(n_workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = round(time.perf_counter() - t_start, 4)

    logger.debug(f'Task A (Threading): {n_requests} requests in {elapsed}s')
    return {
        'task': 'А — Threading (очередь запросов)',
        'description': f'{n_requests} запросов обработаны {n_workers} потоками',
        'elapsed_sec': elapsed,
        'processed': sorted(processed),
        'note': 'Lock предотвращает гонку при записи результатов',
    }


# ─────────────────────────────────────────────────────────────
# Задача Б — Multiprocessing: простые числа до N
# ─────────────────────────────────────────────────────────────

def _sieve_segment(args):
    """Решето Эратосфена для сегмента."""
    start, end, small_primes = args
    sieve = bytearray(b'\x01') * (end - start + 1)
    for p in small_primes:
        first = max(p * p, ((start + p - 1) // p) * p)
        for j in range(first, end + 1, p):
            sieve[j - start] = 0
    return [start + i for i, v in enumerate(sieve) if v and start + i >= 2]


def task_b_multiprocessing(limit: int = 100_000):
    """
    Параллельный поиск простых чисел до limit с помощью multiprocessing.
    Сравниваем с однопроцессным вариантом.
    """
    # --- Однопроцессный (для сравнения) ---
    t1 = time.perf_counter()
    sieve = bytearray(b'\x01') * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            for j in range(i * i, limit + 1, i):
                sieve[j] = 0
    single_primes = [i for i, v in enumerate(sieve) if v]
    single_time = round(time.perf_counter() - t1, 4)

    # --- Многопроцессный ---
    t2 = time.perf_counter()
    sqrt_limit = int(limit ** 0.5) + 1
    small_primes = [i for i in range(2, sqrt_limit) if sieve[i]]

    n_procs = min(4, multiprocessing.cpu_count())
    segment_size = limit // n_procs
    segments = [
        (i * segment_size + 1, min((i + 1) * segment_size, limit), small_primes)
        for i in range(n_procs)
    ]

    with multiprocessing.Pool(processes=n_procs) as pool:
        results = pool.map(_sieve_segment, segments)

    multi_primes = sorted(p for seg in results for p in seg)
    multi_time = round(time.perf_counter() - t2, 4)

    logger.debug(
        f'Task B (Multiprocessing): {len(multi_primes)} primes up to {limit}. '
        f'Single={single_time}s, Multi={multi_time}s'
    )
    return {
        'task': 'Б — Multiprocessing (простые числа)',
        'description': f'Поиск простых чисел до {limit:,}',
        'limit': limit,
        'count': len(multi_primes),
        'first_10': multi_primes[:10],
        'last_10': multi_primes[-10:],
        'single_process_sec': single_time,
        'multi_process_sec': multi_time,
        'speedup': round(single_time / multi_time, 2) if multi_time > 0 else '∞',
        'note': f'Использовано {n_procs} процессов',
    }


# ─────────────────────────────────────────────────────────────
# Задача В — Asyncio: числа Фибоначчи
# ─────────────────────────────────────────────────────────────

async def _async_fibonacci(n: int) -> dict:
    """Асинхронное вычисление n-го числа Фибоначчи с имитацией I/O."""
    await asyncio.sleep(0.01)  # Имитация сетевого запроса
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return {'n': n, 'fib': a}


async def _run_async_fibonacci(count: int = 15):
    """Запускает вычисление count чисел Фибоначчи конкурентно."""
    tasks = [_async_fibonacci(i) for i in range(count)]
    results = await asyncio.gather(*tasks)
    return results


def task_c_asyncio(count: int = 15):
    """
    Асинхронное вычисление первых N чисел Фибоначчи.
    Сравниваем с последовательным вариантом.
    """
    # Последовательный
    t1 = time.perf_counter()
    seq_results = []
    for i in range(count):
        time.sleep(0.01)
        a, b = 0, 1
        for _ in range(i):
            a, b = b, a + b
        seq_results.append({'n': i, 'fib': a})
    seq_time = round(time.perf_counter() - t1, 4)

    # Асинхронный
    t2 = time.perf_counter()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        async_results = loop.run_until_complete(_run_async_fibonacci(count))
    finally:
        loop.close()
    async_time = round(time.perf_counter() - t2, 4)

    logger.debug(
        f'Task C (Asyncio): {count} Fibonacci. '
        f'Sequential={seq_time}s, Async={async_time}s'
    )
    return {
        'task': 'В — Asyncio (числа Фибоначчи)',
        'description': f'Первые {count} чисел ряда Фибоначчи (с имитацией I/O asyncio.sleep)',
        'count': count,
        'results': [r for r in async_results],
        'sequential_sec': seq_time,
        'async_sec': async_time,
        'speedup': round(seq_time / async_time, 2) if async_time > 0 else '∞',
        'note': 'Asyncio работает в одном потоке, но конкурентно обрабатывает все задачи',
    }


# ─────────────────────────────────────────────────────────────
# Views
# ─────────────────────────────────────────────────────────────

def parallel_demo(request):
    """Страница демонстрации многозадачности."""
    return render(request, 'parallel/demo.html')


def run_task_a(request):
    """Запустить задачу А (Threading)."""
    result = task_a_threading(n_requests=10)
    return JsonResponse(result)


def run_task_b(request):
    """Запустить задачу Б (Multiprocessing)."""
    result = task_b_multiprocessing(limit=100_000)
    return JsonResponse(result)


def run_task_c(request):
    """Запустить задачу В (Asyncio)."""
    result = task_c_asyncio(count=15)
    return JsonResponse(result)
