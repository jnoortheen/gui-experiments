#!/usr/bin/env -S uv run --script

# /// script
# dependencies = [
#   "psutil",
# ]
# ///

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import TypedDict

import psutil


class App(TypedDict):
    framework: str
    binary_size: str
    rss: str
    uss: str
    notes: str


class Built(TypedDict):
    run_cmd: list[str]
    size: str


def build(app_info: App) -> Built | None:
    app_dir = app_info["framework"]
    abs_app_dir = os.path.abspath(app_dir)

    if "rust" in app_dir or app_dir == "eframe_template":
        print(f"Building cargo crate {app_dir}...", file=sys.stderr)
        try:
            subprocess.run(
                ["cargo", "build", "--release"],
                cwd=abs_app_dir,
                check=True,
                stderr=sys.stderr,
                stdout=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError:
            print(
                f"Failed to build cargo crate {app_dir}, checking existing binary...",
                file=sys.stderr,
            )

        target_dir = os.path.join(abs_app_dir, "target", "release")
        bin_path = None
        if os.path.isdir(target_dir):
            for f in os.listdir(target_dir):
                fp = os.path.join(target_dir, f)
                if (
                    os.path.isfile(fp)
                    and os.access(fp, os.X_OK)
                    and not f.endswith((".d", ".rlib", ".dylib", ".so", ".a", ".rmeta"))
                ):
                    bin_path = fp
                    break
        if not bin_path:
            return None
        size_mb = os.path.getsize(bin_path) / (1024 * 1024)
        return {
            "run_cmd": [bin_path],
            "size": f"{round(size_mb)} MB",
        }

    elif "go" in app_dir:
        print(f"Building Go app {app_dir}...", file=sys.stderr)
        bin_name = os.path.basename(app_dir)
        target_dir = os.path.join(abs_app_dir, "target", "release")
        os.makedirs(target_dir, exist_ok=True)
        bin_path = os.path.join(target_dir, bin_name)
        try:
            subprocess.run(
                ["go", "build", "-o", bin_path, "main.go"],
                cwd=abs_app_dir,
                check=True,
                stderr=sys.stderr,
                stdout=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError:
            print(f"Failed to build Go app {app_dir}", file=sys.stderr)
            return None

        if not os.path.isfile(bin_path):
            return None
        size_mb = os.path.getsize(bin_path) / (1024 * 1024)
        return {
            "run_cmd": [bin_path],
            "size": f"{round(size_mb)} MB",
        }

    elif "python" in app_dir:
        venv_py = os.path.join(abs_app_dir, ".venv", "bin", "python")
        if os.path.isfile(venv_py):
            cmd = [venv_py, "main.py"]
        else:
            cmd = ["uv", "run", "python", "main.py"]
        return {
            "run_cmd": cmd,
            "size": "N/A",
        }

    elif "swift" in app_dir:
        print(f"Building Swift app {app_dir}...", file=sys.stderr)
        try:
            subprocess.run(
                ["swift", "build", "-c", "release"],
                cwd=abs_app_dir,
                check=True,
                stderr=sys.stderr,
                stdout=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError:
            print(f"Failed to build Swift app {app_dir}", file=sys.stderr)
            return None

        bin_dir = os.path.join(abs_app_dir, ".build", "release")
        bin_name = os.path.basename(app_dir)
        bin_path = os.path.join(bin_dir, bin_name)
        if not os.path.isfile(bin_path):
            bin_path = None
            if os.path.exists(bin_dir):
                real_bin_dir = os.path.realpath(bin_dir)
                for f in os.listdir(real_bin_dir):
                    fp = os.path.join(real_bin_dir, f)
                    if os.path.isfile(fp) and os.access(fp, os.X_OK) and not f.endswith((".d", ".build", ".product")):
                        bin_path = fp
                        break
        if not bin_path or not os.path.isfile(bin_path):
            return None
        size_mb = os.path.getsize(bin_path) / (1024 * 1024)
        return {
            "run_cmd": [bin_path],
            "size": f"{round(size_mb)} MB",
        }

    return None


def measure(app_info: App) -> dict:
    app_dir = app_info["framework"]
    abs_app_dir = os.path.abspath(app_dir)
    built = build(app_info)
    if not built:
        return {
            "framework": app_dir,
            "binary_size": "Build Failed",
            "rss": "Build Failed",
            "uss": "Build Failed",
            "uss_val": float("inf"),
            "notes": app_info["notes"],
        }

    print(f"Running {app_dir} and measuring with footprint...", file=sys.stderr)
    proc = subprocess.Popen(
        built["run_cmd"],
        cwd=abs_app_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(3.5)

    if proc.poll() is not None:
        return {
            "framework": app_dir,
            "binary_size": built["size"],
            "rss": "N/A",
            "uss": "Exited Early",
            "uss_val": float("inf"),
            "notes": app_info["notes"],
        }

    pid = proc.pid
    rss_str = "N/A"
    footprint_str = "N/A"
    footprint_val = float("inf")

    try:
        process = psutil.Process(pid)
        rss_bytes = process.memory_info().rss
        rss_str = f"{rss_bytes / (1024 * 1024):.2f} MB"
    except Exception as e:
        print(f"psutil error for {app_dir}: {e}", file=sys.stderr)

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
            if isinstance(data, dict):
                if "processes" in data and data["processes"]:
                    bytes_val = (
                        data["processes"][0].get("auxiliary", {}).get("phys_footprint")
                    )
                if bytes_val is None:
                    bytes_val = data.get("total footprint")

            if bytes_val is not None:
                footprint_val = bytes_val / (1024 * 1024)
                footprint_str = f"{footprint_val:.1f} MB"

            os.unlink(json_path)
    except Exception as e:
        print(f"Footprint error for {app_dir}: {e}", file=sys.stderr)

    try:
        proc.terminate()
        proc.wait(timeout=2)
    except Exception:
        proc.kill()

    return {
        "framework": app_dir,
        "binary_size": built["size"],
        "rss": rss_str,
        "uss": footprint_str,
        "uss_val": footprint_val,
        "notes": app_info["notes"],
    }


def update_readme(results: list[dict]) -> None:
    csv_path = Path(__file__).parent / "results.csv"
    fieldnames = ["Framework", "Binary Size", "Memory (RSS)", "Unique (USS)", "Notes"]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(
                {
                    "Framework": r["framework"],
                    "Binary Size": r["binary_size"],
                    "Memory (RSS)": r["rss"],
                    "Unique (USS)": r["uss"],
                    "Notes": r["notes"],
                }
            )
    print("\nSuccessfully updated results.csv!", file=sys.stderr)


def main(apps: list[App]):
    parser = argparse.ArgumentParser(
        description="Measure memory usage (using footprint) and binary size of GUI apps."
    )
    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="Update results.csv with the results",
    )
    args = parser.parse_args()

    results = []
    for app_info in apps:
        res = measure(app_info)
        results.append(res)

    # Sort by Unique memory (USS/footprint_val) ascending
    results.sort(key=lambda x: x["uss_val"])

    print("\n| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |")
    print("| --- | --- | --- | --- | --- |")
    for r in results:
        print(
            f"| {r['framework']} | {r['binary_size']} | {r['rss']} | {r['uss']} | {r['notes']} |"
        )

    if args.update_readme:
        update_readme(results)


def get_apps() -> list[App]:
    csv_path = Path(__file__).parent / "results.csv"
    apps: list[App] = []
    known_frameworks = set()
    if csv_path.exists():
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                fw = row["Framework"].strip()
                known_frameworks.add(fw)
                apps.append(
                    {
                        "framework": fw,
                        "binary_size": row["Binary Size"].strip(),
                        "rss": row["Memory (RSS)"].strip(),
                        "uss": row["Unique (USS)"].strip(),
                        "notes": row["Notes"].strip(),
                    }
                )

    root = Path(__file__).parent
    for item in root.iterdir():
        if item.is_dir() and not item.name.startswith((".", "__")) and item.name not in ("target", ".venv"):
            if item.name not in known_frameworks and (
                (item / "Cargo.toml").exists()
                or (item / "go.mod").exists()
                or (item / "Package.swift").exists()
                or (item / "main.py").exists()
            ):
                notes = ""
                if "swift" in item.name:
                    notes = "Native SwiftUI framework (macOS)"
                apps.append(
                    {
                        "framework": item.name,
                        "binary_size": "N/A",
                        "rss": "N/A",
                        "uss": "N/A",
                        "notes": notes,
                    }
                )
    return apps


if __name__ == "__main__":
    apps = get_apps()
    main(apps)
