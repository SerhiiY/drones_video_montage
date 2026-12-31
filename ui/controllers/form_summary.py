"""Форматування підсумкового інфоблоку біля кнопки «Зібрати монтаж»."""

from core.config import BLUR_PRESETS, FINAL_FPS, FINAL_H, FINAL_W
from ui.models import MontageForm, blur_preset_key, get_effective_logos


def format_mmss(seconds: float) -> str:
    mins, secs = divmod(max(0, round(seconds)), 60)
    return f"{mins}:{secs:02d}"


def _plural_clips(n: int) -> str:
    r100, r10 = n % 100, n % 10
    if 11 <= r100 <= 14:
        return f"{n} кліпів"
    if r10 == 1:
        return f"{n} кліп"
    if 2 <= r10 <= 4:
        return f"{n} кліпи"
    return f"{n} кліпів"


def _short_blur_name(form: MontageForm) -> str | None:
    key = blur_preset_key(form.blur_preset_var.get())
    if key == "none":
        return None
    if key == "auto":
        return "Авто"
    label = BLUR_PRESETS.get(key, ("", None))[0]
    short = label.split(" — ", 1)[0].split(" (", 1)[0].strip()
    return short or key


def set_form_summary(
    form: MontageForm,
    *,
    selected_clips: int,
    total_clips: int,
    clips_dur: float,
    intro_dur: float,
    outro_dur: float,
    target_dur: float | None,
    from_folders: bool = False,
) -> None:
    if form.total_hint is None or form.total_details_hint is None:
        return
    if total_clips <= 0:
        form.total_hint.config(text="")
        form.total_details_hint.config(text="")
        return

    if target_dur is not None and selected_clips == 0:
        bumpers = intro_dur + outro_dur
        form.total_hint.config(text="У бажану довжину не вміщується жоден кліп")
        form.total_details_hint.config(
            text=f"Ціль: {format_mmss(target_dur)} ({target_dur:.1f} с) · Інтро+Аутро: {bumpers:.1f} с"
        )
        return

    total = intro_dur + clips_dur + outro_dur
    clips_part = (
        f"{selected_clips} із {total_clips} кліпів"
        if target_dur is not None and selected_clips < total_clips
        else _plural_clips(selected_clips)
    )
    main_text = f"Підсумок: ~{format_mmss(total)} ({total:.1f} с) · {clips_part}"

    parts: list[str] = []
    if intro_dur > 0:
        parts.append(f"Інтро {intro_dur:.1f}с")
    parts.append(f"Кліпи {clips_dur:.1f}с")
    if outro_dur > 0:
        parts.append(f"Аутро {outro_dur:.1f}с")
    breakdown = " + ".join(parts)

    tags: list[str] = [breakdown]
    if from_folders:
        tags.append("з папок")
    tags.append("Музика" if form.use_music.get() and form.music_file_var.get().strip() else "Без музики")
    blur_name = _short_blur_name(form)
    if blur_name:
        tags.append(f"Блюр: {blur_name}")
    if form.use_logo.get():
        active_logos = get_effective_logos(form)
        if len(active_logos) == 1:
            tags.append("Лого")
        elif len(active_logos) > 1:
            tags.append(f"Лого ({len(active_logos)})")
    tags.append(f"{FINAL_W}×{FINAL_H} {FINAL_FPS}fps")

    form.total_hint.config(text=main_text)
    form.total_details_hint.config(text=" · ".join(tags))
