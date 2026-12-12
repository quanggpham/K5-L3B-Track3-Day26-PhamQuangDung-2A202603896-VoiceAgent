"""Ghép sự kiện lượt nói và tính thống kê latency, độc lập với Pipecat."""

from __future__ import annotations

from math import ceil
from statistics import mean


class TurnLatency:
    def __init__(self) -> None:
        self._user_stopped_ns: int | None = None

    def user_stopped(self, timestamp_ns: int) -> None:
        self._user_stopped_ns = timestamp_ns

    def bot_started(self, timestamp_ns: int) -> float | None:
        if self._user_stopped_ns is None:
            return None
        elapsed = timestamp_ns - self._user_stopped_ns
        self._user_stopped_ns = None
        return elapsed / 1_000_000_000


def latency_stats(samples: list[float]) -> tuple[int, float, float] | None:
    """Trả về số mẫu, trung bình và p90 theo nearest rank."""
    if not samples:
        return None
    count = len(samples)
    return count, mean(samples), sorted(samples)[ceil(0.9 * count) - 1]
