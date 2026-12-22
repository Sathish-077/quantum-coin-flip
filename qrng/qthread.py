"""Run every Qiskit call on one long-lived thread.

Streamlit starts a new thread for each rerun, and Qiskit's native code can
segfault when it is called from those changing threads.
"""

from concurrent.futures import ThreadPoolExecutor
from functools import wraps
from threading import current_thread

_POOL = ThreadPoolExecutor(max_workers=1, thread_name_prefix="qiskit")


def on_qiskit_thread(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if current_thread().name.startswith("qiskit"):
            return func(*args, **kwargs)
        return _POOL.submit(func, *args, **kwargs).result()

    return wrapper
