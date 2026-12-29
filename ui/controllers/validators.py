"""Базові перевірки полів вводу (папки, числа/таймкоди, інтро/аутро)."""

from pathlib import Path

from core.paths import parse_raw_dirs, parse_timecode


def validate_raw_dirs(raw_str: str, label: str) -> list[Path]:
    dirs = parse_raw_dirs(raw_str)
    if not dirs:
        raise ValueError(f"Вкажіть хоча б одну папку ({label}).")
    missing = [str(d) for d in dirs if not d.exists() or not d.is_dir()]
    if missing:
        raise ValueError("Не знайдено папки:\n" + "\n".join(missing))
    return dirs


def parse_nonneg_float(raw: str, field_name: str, min_val: float = 0.0) -> float:
    try:
        val = parse_timecode(raw)
    except ValueError as err:
        raise ValueError(f"Поле «{field_name}»: некоректне число ({raw}).") from err
    if val < min_val:
        raise ValueError(f"Поле «{field_name}» має бути >= {min_val}.")
    return val


def validate_bumper(
    use: bool, path_str: str, start_str: str, dur_str: str, label: str
) -> tuple[Path | None, float, float]:
    if not use:
        return None, 0.0, 0.0
    p = Path(path_str.strip())
    if not p.exists() or not p.is_file():
        raise ValueError(f"Файл {label.lower()} не знайдено:\n{p}")
    return (
        p,
        parse_nonneg_float(start_str, f"{label}: старт", min_val=0.0),
        parse_nonneg_float(dur_str, f"{label}: довжина", min_val=0.1),
    )
