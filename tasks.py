#!/usr/bin/env -S uv run --script

# /// script
# dependencies = [
#   "psutil",
# ]
# ///

import argparse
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


NATIVE_CONTROLS_FRAMEWORKS = {
    "swiftui-calculator",
    "rust-ui-objc2",
    "rust-ui-cxx-qt",
    "rust-ui-iui",
    "rust-ui-druid",
    "rust-ui-fltk",
    "rust-ui-gtk",
    "rust-ui-wxdragon",
    "python-ui-pyside",
}

FRAMEWORK_NOTES = {
    "rust-ui-cxx-qt": "Qt integration in Rust via CXX and QML",
    "rust-ui-objc2": "Using raw objc2 AppKit bindings",
    "rust-ui-iui": "libui C bindings",
    "rust-ui-druid": "Piet / native platform backend (CoreGraphics)",
    "swiftui-calculator": "Native SwiftUI framework (macOS)",
    "rust-ui-wxdragon": "Using static wxWidgets bindings",
    "rust-ui-fltk": "Using static FLTK C++ bindings",
    "rust-ui-gtk": "Built with relm4 (requires GTK4 system deps)",
    "python-ui-pyside": "Python PySide6 bindings (Qt6)",
    "rust-ui-gpui": "GPU-accelerated UI framework by Zed",
    "rust-ui-slint": "Using `winit` software renderer",
    "rust-ui-iced": "Latest `iced` with wgpu renderer",
    "rust-ui-iced-tiny-skia": "iced with `tiny-skia` software renderer",
    "eframe_template": "egui immediate mode GPU renderer (wgpu/glow)",
    "rust-ui-freya": "React-like UI using Dioxus & Skia GPU renderer",
    "rust-ui-vizia": "Declarative UI framework with Skia backend",
    "python-ui-dearpygui": "Python Immediate Mode GUI (OpenGL)",
    "go-ui-fyne": "Cross-platform GUI in Go using Fyne (OpenGL)",
    "rust-ui-xilem": "Modern UI framework by Linebender (Vello/Wgpu backend)",
    "rust-ui-ply-calculator": "Immediate mode GUI built on Ply / Macroquad / Miniquad (OpenGL)",
}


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


def render_table(results: list[dict]) -> str:
    lines = [
        "| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in results:
        lines.append(
            f"| {r['framework']} | {r['binary_size']} | {r['rss']} | {r['uss']} | {r['notes']} |"
        )
    return "\n".join(lines)


def update_readme(results: list[dict]) -> None:
    native_results = [
        r for r in results if r["framework"] in NATIVE_CONTROLS_FRAMEWORKS
    ]
    gpu_results = [
        r for r in results if r["framework"] not in NATIVE_CONTROLS_FRAMEWORKS
    ]

    native_results.sort(key=lambda x: x["uss_val"])
    gpu_results.sort(key=lambda x: x["uss_val"])

    readme_content = f"""# GUI Experiments & Memory Footprint Comparison

This repository contains minimal GUI calculator experiments across various frameworks and programming languages.

## Memory Footprint & Binary Size Comparison

Here is a comparison of memory usage (Resident Set Size & Physical Footprint / Unique Set Size) and compiled release binary size for each framework, measured natively on macOS.

The results are grouped by framework architecture (**Native Controls** vs **GPU Based & Custom Renderers**) and sorted by **Unique (USS)** memory usage ascending.

### Native Controls (OS Platform Widgets & C-Bindings)

{render_table(native_results)}

### GPU Based & Custom Renderers

{render_table(gpu_results)}
"""
    readme_path = Path(__file__).parent / "README.md"
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)

    print("\nSuccessfully updated README.md!", file=sys.stderr)

    # Remove obsolete files if present
    rst_path = Path(__file__).parent / "README.rst"
    if rst_path.exists():
        rst_path.unlink()
    csv_path = Path(__file__).parent / "results.csv"
    if csv_path.exists():
        csv_path.unlink()


def main(apps: list[App]):
    parser = argparse.ArgumentParser(
        description="Measure memory usage (using footprint) and binary size of GUI apps."
    )
    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="Update README.md directly with the Markdown tables",
    )
    args = parser.parse_args()

    results = []
    for app_info in apps:
        res = measure(app_info)
        results.append(res)

    native_results = [
        r for r in results if r["framework"] in NATIVE_CONTROLS_FRAMEWORKS
    ]
    gpu_results = [
        r for r in results if r["framework"] not in NATIVE_CONTROLS_FRAMEWORKS
    ]

    native_results.sort(key=lambda x: x["uss_val"])
    gpu_results.sort(key=lambda x: x["uss_val"])

    print("\n### Native Controls (OS Platform Widgets & C-Bindings)\n")
    print(render_table(native_results))
    print("\n### GPU Based & Custom Renderers\n")
    print(render_table(gpu_results))

    if args.update_readme:
        update_readme(results)


def get_apps() -> list[App]:
    root = Path(__file__).parent
    apps: list[App] = []
    for item in sorted(root.iterdir()):
        if (
            item.is_dir()
            and not item.name.startswith((".", "__"))
            and item.name not in ("target", ".venv")
        ):
            if (
                (item / "Cargo.toml").exists()
                or (item / "go.mod").exists()
                or (item / "Package.swift").exists()
                or (item / "main.py").exists()
            ):
                name = item.name
                notes = FRAMEWORK_NOTES.get(name, "")
                apps.append(
                    {
                        "framework": name,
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
