import json
import os
import subprocess
import sys
import tempfile
import time

import psutil

from .builders import build
from .thints import App


def _get_webkit_pids() -> set[int]:
    pids: set[int] = set()
    for p in psutil.process_iter(["pid", "name"]):
        try:
            name = p.info["name"] or ""
            if "WebKit" in name:
                pids.add(p.info["pid"])
        except (psutil.Error, OSError):
            pass
    return pids


def _get_rss_str(pids: list[int], app_dir: str) -> str:
    try:
        rss_bytes = 0
        for pid in pids:
            rss_bytes += psutil.Process(pid).memory_info().rss
        return f"{rss_bytes / (1024 * 1024):.2f} MB"
    except (psutil.Error, OSError) as e:
        print(f"psutil error for {app_dir}: {e}", file=sys.stderr)
        return "N/A"


def _sample_footprint(pids: list[int], app_dir: str) -> tuple[str, str, float]:
    footprint_str = "N/A"
    peak_str = "N/A"
    footprint_val = float("inf")
    try:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            json_path = tf.name

        cmd = ["footprint"]
        for pid in pids:
            cmd.extend(["-p", str(pid)])
        cmd.extend(["-j", json_path])

        subprocess.run(
            cmd,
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
                    foot_vals = [
                        p.get("auxiliary", {}).get("phys_footprint")
                        for p in processes
                    ]
                    peak_vals = [
                        p.get("auxiliary", {}).get("phys_footprint_peak")
                        for p in processes
                    ]
                    if any(v is not None for v in foot_vals):
                        bytes_val = sum(v for v in foot_vals if v is not None)
                    if any(v is not None for v in peak_vals):
                        peak_bytes_val = sum(v for v in peak_vals if v is not None)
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

    include_webkit = "tauri" in app_dir
    webkit_before = _get_webkit_pids() if include_webkit else set()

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

    pids = [proc.pid]
    if include_webkit:
        new_webkit = sorted(_get_webkit_pids() - webkit_before)
        if new_webkit:
            print(
                f"Including WebKit helper PIDs for {app_dir}: {new_webkit}",
                file=sys.stderr,
            )
            pids.extend(new_webkit)

    rss_str = _get_rss_str(pids, app_dir)
    footprint_str, peak_str, _ = _sample_footprint(pids, app_dir)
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
