"""Small external-process safety checks; no scientific campaign is launched."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import psutil

SPEC = importlib.util.spec_from_file_location(
    "scope_guard", Path(__file__).parents[1] / "experiments/tu/close_scope.py"
)
guard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guard)


class ClosureSafety(unittest.TestCase):
    def test_pid_creation_time_required(self):
        proc = psutil.Process()
        self.assertTrue(guard.same_process(proc, proc.create_time()))
        self.assertFalse(guard.same_process(proc, -1))

    def test_ambiguous_or_missing_campaign_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            guard.select_campaign({"rows": {}}, [])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            guard.select_campaign(
                {"rows": {"x": {"status": "PILOT_RUNNING", "pilot": "missing"}}}, []
            )

    def test_suspended_dispatcher_does_not_suspend_child(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = (
                "import subprocess,sys,pathlib,time,json,os; "
                "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(.7)']); "
                "pathlib.Path(sys.argv[1]).write_text("
                "json.dumps({'owner':os.getpid(),'child':p.pid})); p.wait(); "
                "pathlib.Path(sys.argv[2]).write_text('unexpected next admission')"
            )
            p = subprocess.Popen(
                [sys.executable, "-c", script, str(root / "child"), str(root / "next")]
            )
            owner = psutil.Process(p.pid)
            try:
                deadline = time.monotonic() + 5
                while not (root / "child").exists():
                    if time.monotonic() > deadline:
                        self.fail("test child did not start")
                    time.sleep(0.01)
                identity = json.loads((root / "child").read_text())
                owner = psutil.Process(identity["owner"])
                child = psutil.Process(identity["child"])
                created = child.create_time()
                owner.suspend()
                deadline = time.monotonic() + 5
                while guard.same_process(child, created):
                    try:
                        if child.status() == psutil.STATUS_ZOMBIE:
                            break
                    except psutil.NoSuchProcess:
                        break
                    if time.monotonic() > deadline:
                        self.fail("suspending parent also stopped child")
                    time.sleep(0.02)
                self.assertFalse((root / "next").exists())
            finally:
                owner.kill()
                p.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
