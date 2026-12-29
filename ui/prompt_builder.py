"""Розрахунок BPM та генерація тексту ШІ-промпта (без прив'язки до Tkinter)."""

import math


def compute_recommended_bpms(clip_dur: float) -> list[int]:
    """Повертає рекомендовані темпи BPM під задану довжину кліпу."""
    bpms: list[int] = []
    for beats in (4, 6, 8):
        bpm = round(60.0 * beats / clip_dur)
        if 65 <= bpm <= 200 and bpm not in bpms:
            bpms.append(bpm)
    return bpms


def build_ai_prompt(
    *,
    target_dur: float,
    clip_dur: float,
    trim_end: float,
    intro_dur: float,
    outro_dur: float,
    num_batches: int,
    is_end_mode: bool,
    extra: str,
) -> tuple[str, str]:
    """
    Формує (текст_розрахунку, текст_промпта) для вкладки «2. Промпт».
    """
    clips_block_dur = max(clip_dur, target_dur - intro_dur - outro_dur)
    clips_needed = max(1, round(clips_block_dur / clip_dur))
    actual_total = intro_dur + clips_needed * clip_dur + outro_dur
    bpms = compute_recommended_bpms(clip_dur)
    bpm_str = " / ".join(f"{b} BPM" for b in bpms) if bpms else "на слух"

    per_batch = max(1, math.ceil(clips_needed / num_batches))
    total_from_batches = per_batch * num_batches

    if num_batches == 1:
        batch_txt = f"{clips_needed} кліпів"
    elif total_from_batches == clips_needed:
        batch_txt = f"по {per_batch} з кожної з {num_batches} пачок"
    else:
        batch_txt = f"по {per_batch} з {num_batches} пачок (усього {total_from_batches})"

    calc_summary = (
        f"Нарізка: {clips_needed} × {clip_dur:.2f} с = {clips_needed * clip_dur:.1f} с "
        f"(разом ~{actual_total:.1f} с, {batch_txt})\n"
        f"Музика: від {clips_needed * clip_dur:.0f} с · ритм: {bpm_str}"
    )

    if num_batches > 1:
        if total_from_batches == clips_needed:
            count_instruction = (
                f"З цього прев'ю-файлу відбери рівно {per_batch} найвидовищніших моментів "
                f"(усього в мене {num_batches} прев'ю-файлів, разом вони дадуть підсумкові {clips_needed} кліпів)."
            )
        else:
            count_instruction = (
                f"З цього прев'ю-файлу відбери {per_batch} найвидовищніших моментів "
                f"(усього в мене {num_batches} прев'ю-файлів, пізніше я об'єднаю найкращі в підсумкові {clips_needed} кліпів)."
            )
    else:
        count_instruction = (
            f"Відбери рівно {clips_needed} найвидовищніших моментів із цього прев'ю-файлу."
        )

    if is_end_mode:
        trim_note = (
            f" (врахуй, що останні {trim_end:.2f} с кожного файлу скрипт автоматично обріже від перешкод)"
            if trim_end > 0
            else ""
        )
        format_block = (
            f"Для кожного обраного ролика буде взято його кінцівку довжиною {clip_dur:.2f} с{trim_note}.\n"
            "Поверни результат СУВОРО у форматі для файлу selected.txt (по одному рядку на кліп, "
            "без нумерації, без пояснень і без зайвого тексту):\n"
            "точна_назва_файлу_з_верхнього_кута | end\n\n"
            "Якщо в якомусь ролику в самому кінці довгі перешкоди й потрібно відступити, наприклад, 1.5 с від кінця, напиши:\n"
            "точна_назва_файлу_з_верхнього_кута | -1.5"
        )
    else:
        format_block = (
            f"Для кожного обраного моменту вкажи точну секунду старту (з таймкоду у верхньому куті кадру) "
            f"для фрагмента довжиною {clip_dur:.2f} с.\n"
            "Поверни результат СУВОРО у форматі для файлу selected.txt (по одному рядку на кліп, "
            "без нумерації, без пояснень і без зайвого тексту):\n"
            "точна_назва_файлу_з_верхнього_кута | секунда_старту\n"
            "Приклад:\n"
            "ФПВ 14.mp4 | 6.3"
        )

    prompt_lines = [
        "Проаналізуй це прев'ю-відео. У лівому верхньому куті кожного кадру написано точну назву вихідного файлу та його таймкод.",
        "",
        count_instruction,
        f"Тривалість кожного фрагмента у фінальному монтажі: {clip_dur:.2f} сек.",
    ]
    if extra:
        prompt_lines.append(f"Критерії відбору: {extra}")
    prompt_lines.extend(["", format_block])

    return calc_summary, "\n".join(prompt_lines)
