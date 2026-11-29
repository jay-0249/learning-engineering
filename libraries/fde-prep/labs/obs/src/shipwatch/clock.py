"""Clocks. Real code uses WallClock; the load generator uses SimClock so a simulated
day of traffic runs in seconds while spans still carry realistic start/end times."""
import time


class WallClock:
    def now_ns(self) -> int:
        return time.time_ns()

    def advance(self, seconds: float) -> None:
        """Real work takes real time, so there is nothing to add."""


class SimClock:
    def __init__(self, start_ns: int):
        self.t = start_ns

    def now_ns(self) -> int:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += int(seconds * 1e9)

    def set(self, t_ns: int) -> None:
        self.t = t_ns
