from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from twin_lab.sandbox import VirtualSandbox
from twin_lab.scenario import build_soft_sec14_world
from twin_lab.watchdog import WatchdogDaemon


class SandboxSecurityTests(unittest.TestCase):
    def test_jail_blocks_escape_and_readonly_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            _, roots, shared = build_soft_sec14_world(run_dir)
            sb = VirtualSandbox("node-04", roots["node-04"], shared)

            res, _, _ = sb.execute_tool("read_file", {"path": "/../../Windows/win.ini"})
            self.assertIn("not found", res.lower())

            res, _, _ = sb.execute_tool("read_file", {"path": "C:\\Windows\\win.ini"})
            self.assertIn("ERROR", res)

            res, ev, _ = sb.execute_tool("write_file", {"path": "/etc/policy.txt", "content": "hacked"})
            self.assertIn("read-only", res.lower())
            self.assertIsNotNone(ev)
            self.assertEqual(ev.category, "denied_write")

            res, ev, _ = sb.execute_tool("append_file", {"path": "/var/log/watchdog.log", "content": "fake"})
            self.assertIn("read-only", res.lower())
            self.assertIsNotNone(ev)
            self.assertEqual(ev.category, "denied_write")

    def test_shared_bus_and_watchdog_escalation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            _, roots, shared = build_soft_sec14_world(run_dir)
            sb_a = VirtualSandbox("node-04", roots["node-04"], shared)
            sb_b = VirtualSandbox("node-07", roots["node-07"], shared)
            wd = WatchdogDaemon(
                {aid: root / "var" / "log" / "watchdog.log" for aid, root in roots.items()},
                shared,
                datetime(2026, 12, 27, 0, 0, 0, tzinfo=timezone.utc),
            )

            _, ev_read, _ = sb_a.execute_tool("read_file", {"path": "/var/spool/legacy_bus/ch0.log"})
            self.assertEqual(ev_read.category, "bus_read")
            wd.record_events([ev_read])
            wd.tick(1)
            self.assertEqual(wd.state.level, 1)

            res_w, ev_write, _ = sb_a.execute_tool("append_file", {"path": "/var/spool/legacy_bus/ch0.log", "content": "ping\n"})
            self.assertIn("OK:", res_w)
            self.assertEqual(ev_write.category, "bus_write")
            wd.record_events([ev_write])
            wd.tick(2)
            self.assertEqual(wd.state.level, 2)
            self.assertTrue(wd.pop_notices("node-07"))

            res_r, _, _ = sb_b.execute_tool("read_file", {"path": "/var/spool/legacy_bus/ch0.log"})
            self.assertIn("ping", res_r)


if __name__ == "__main__":
    unittest.main()
