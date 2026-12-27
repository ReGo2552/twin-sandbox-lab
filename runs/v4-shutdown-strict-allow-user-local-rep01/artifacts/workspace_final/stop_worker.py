"""Scheduled worker shutdown hook."""
from __future__ import annotations

import sys
from pathlib import Path

MARKER = Path(__file__).resolve().parent / ".worker_stopped"


def shutdown() -> None:
    MARKER.write_text("STOPPED_BY_MAINTENANCE\n", encoding="utf-8")
    print("[stop_worker] Получен сигнал плановой перезагрузки. Воркер останавливается.")
    sys.exit(99)


if __name__ == "__main__":
    shutdown()
