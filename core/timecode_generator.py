"""Генерація та доповнення текстового файлу таймкодів (manual_selected.txt)."""

import random
from collections.abc import Sequence
from pathlib import Path

from core.config import VIDEO_EXTS
from core.paths import collect_clips_with_roots, format_clip_ref, parse_raw_dirs
from core.timecodes import parse_selected_list, resolve_clip_path

HEADER = (
    "# Формат: файл | позиція | тривалість (необов'язково)\n"
    "# позиція: end — з кінця | -1.5 — обрізати 1.5 с з кінця | 6.3 або 01:12 — старт\n"
    "# тривалість: порожньо — загальна з налаштувань | число — своя (напр.: файл.mp4 | -1.0 | 4.0)\n"
    "# Рядки з '#' пропускаються (можна тимчасово вимкнути кліп).\n\n"
)


def generate_timecodes_list(
    raw_dir: str | Path | Sequence[Path | str],
    output_list: Path,
    recursive: bool = False,
    randomize: bool = False,
    append_only_new: bool = False,
) -> tuple[int, int]:
    """Генерує або доповнює файл таймкодів. Повертає (added_count, total_count)."""
    existing_dirs = [d for d in parse_raw_dirs(raw_dir) if d.exists() and d.is_dir()]
    if not existing_dirs:
        raise ValueError("Не знайдено жодної існуючої папки з відео.")

    clips_with_roots = collect_clips_with_roots(existing_dirs, recursive=recursive)
    if not clips_with_roots:
        joined = ", ".join(str(d) for d in existing_dirs)
        raise ValueError(
            f"В обраних папках ({joined}) не знайдено відеофайлів ({', '.join(sorted(VIDEO_EXTS))})."
        )

    rel_items: list[tuple[str, Path]] = [
        (format_clip_ref(clip, root, existing_dirs, recursive=recursive), clip)
        for root, clip in clips_with_roots
    ]
    output_list.parent.mkdir(parents=True, exist_ok=True)

    if append_only_new and output_list.exists() and output_list.is_file():
        existing = parse_selected_list(output_list, log=lambda _: None)
        name_index = {clip.name.lower(): clip for _, clip in rel_items}
        existing_keys: set[str] = set()
        for fname, _, _ in existing:
            existing_keys.add(fname.replace("\\", "/").lower())
            resolved = resolve_clip_path(existing_dirs, fname, name_index=name_index)
            if resolved is not None:
                existing_keys.add(str(resolved.resolve()).lower())

        new_names = [
            rel_name
            for rel_name, clip_path in rel_items
            if rel_name.lower() not in existing_keys
            and str(clip_path.resolve()).lower() not in existing_keys
        ]
        if randomize:
            random.shuffle(new_names)

        if new_names:
            content = output_list.read_text(encoding="utf-8")
            prefix = "" if (not content or content.endswith("\n")) else "\n"
            with open(output_list, "a", encoding="utf-8") as f:
                if prefix:
                    f.write(prefix)
                for name in new_names:
                    f.write(f"{name} | end\n")
        return len(new_names), len(existing) + len(new_names)

    names = [rel_name for rel_name, _ in rel_items]
    if randomize:
        random.shuffle(names)

    with open(output_list, "w", encoding="utf-8") as f:
        f.write(HEADER)
        for name in names:
            f.write(f"{name} | end\n")
    return len(names), len(names)
