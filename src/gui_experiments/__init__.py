import argparse
from collections.abc import Iterator
from pathlib import Path

from .measure import measure
from .parsers import parse_readme_full, update_readme_single_entry


def get_cli_parser(frameworks: list[str]):
    parser = argparse.ArgumentParser(
        description="Measure memory usage (using footprint) and binary size of GUI apps."
    )
    parser.add_argument(
        "apps",
        nargs="*",
        choices=frameworks,
        help="Optional app framework directory name to measure (e.g. rust-ui-fyrox)",
    )
    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="Update README.md directly entry by entry with the Markdown tables",
    )
    return parser


def main():
    apps = list(get_apps())
    parser = get_cli_parser(apps)
    args = parser.parse_args()
    selected_apps: list[str] = args.apps or apps
    parsed_apps = {f["framework"]: f for f in parse_readme_full()}

    for dir_name in selected_apps:
        app_info = parsed_apps[dir_name]
        res = measure(app_info)
        if args.update_readme:
            update_readme_single_entry(res)


def get_apps() -> Iterator[str]:
    root = Path(__file__).resolve().parents[2]
    if not (root / "pyproject.toml").exists():
        root = Path(__file__).parent
    for item in sorted(root.iterdir()):
        if (
            item.is_dir()
            and not item.name.startswith((".", "__"))
            and item.name not in ("target", ".venv")
            and (
                (item / "Cargo.toml").exists()
                or (item / "go.mod").exists()
                or (item / "Package.swift").exists()
                or (item / "main.py").exists()
                or (item / "pubspec.yaml").exists()
            )
        ):
            yield item.name

