#!/usr/bin/env python3
import argparse
import subprocess
import time
import os
import sys

DEFAULT_CRATES = [
    "eframe_template",
    "rust-ui-druid",
    "rust-ui-egui",
    "rust-ui-gtk",
    "rust-ui-iced",
    "rust-ui-iui",
    "rust-ui-slint",
    "rust-ui-wxdragon",
    "rust-ui-objc2",
    "rust-ui-fltk",
    "rust-ui-freya",
    "rust-ui-vizia",
    "rust-ui-cxx-qt",
    "rust-ui-gpui",
    "rust-ui-xilem",
    "rust-ui-iced-tiny-skia",
]



def format_mb(kb_str):
    try:
        if not kb_str or kb_str == "N/A":
            return "N/A"
        return f"{float(kb_str) / 1024:.2f} MB"
    except ValueError:
        return "N/A"


def measure_crate(crate):
    print(f"Building {crate}...", file=sys.stderr)
    try:
        if crate in ["rust-ui-freya", "rust-ui-vizia", "rust-ui-cxx-qt", "rust-ui-xilem", "rust-ui-iced-tiny-skia", "rust-ui-iced"]:
            subprocess.run(
                ["cargo", "build", "--release"],
                cwd=crate,
                check=True,
                stderr=sys.stderr,
                stdout=subprocess.DEVNULL,
            )
        else:
            subprocess.run(
                ["cargo", "build", "--release", "-p", crate],
                check=True,
                stderr=sys.stderr,
                stdout=subprocess.DEVNULL,
            )
    except subprocess.CalledProcessError:
        print(f"Failed to build {crate}", file=sys.stderr)
        return {"size": "N/A", "rss": "Build Failed", "uss": "Build Failed"}

    bin_path = (
        f"./{crate}/target/release/{crate}"
        if crate in ["rust-ui-freya", "rust-ui-vizia", "rust-ui-cxx-qt", "rust-ui-xilem", "rust-ui-iced-tiny-skia", "rust-ui-iced"]
        else f"./target/release/{crate}"
    )
    if not os.path.isfile(bin_path):
        # find the binary
        try:
            bin_path = (
                subprocess.check_output(
                    [
                        "find",
                        "./target/release",
                        "-maxdepth",
                        "1",
                        "-name",
                        crate,
                        "-type",
                        "f",
                    ],
                    text=True,
                )
                .strip()
                .split("\n")[0]
            )
        except Exception:
            bin_path = ""

        if not bin_path or not os.path.isfile(bin_path):
            return {"size": "N/A", "rss": "Binary not found", "uss": "Binary not found"}

    size_output = subprocess.check_output(["du", "-m", bin_path], text=True)
    size_mb = size_output.split()[0] + " MB"

    proc = subprocess.Popen(
        [bin_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    time.sleep(3)

    if proc.poll() is not None:
        # Exited early
        return {"size": size_mb, "rss": "N/A", "uss": "N/A"}

    pid = proc.pid
    rss_kb = "N/A"
    uss = "N/A"

    try:
        ps_out = subprocess.check_output(
            ["ps", "-o", "rss=", "-p", str(pid)], text=True
        ).strip()
        if ps_out:
            rss_kb = ps_out.split()[0]
    except Exception:
        pass

    try:
        vmmap_out = subprocess.check_output(
            ["vmmap", "-summary", str(pid)], text=True, stderr=subprocess.DEVNULL
        )
        for line in vmmap_out.split("\n"):
            if "Physical footprint:" in line:
                uss = line.split()[2]
                break
    except Exception:
        pass

    try:
        proc.terminate()
        proc.wait(timeout=2)
    except Exception:
        proc.kill()

    return {
        "size": size_mb,
        "rss": format_mb(rss_kb) if rss_kb != "N/A" else "N/A",
        "uss": uss,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Measure memory usage and binary size of Rust GUI crates."
    )
    parser.add_argument(
        "crates",
        nargs="*",
        default=DEFAULT_CRATES,
        help="Specific crates to measure. Defaults to all.",
    )
    args = parser.parse_args()

    print("| Framework | Binary Size | Memory (RSS) | Unique Mem (USS) |")
    print("|---|---|---|---|")

    for crate in args.crates:
        res = measure_crate(crate)
        print(f"| {crate} | {res['size']} | {res['rss']} | {res['uss']} |")

    print("\nDone! Copy the markdown table above to your README.", file=sys.stderr)


if __name__ == "__main__":
    main()
