import json
import os
import subprocess
import sys
import tempfile
import time

import psutil

from .builders import build
from .thints import App


def _get_rss_str(pid: int, app_dir: str) -> str:
    try:
        process = psutil.Process(pid)
        rss_bytes = process.memory_info().rss
        return f"{rss_bytes / (1024 * 1024):.2f} MB"
    except (psutil.Error, OSError) as e:
        print(f"psutil error for {app_dir}: {e}", file=sys.stderr)
        return "N/A"


def _sample_footprint(pid: int, app_dir: str) -> tuple[str, str, float]:
    footprint_str = "N/A"
    peak_str = "N/A"
    footprint_val = float("inf")
    try:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            json_path = tf.name

        subprocess.run(
            ["footprint", "-p", str(pid), "-j", json_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                data = json.load(f)

            bytes_val = None
            peak_bytes_val = None
            if isinstance(data, dict):
                processes = data.get("processes")
                if processes:
                    aux = processes[0].get("auxiliary", {})
                    bytes_val = aux.get("phys_footprint")
                    peak_bytes_val = aux.get("phys_footprint_peak")
                if bytes_val is None:
                    bytes_val = data.get("total footprint")

            if bytes_val is not None:
                footprint_val = bytes_val / (1024 * 1024)
                footprint_str = f"{footprint_val:.1f} MB"

            if peak_bytes_val is not None:
                peak_val = peak_bytes_val / (1024 * 1024)
                peak_str = f"{peak_val:.1f} MB"

            os.unlink(json_path)
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError) as e:
        print(f"Footprint error for {app_dir}: {e}", file=sys.stderr)

    return footprint_str, peak_str, footprint_val


def _terminate_proc(proc: subprocess.Popen) -> None:
    try:
        proc.terminate()
        proc.wait(timeout=2)
    except (subprocess.SubprocessError, OSError):
        proc.kill()


def measure(app_info: App) -> App:
    app_dir = app_info["framework"]
    abs_app_dir = os.path.abspath(app_dir)
    built = build(app_info)
    if not built:
        return {
            "framework": app_dir,
            "version": app_info.get("version", "N/A"),
            "released": app_info.get("released", "N/A"),
            "binary_size": "Build Failed",
            "rss": "Build Failed",
            "uss": "Build Failed",
            "peak": "Build Failed",
            "notes": app_info.get("notes", ""),
        }

    print(f"Running {app_dir} and sustaining for 10s...", file=sys.stderr)
    proc = subprocess.Popen(
        built["run_cmd"],
        cwd=abs_app_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(15.0)

    if proc.poll() is not None:
        return {
            "framework": app_dir,
            "version": app_info.get("version", "N/A"),
            "released": app_info.get("released", "N/A"),
            "binary_size": built["size"],
            "rss": "N/A",
            "uss": "Exited Early",
            "peak": "Exited Early",
            "notes": app_info.get("notes", ""),
        }

    pid = proc.pid
    rss_str = _get_rss_str(pid, app_dir)
    footprint_str, peak_str, _ = _sample_footprint(pid, app_dir)
    _terminate_proc(proc)

    return {
        "framework": app_dir,
        "version": app_info.get("version", "N/A"),
        "released": app_info.get("released", "N/A"),
        "binary_size": built["size"],
        "rss": rss_str,
        "uss": footprint_str,
        "peak": peak_str,
        "notes": app_info.get("notes", ""),
    }
