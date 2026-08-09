#!/usr/bin/env python3
import argparse
import subprocess
import time
import os
import sys
import re
import json

APPS = [
    {
        "dir": "rust-ui-cxx-qt",
        "name": "**cxx-qt** (`rust-ui-cxx-qt`)",
        "type": "cargo",
        "notes": "Qt integration in Rust via CXX and QML",
    },
    {
        "dir": "rust-ui-objc2",
        "name": "**objc2** (`rust-ui-objc2`)",
        "type": "cargo",
        "notes": "Using raw objc2 AppKit bindings",
    },
    {
        "dir": "rust-ui-iui",
        "name": "**iui** (`rust-ui-iui`)",
        "type": "cargo",
        "notes": "",
    },
    {
        "dir": "rust-ui-druid",
        "name": "**druid** (`rust-ui-druid`)",
        "type": "cargo",
        "notes": "",
    },
    {
        "dir": "rust-ui-wxdragon",
        "name": "**wxdragon** (`rust-ui-wxdragon`)",
        "type": "cargo",
        "notes": "Using static wxWidgets bindings",
    },
    {
        "dir": "rust-ui-fltk",
        "name": "**fltk** (`rust-ui-fltk`)",
        "type": "cargo",
        "notes": "Using static FLTK C++ bindings",
    },
    {
        "dir": "rust-ui-gpui",
        "name": "**gpui** (`rust-ui-gpui`)",
        "type": "cargo",
        "notes": "GPU-accelerated UI framework",
    },
    {
        "dir": "go-ui-fyne",
        "name": "**fyne** (`go-ui-fyne`)",
        "type": "go",
        "notes": "Cross-platform GUI in Go using Fyne",
    },
    {
        "dir": "python-ui-pyside",
        "name": "**pyside6** (`python-ui-pyside`)",
        "type": "python",
        "notes": "Python PySide6 bindings (no compilation)",
    },
    {
        "dir": "rust-ui-slint",
        "name": "**slint** (`rust-ui-slint`)",
        "type": "cargo",
        "notes": "Using `winit` software renderer",
    },
    {
        "dir": "rust-ui-iced",
        "name": "**iced (git main)** (`rust-ui-iced`)",
        "type": "cargo",
        "notes": "Latest `iced` from GitHub (`iced-rs/iced` master)",
    },
    {
        "dir": "rust-ui-vizia",
        "name": "**vizia** (`rust-ui-vizia`)",
        "type": "cargo",
        "notes": "Declarative UI framework with Skia backend",
    },
    {
        "dir": "eframe_template",
        "name": "**eframe** (`eframe_template`)",
        "type": "cargo",
        "notes": "",
    },
    {
        "dir": "rust-ui-gtk",
        "name": "**relm4** (`rust-ui-gtk`)",
        "type": "cargo",
        "notes": "Built with relm4 (requires gtk4 system deps)",
    },
    {
        "dir": "rust-ui-freya",
        "name": "**freya** (`rust-ui-freya`)",
        "type": "cargo",
        "notes": "React-like UI using Dioxus & Skia renderer",
    },
    {
        "dir": "rust-ui-iced-tiny-skia",
        "name": "**iced (tiny-skia)** (`rust-ui-iced-tiny-skia`)",
        "type": "cargo",
        "notes": "Calculator app using iced 0.14 with `tiny-skia` renderer",
    },
    {
        "dir": "python-ui-dearpygui",
        "name": "**dearpygui** (`python-ui-dearpygui`)",
        "type": "python",
        "notes": "Python Immediate Mode GUI",
    },
    {
        "dir": "rust-ui-xilem",
        "name": "**xilem** (`rust-ui-xilem`)",
        "type": "cargo",
        "notes": "Modern UI framework by Linebender (Vello/Wgpu backend)",
    },
]


def build_app(app_info):
    app_dir = app_info["dir"]
    app_type = app_info["type"]
    abs_app_dir = os.path.abspath(app_dir)

    if app_type == "cargo":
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
            print(f"Failed to build cargo crate {app_dir}, checking existing binary...", file=sys.stderr)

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
            return None, "N/A"
        size_mb = os.path.getsize(bin_path) / (1024 * 1024)
        return [bin_path], f"{round(size_mb)} MB"

    elif app_type == "go":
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

        if not os.path.isfile(bin_path):
            return None, "N/A"
        size_mb = os.path.getsize(bin_path) / (1024 * 1024)
        return [bin_path], f"{round(size_mb)} MB"

    elif app_type == "python":
        venv_py = os.path.join(abs_app_dir, ".venv", "bin", "python")
        if os.path.isfile(venv_py):
            cmd = [venv_py, "main.py"]
        else:
            cmd = ["uv", "run", "python", "main.py"]
        return cmd, "N/A"

    return None, "N/A"


def measure_app(app_info):
    app_dir = app_info["dir"]
    abs_app_dir = os.path.abspath(app_dir)
    cmd, size_str = build_app(app_info)
    if not cmd:
        return {
            "name": app_info["name"],
            "size": size_str,
            "rss": "Build Failed",
            "uss": "Build Failed",
            "uss_val": float("inf"),
            "notes": app_info["notes"],
        }

    print(f"Running {app_dir} and measuring with footprint...", file=sys.stderr)
    proc = subprocess.Popen(
        cmd, cwd=abs_app_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    time.sleep(3.5)

    if proc.poll() is not None:
        return {
            "name": app_info["name"],
            "size": size_str,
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
        ps_out = subprocess.check_output(
            ["ps", "-o", "rss=", "-p", str(pid)], text=True
        ).strip()
        if ps_out:
            rss_kb = float(ps_out.split()[0])
            rss_str = f"{rss_kb / 1024:.2f} MB"
    except Exception:
        pass

    try:
        out = subprocess.check_output(
            ["footprint", "-f", "bytes", "-p", str(pid)], text=True, stderr=subprocess.DEVNULL
        )
        match = re.search(r"phys_footprint:\s*(\d+)", out)
        if match:
            b = int(match.group(1))
            footprint_val = b / (1024 * 1024)
            footprint_str = f"{footprint_val:.1f} MB"
        else:
            # Fallback formatted
            out_fmt = subprocess.check_output(
                ["footprint", "-p", str(pid)], text=True, stderr=subprocess.DEVNULL
            )
            m = re.search(r"phys_footprint:\s*([0-9\.]+\s*\w+)", out_fmt)
            if not m:
                m = re.search(r"Footprint:\s*([0-9\.]+\s*\w+)", out_fmt)
            if m:
                footprint_str = m.group(1)
                num_m = re.search(r"([0-9\.]+)", footprint_str)
                if num_m:
                    footprint_val = float(num_m.group(1))
    except Exception as e:
        print(f"Footprint error for {app_dir}: {e}", file=sys.stderr)

    try:
        proc.terminate()
        proc.wait(timeout=2)
    except Exception:
        proc.kill()

    return {
        "name": app_info["name"],
        "size": size_str,
        "rss": rss_str,
        "uss": footprint_str,
        "uss_val": footprint_val,
        "notes": app_info["notes"],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Measure memory usage (using footprint) and binary size of GUI apps."
    )
    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="Update README.md with the results",
    )
    args = parser.parse_args()

    results = []
    for app_info in APPS:
        res = measure_app(app_info)
        results.append(res)

    # Sort by Unique memory (USS/footprint_val) ascending
    results.sort(key=lambda x: x["uss_val"])

    print("\n| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |")
    print("| --- | --- | --- | --- | --- |")
    for r in results:
        print(f"| {r['name']} | {r['size']} | {r['rss']} | {r['uss']} | {r['notes']} |")

    if args.update_readme:
        readme_path = os.path.join(os.path.dirname(__file__), "README.md")
        with open(readme_path, "r") as f:
            content = f.read()

        table_lines = [
            "| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |",
            "| --- | --- | --- | --- | --- |",
        ]
        for r in results:
            table_lines.append(
                f"| {r['name']} | {r['size']} | {r['rss']} | {r['uss']} | {r['notes']} |"
            )
        new_table_str = "\n".join(table_lines)

        pattern = r"\| Framework\s+\| Binary Size.*?\n(?=\n|\Z)"
        new_content = re.sub(pattern, new_table_str + "\n", content, flags=re.DOTALL)
        with open(readme_path, "w") as f:
            f.write(new_content)
        print("\nSuccessfully updated README.md!", file=sys.stderr)


if __name__ == "__main__":
    main()
