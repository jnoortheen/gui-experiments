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


def parse_uss_val(uss_str: str) -> float:
    try:
        return float(uss_str.split()[0])
    except (ValueError, IndexError):
        return float("inf")


def parse_readme_full() -> tuple[list[dict], list[dict]]:
    native_entries: list[dict] = []
    gpu_entries: list[dict] = []

    readme_path = Path(__file__).parent / "README.md"
    if not readme_path.exists():
        return native_entries, gpu_entries

    current_section = None
    with open(readme_path, "r", encoding="utf-8") as f:
        for line in f:
            line_str = line.strip()
            if line_str.startswith("### Native Controls"):
                current_section = "native"
            elif line_str.startswith("### GPU Based"):
                current_section = "gpu"
            elif (
                line_str.startswith("|")
                and not line_str.startswith("| Framework")
                and not line_str.startswith("| ---")
            ):
                parts = [p.strip() for p in line_str.split("|")[1:-1]]
                if len(parts) >= 5:
                    fw_name = parts[0]
                    bin_size = parts[1]
                    rss = parts[2]
                    uss = parts[3]
                    notes = parts[4]
                    if fw_name:
                        entry = {
                            "framework": fw_name,
                            "binary_size": bin_size,
                            "rss": rss,
                            "uss": uss,
                            "uss_val": parse_uss_val(uss),
                            "notes": notes,
                        }
                        if current_section == "native":
                            native_entries.append(entry)
                        else:
                            gpu_entries.append(entry)

    return native_entries, gpu_entries


def load_readme_data() -> tuple[set[str], dict[str, str]]:
    native_entries, gpu_entries = parse_readme_full()
    native_frameworks = {e["framework"] for e in native_entries}
    framework_notes = {
        e["framework"]: e["notes"] for e in native_entries + gpu_entries
    }
    return native_frameworks, framework_notes


def _build_cargo(app_dir: str, abs_app_dir: str) -> Built | None:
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
    return {"run_cmd": [bin_path], "size": f"{round(size_mb)} MB"}


def _build_go(app_dir: str, abs_app_dir: str) -> Built | None:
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
    return {"run_cmd": [bin_path], "size": f"{round(size_mb)} MB"}


def _build_python(app_dir: str, abs_app_dir: str) -> Built | None:
    venv_py = os.path.join(abs_app_dir, ".venv", "bin", "python")
    if os.path.isfile(venv_py):
        cmd = [venv_py, "main.py"]
    else:
        cmd = ["uv", "run", "python", "main.py"]
    return {"run_cmd": cmd, "size": "N/A"}


def _build_swift(app_dir: str, abs_app_dir: str) -> Built | None:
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
                if (
                    os.path.isfile(fp)
                    and os.access(fp, os.X_OK)
                    and not f.endswith((".d", ".build", ".product"))
                ):
                    bin_path = fp
                    break
    if not bin_path or not os.path.isfile(bin_path):
        return None
    size_mb = os.path.getsize(bin_path) / (1024 * 1024)
    return {"run_cmd": [bin_path], "size": f"{round(size_mb)} MB"}


def build(app_info: App) -> Built | None:
    app_dir = app_info["framework"]
    abs_app_dir = os.path.abspath(app_dir)

    if "rust" in app_dir or app_dir == "eframe_template":
        return _build_cargo(app_dir, abs_app_dir)
    elif "go" in app_dir:
        return _build_go(app_dir, abs_app_dir)
    elif "python" in app_dir:
        return _build_python(app_dir, abs_app_dir)
    elif "swift" in app_dir:
        return _build_swift(app_dir, abs_app_dir)

    return None


def _get_rss_str(pid: int, app_dir: str) -> str:
    try:
        process = psutil.Process(pid)
        rss_bytes = process.memory_info().rss
        return f"{rss_bytes / (1024 * 1024):.2f} MB"
    except (psutil.Error, OSError) as e:
        print(f"psutil error for {app_dir}: {e}", file=sys.stderr)
        return "N/A"


def _sample_footprint(pid: int, app_dir: str) -> tuple[str, float]:
    footprint_str = "N/A"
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
            if isinstance(data, dict):
                processes = data.get("processes")
                if processes:
                    bytes_val = (
                        processes[0].get("auxiliary", {}).get("phys_footprint")
                    )
                if bytes_val is None:
                    bytes_val = data.get("total footprint")

            if bytes_val is not None:
                footprint_val = bytes_val / (1024 * 1024)
                footprint_str = f"{footprint_val:.1f} MB"

            os.unlink(json_path)
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError) as e:
        print(f"Footprint error for {app_dir}: {e}", file=sys.stderr)

    return footprint_str, footprint_val


def _terminate_proc(proc: subprocess.Popen) -> None:
    try:
        proc.terminate()
        proc.wait(timeout=2)
    except (subprocess.SubprocessError, OSError):
        proc.kill()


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
    rss_str = _get_rss_str(pid, app_dir)
    footprint_str, footprint_val = _sample_footprint(pid, app_dir)
    _terminate_proc(proc)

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


def update_readme_tables(
    readme_path: Path, native_entries: list[dict], gpu_entries: list[dict]
) -> None:
    if not readme_path.exists():
        raise FileNotFoundError(f"{readme_path} does not exist.")

    content = readme_path.read_text(encoding="utf-8")
    lines = content.splitlines(keepends=True)
    new_lines = []

    i = 0
    while i < len(lines):
        line = lines[i]
        line_str = line.strip()

        if line_str.startswith("### Native Controls"):
            new_lines.append(line)
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                i += 1
            new_lines.append("\n")
            new_lines.append(render_table(native_entries) + "\n")
        elif line_str.startswith("### GPU Based"):
            new_lines.append(line)
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                i += 1
            new_lines.append("\n")
            new_lines.append(render_table(gpu_entries) + "\n")
        else:
            new_lines.append(line)
            i += 1

    readme_path.write_text("".join(new_lines), encoding="utf-8")


def update_readme_single_entry(new_result: dict) -> None:
    native_entries, gpu_entries = parse_readme_full()
    native_frameworks = {e["framework"] for e in native_entries}

    fw_name = new_result["framework"]
    is_native = fw_name in native_frameworks

    target_list = native_entries if is_native else gpu_entries

    updated = False
    for i, entry in enumerate(target_list):
        if entry["framework"] == fw_name:
            target_list[i] = new_result
            updated = True
            break

    if not updated:
        if is_native:
            native_entries.append(new_result)
        else:
            gpu_entries.append(new_result)

    native_entries.sort(key=lambda x: x["uss_val"])
    gpu_entries.sort(key=lambda x: x["uss_val"])

    readme_path = Path(__file__).parent / "README.md"
    update_readme_tables(readme_path, native_entries, gpu_entries)

    print(f"\nSuccessfully updated README.md entry for {fw_name}!", file=sys.stderr)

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
        "app_filter",
        nargs="?",
        default=None,
        help="Optional app framework directory name to measure (e.g. rust-ui-fyrox)",
    )
    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="Update README.md directly entry by entry with the Markdown tables",
    )
    args = parser.parse_args()

    if args.app_filter:
        apps = [a for a in apps if a["framework"] == args.app_filter]
        if not apps:
            print(f"No app found matching '{args.app_filter}'", file=sys.stderr)
            sys.exit(1)

    results = []
    for app_info in apps:
        res = measure(app_info)
        results.append(res)
        if args.update_readme:
            update_readme_single_entry(res)

    native_frameworks, _ = load_readme_data()
    native_results = [
        r for r in results if r["framework"] in native_frameworks
    ]
    gpu_results = [
        r for r in results if r["framework"] not in native_frameworks
    ]

    native_results.sort(key=lambda x: x["uss_val"])
    gpu_results.sort(key=lambda x: x["uss_val"])

    if native_results:
        print("\n### Native Controls (OS Platform Widgets & C-Bindings)\n")
        print(render_table(native_results))
    if gpu_results:
        print("\n### GPU Based & Custom Renderers\n")
        print(render_table(gpu_results))


DISCONTINUED_FRAMEWORKS = {"rust-ui-druid"}


def get_apps() -> list[App]:
    root = Path(__file__).parent
    _, framework_notes = load_readme_data()
    apps: list[App] = []
    for item in sorted(root.iterdir()):
        if (
            item.is_dir()
            and not item.name.startswith((".", "__"))
            and item.name not in ("target", ".venv")
            and item.name not in DISCONTINUED_FRAMEWORKS
            and (
                (item / "Cargo.toml").exists()
                or (item / "go.mod").exists()
                or (item / "Package.swift").exists()
                or (item / "main.py").exists()
            )
        ):
            name = item.name
            notes = framework_notes.get(name, "")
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
