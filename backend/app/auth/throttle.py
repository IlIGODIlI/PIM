import time
from collections import defaultdict, deque
from threading import Lock


class LoginThrottle:
    """Blocks a username and address pair after too many wrong passwords.

    Counts live in memory: each server process has its own, and a restart clears them.
    """

    def __init__(self, limit: int = 10, window: float = 300):
        self.limit, self.window = limit, window
        self._failures: dict[tuple[str, str], deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def blocked(self, username: str, address: str) -> bool:
        with self._lock:
            self._forget_old()
            return len(self._failures.get((username.lower(), address), ())) >= self.limit

    def failed(self, username: str, address: str) -> None:
        with self._lock:
            self._failures[username.lower(), address].append(time.monotonic())

    def clear(self, username: str, address: str) -> None:
        with self._lock:
            self._failures.pop((username.lower(), address), None)

    def _forget_old(self) -> None:
        oldest = time.monotonic() - self.window
        for key, times in list(self._failures.items()):
            while times and times[0] < oldest:
                times.popleft()
            if not times:
                del self._failures[key]


login_throttle = LoginThrottle()
