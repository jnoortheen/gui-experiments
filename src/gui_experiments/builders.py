import os
import subprocess
import sys

from .thints import App, Built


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


def _build_flutter(app_dir: str, abs_app_dir: str) -> Built | None:
    print(f"Building Flutter app {app_dir}...", file=sys.stderr)
    try:
        subprocess.run(
            ["flutter", "build", "macos", "--release"],
            cwd=abs_app_dir,
            check=True,
            stderr=sys.stderr,
            stdout=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        print(f"Failed to build Flutter app {app_dir}", file=sys.stderr)

    release_dir = os.path.join(
        abs_app_dir, "build", "macos", "Build", "Products", "Release"
    )
    app_bundle = None
    if os.path.isdir(release_dir):
        for f in os.listdir(release_dir):
            if f.endswith(".app"):
                app_bundle = os.path.join(release_dir, f)
                break

    if not app_bundle:
        return None

    bin_dir = os.path.join(app_bundle, "Contents", "MacOS")
    bin_path = None
    if os.path.isdir(bin_dir):
        for f in os.listdir(bin_dir):
            fp = os.path.join(bin_dir, f)
            if os.path.isfile(fp) and os.access(fp, os.X_OK):
                bin_path = fp
                break

    if not bin_path:
        return None

    total_size = 0
    for root, _, files in os.walk(app_bundle):
        for file in files:
            fp = os.path.join(root, file)
            if not os.path.islink(fp):
                total_size += os.path.getsize(fp)
    size_mb = total_size / (1024 * 1024)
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
    elif "flutter" in app_dir:
        return _build_flutter(app_dir, abs_app_dir)

    return None

