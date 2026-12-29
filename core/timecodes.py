"""Пошук відео за назвою, парсинг списку таймкодів і розрахунок вікна кліпу."""

from collections.abc import Callable, Sequence
from pathlib import Path

from core.paths import parse_raw_dirs, parse_timecode


def resolve_clip_path(
    raw_dir: str | Path | Sequence[Path | str],
    fname: str,
    name_index: dict[str, Path] | None = None,
) -> Path | None:
    dirs = parse_raw_dirs(raw_dir)
    fname_posix = fname.replace("\\", "/")

    as_path = Path(fname)
    if as_path.is_absolute() and as_path.exists() and as_path.is_file():
        return as_path

    for d in dirs:
        if not d.exists() or not d.is_dir():
            continue
        direct = d / fname
        if direct.exists() and direct.is_file():
            return direct
        if d.name:
            prefix = f"{d.name}/"
            if fname_posix.lower().startswith(prefix.lower()):
                sub = d / fname_posix[len(prefix) :]
                if sub.exists() and sub.is_file():
                    return sub

    if as_path.exists() and as_path.is_file():
        return as_path

    target_name = Path(fname).name
    if name_index is not None:
        return name_index.get(target_name.lower())

    for d in dirs:
        if not d.exists() or not d.is_dir():
            continue
        for match in d.rglob("*"):
            if match.is_file() and match.name == target_name:
                return match
    return None


def parse_selected_list(
    list_path: Path,
    log: Callable[[str], None] = print,
) -> list[tuple[str, str, float | None]]:
    """Читає список формату: назва_файлу | позиція | тривалість."""
    entries: list[tuple[str, str, float | None]] = []
    with open(list_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            fname = parts[0].strip()
            if not fname:
                continue
            pos_raw = parts[1].split("#", 1)[0].strip() if len(parts) > 1 else ""
            pos = pos_raw if pos_raw else "end"
            dur_raw = parts[2].split("#", 1)[0].strip() if len(parts) > 2 else ""
            try:
                if pos.lower() != "end":
                    parse_timecode(pos)
                dur = parse_timecode(dur_raw) if dur_raw else None
                if dur is not None and dur <= 0:
                    raise ValueError(f"тривалість має бути > 0 ({dur_raw})")
            except ValueError as err:
                log(f"  [ПОПЕРЕДЖЕННЯ] Рядок {line_num} пропущено: {err}")
                continue
            entries.append((fname, pos, dur))
    return entries


def compute_clip_window(
    clip_dur: float, pos: str, dur: float, trim_end: float
) -> tuple[float, float]:
    """Обчислює (start, actual_dur) з урахуванням режиму позиції та обрізки кінця."""
    effective_end = max(0.0, clip_dur - trim_end)
    pos_clean = pos.strip()

    if pos_clean.lower() == "end":
        start = max(0.0, effective_end - dur)
        return start, min(dur, max(0.0, effective_end - start))

    val = parse_timecode(pos_clean)
    if val < 0 or (pos_clean.startswith("-") and val == 0.0):
        clip_end = max(0.0, clip_dur + val)
        start = max(0.0, clip_end - dur)
        return start, min(dur, max(0.0, clip_end - start))

    start = val
    if trim_end > 0 and start + dur > effective_end:
        actual_dur = max(0.0, effective_end - start)
    else:
        actual_dur = min(dur, max(0.0, clip_dur - start))
    return start, actual_dur


def fit_entries_to_budget(
    entries: list[tuple[str, str, float | None]],
    default_clip_dur: float,
    max_clips_dur: float | None,
) -> tuple[list[tuple[str, str, float]], float]:
    """Повертає (кліпи_з_тривалістю, сумарна_тривалість), що вміщуються в max_clips_dur."""
    resolved = [(f, p, d if d is not None else default_clip_dur) for f, p, d in entries]
    if max_clips_dur is None:
        return resolved, sum(d for _, _, d in resolved)
    selected, acc = [], 0.0
    for item in resolved:
        if acc + item[2] > max_clips_dur + 1e-6:
            break
        selected.append(item)
        acc += item[2]
    return selected, acc
