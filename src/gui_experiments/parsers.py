from collections.abc import Iterator
from pathlib import Path

from .thints import App


def _get_readme_path() -> Path:
    p = Path(__file__).resolve().parents[2] / "README.md"
    if p.exists():
        return p
    return Path(__file__).parent / "README.md"


def parse_uss_val(uss_str: str) -> float:
    try:
        return float(uss_str.split()[0])
    except (ValueError, IndexError):
        return float("inf")


def parse_readme_full() -> Iterator[App]:
    readme_path = _get_readme_path()
    if not readme_path.exists():
        return

    with open(readme_path, "r", encoding="utf-8") as f:
        for line in f:
            line_str = line.strip()
            if (not line_str.startswith("|")) or (
                line_str.startswith(("| Framework", "| ---"))
            ):
                continue
            parts = [p.strip() for p in line_str.split("|")[1:-1]]
            if len(parts) < 5:
                continue
            if len(parts) >= 8:
                fw_name, version, released, bin_size, rss, uss, peak, notes = parts[:8]
            elif len(parts) == 6:
                fw_name, bin_size, rss, uss, peak, notes = parts[:6]
                version, released = "N/A", "N/A"
            else:
                fw_name, bin_size, rss, uss, notes = parts[:5]
                version, released = "N/A", "N/A"
                peak = "N/A"

            if not fw_name:
                continue
            yield {
                "framework": fw_name,
                "version": version,
                "released": released,
                "binary_size": bin_size,
                "rss": rss,
                "uss": uss,
                "peak": peak,
                "notes": notes,
            }


def update_readme_single_entry(result: App) -> None:
    readme_path = _get_readme_path()
    assert readme_path.exists()

    content = readme_path.read_text(encoding="utf-8")
    new_lines = []
    version = result.get("version", "N/A")
    released = result.get("released", "N/A")
    for line in content.splitlines(keepends=True):
        if line.strip().startswith("| ") and result["framework"] in line:
            parts = [p.strip() for p in line.strip().split("|")[1:-1]]
            if len(parts) >= 8:
                row_ver = version if version != "N/A" else parts[1]
                row_rel = released if released != "N/A" else parts[2]
                new_lines.append(
                    f"| {result['framework']} | {row_ver} | {row_rel} | {result['binary_size']} | {result['rss']} | {result['uss']} | {result['peak']} | {result['notes']} |\n"
                )
            else:
                new_lines.append(
                    f"| {result['framework']} | {version} | {released} | {result['binary_size']} | {result['rss']} | {result['uss']} | {result['peak']} | {result['notes']} |\n"
                )
        else:
            new_lines.append(line)

    sort_tables(new_lines)

    readme_path.write_text("".join(new_lines), encoding="utf-8")


def sort_tables(lines: list[str]) -> list[str]:
    """sort the individual tables by uss_val"""
    i = 0
    n = len(lines)
    result: list[str] = []

    while i < n:
        line = lines[i]
        line_str = line.strip()

        if line_str.startswith("|"):
            table_start = i
            while i < n and lines[i].strip().startswith("|"):
                i += 1
            table_lines = lines[table_start:i]

            sep_idx = -1
            for idx, t_line in enumerate(table_lines):
                cleaned = t_line.strip().replace("|", "").strip()
                if cleaned and set(cleaned) <= {"-", ":", " "} and "-" in cleaned:
                    sep_idx = idx
                    break

            if sep_idx != -1:
                header_lines = table_lines[: sep_idx + 1]
                data_lines = table_lines[sep_idx + 1 :]
            else:
                if (
                    table_lines[0].strip().startswith(("| Framework", "| ---"))
                    or "Framework" in table_lines[0]
                ):
                    header_lines = table_lines[:1]
                    data_lines = table_lines[1:]
                else:
                    header_lines = []
                    data_lines = table_lines

            uss_col_idx = 3
            if header_lines:
                headers = [h.strip() for h in header_lines[0].split("|")[1:-1]]
                for h_idx, h in enumerate(headers):
                    if "USS" in h:
                        uss_col_idx = h_idx
                        break

            def row_key(row_line: str, col_idx: int = uss_col_idx) -> float:
                r_str = row_line.strip()
                if not r_str.startswith("|"):
                    return float("inf")
                parts = [p.strip() for p in r_str.split("|")[1:-1]]
                if len(parts) > col_idx:
                    return parse_uss_val(parts[col_idx])
                return float("inf")

            data_lines.sort(key=row_key)
            result.extend(header_lines)
            result.extend(data_lines)
        else:
            result.append(line)
            i += 1

    lines[:] = result
    return lines
