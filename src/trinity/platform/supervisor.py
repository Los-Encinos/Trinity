"""Isolated process-tree measurements with cleanup on timeout and interruption."""

import os
import subprocess
import time
from pathlib import Path

import psutil

from trinity.qcd.audit import write_json


def supervised(command, output, *, timeout_s, memory_bytes, cwd):
    output, cwd = Path(output), Path(cwd)
    environment = dict(os.environ)
    environment.update(
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        NUMEXPR_NUM_THREADS="1",
        PYTHONHASHSEED="0",
        PYTHONUTF8="1",
    )
    environment["PYTHONPATH"] = str(cwd / "src") + os.pathsep + environment.get("PYTHONPATH", "")
    started = time.perf_counter()
    peak = samples = unavailable = 0
    reason = None
    child = process = None
    cpu_observations = {}
    sample_times = []

    def terminate():
        if process is None:
            return
        try:
            descendants = process.children(recursive=True)
        except psutil.NoSuchProcess:
            descendants = []
        for item in reversed([process, *descendants]):
            try:
                item.kill()
            except psutil.NoSuchProcess:
                pass

    try:
        with (
            (output / "stdout.log").open("x", encoding="utf-8") as stdout,
            (output / "stderr.log").open("x", encoding="utf-8") as stderr,
        ):
            child = subprocess.Popen(
                command,
                cwd=cwd,
                env=environment,
                stdout=stdout,
                stderr=stderr,
                stdin=subprocess.DEVNULL,
            )
            process = psutil.Process(child.pid)
            while child.poll() is None:
                try:
                    family = [process, *process.children(recursive=True)]
                    rss = sum(p.memory_info().rss for p in family if p.is_running())
                    peak = max(peak, rss)
                    for member in family:
                        try:
                            cpu = member.cpu_times()
                            identity = (member.pid, member.create_time())
                            cpu_observations[identity] = max(
                                cpu_observations.get(identity, 0.0), cpu.user + cpu.system
                            )
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            unavailable += 1
                    sample_times.append(time.perf_counter() - started)
                    samples += 1
                    if rss > memory_bytes:
                        reason = "memory_limit"
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    unavailable += 1
                if time.perf_counter() - started >= timeout_s:
                    reason = "timeout"
                if reason:
                    terminate()
                    break
                time.sleep(0.025)
            child.wait()
    except BaseException:
        reason = "supervisor_interrupted"
        terminate()
        if child:
            child.wait()
        raise
    finally:
        observation = {
            "wall_time_s": time.perf_counter() - started,
            "peak_rss_bytes": peak,
            "rss_sampling_period_s": 0.025,
            "rss_samples": samples,
            "unavailable_samples": unavailable,
            "exit_code": child.returncode if child else None,
            "termination_reason": reason,
            "command": command,
            "measurement_scope": "fresh_process_and_descendants_including_startup",
            "observed_cpu_s": sum(cpu_observations.values()),
            "cpu_method": (
                "sum of last observed cumulative user+system CPU per PID/create_time; "
                "lower bound for exited unsampled intervals"
            ),
            "cpu_processes_observed": len(cpu_observations),
            "first_sample_s": sample_times[0] if sample_times else None,
            "last_sample_s": sample_times[-1] if sample_times else None,
            "max_sampling_gap_s": max(
                (b - a for a, b in zip(sample_times, sample_times[1:], strict=False)), default=None
            ),
            "effective_limits": {
                "timeout_s": timeout_s,
                "memory_bytes": memory_bytes,
                "numerical_threads": 1,
            },
        }
        write_json(output / "supervisor.json", observation, exclusive=True)
    return observation
