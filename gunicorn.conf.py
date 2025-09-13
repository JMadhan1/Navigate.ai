import multiprocessing
import os

bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"
workers = multiprocessing.cpu_count() * 2 + 1
timeout = int(os.getenv('GUNICORN_TIMEOUT', '120'))
worker_class = 'gthread'
threads = int(os.getenv('GUNICORN_THREADS', '4'))
