"""Робота зі шляхами, папками відео та пошуком кліпів."""

from collections.abc import Sequence
from pathlib import Path

from core.config import VIDEO_EXTS


def parse_timecode(value: str) -> float:
    """Підтримує секунди ('6.3', '-1.0') і таймкод ('01:23.5' або '0:01:23')."""
    value = value.strip().replace(",", ".")
    if ":" not in value:
        return float(value)
    sign = -1.0 if value.startswith("-") else 1.0
    unsigned = value.lstrip("+-")
    parts = [float(p) for p in unsigned.split(":")]
    if len(parts) == 2:
        return sign * (parts[0] * 60 + parts[1])
    if len(parts) == 3:
        return sign * (parts[0] * 3600 + parts[1] * 60 + parts[2])
    raise ValueError(f"Некоректний формат часу: {value}")


def clean_path_input(raw_value: str) -> str:
    return raw_value.strip().strip('"').strip("'")


def auto_detect_file(exts: set[str], keyword: str | None = None) -> Path | None:
    cwd = Path(".")
    files = sorted(p for p in cwd.iterdir() if p.is_file() and p.suffix.lower() in exts)
    if keyword:
        for p in files:
            if keyword in p.stem.lower():
                return p
        return None
    return files[0] if files else None


def parse_raw_dirs(raw_dirs: str | Path | Sequence[Path | str]) -> list[Path]:
    """Розбирає шлях, список шляхів або рядок з кількома папками (через ';')."""
    if isinstance(raw_dirs, Path):
        raw_items = [str(raw_dirs)]
    elif isinstance(raw_dirs, str):
        raw_items = [
            c for chunk in raw_dirs.replace("\n", ";").split(";") if (c := clean_path_input(chunk))
        ]
    else:
        raw_items = [c for item in raw_dirs if (c := clean_path_input(str(item)))]

    result: list[Path] = []
    seen: set[str] = set()
    for item in raw_items:
        p = Path(item)
        key = str(p).replace("\\", "/").rstrip("/").lower()
        if key and key not in seen:
            seen.add(key)
            result.append(p)
    return result


def format_raw_dirs(dirs: Sequence[Path | str]) -> str:
    return "; ".join(str(Path(d)) for d in dirs if str(d).strip())


def format_clip_ref(
    clip: Path,
    root_dir: Path,
    all_roots: Sequence[Path],
    recursive: bool = False,
) -> str:
    """Формує читабельне посилання на відеофайл для списку таймкодів."""
    if len(all_roots) <= 1:
        return clip.relative_to(root_dir).as_posix() if recursive else clip.name

    names = [d.name.lower() for d in all_roots]
    if all(bool(n) for n in names) and len(set(names)) == len(names):
        return f"{root_dir.name}/{clip.relative_to(root_dir).as_posix()}"
    return clip.resolve().as_posix()


def collect_clips_with_roots(
    raw_dir: str | Path | Sequence[Path | str],
    recursive: bool = False,
) -> list[tuple[Path, Path]]:
    """Збирає відеофайли з однієї або кількох папок без дублікатів."""
    items: list[tuple[Path, Path]] = []
    seen: set[str] = set()
    for d in parse_raw_dirs(raw_dir):
        if not d.exists() or not d.is_dir():
            continue
        iterator = d.rglob("*") if recursive else d.iterdir()
        found = sorted(p for p in iterator if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
        for clip in found:
            key = str(clip.resolve()).lower()
            if key not in seen:
                seen.add(key)
                items.append((d, clip))
    return items


def collect_clips(
    raw_dir: str | Path | Sequence[Path | str],
    recursive: bool = False,
) -> list[Path]:
    return [clip for _, clip in collect_clips_with_roots(raw_dir, recursive=recursive)]
