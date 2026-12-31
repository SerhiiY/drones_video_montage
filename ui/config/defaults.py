"""Скидання полів форм і автовизначення файлів інтро/аутро/музики."""

from pathlib import Path

from core.config import (
    AUDIO_EXTS,
    BLUR_PRESETS,
    DATA_DIR,
    DEFAULT_BLUR_PRESET,
    DEFAULT_BLUR_STRENGTH,
    DEFAULT_CLIP_DUR,
    DEFAULT_LOGO_OPACITY,
    DEFAULT_LOGO_SCALE,
    DEFAULT_LOGO_X,
    DEFAULT_LOGO_Y,
    DEFAULT_MANUAL_LIST,
    DEFAULT_MANUAL_OUTPUT,
    DEFAULT_MUSIC_VOLUME,
    DEFAULT_OUTPUT_NAME,
    DEFAULT_PREFIX,
    DEFAULT_PREVIEW_DIR,
    DEFAULT_RAW_DIR,
    DEFAULT_SELECTED_LIST,
    DEFAULT_TRIM_END,
    VIDEO_EXTS,
)
from core.paths import auto_detect_file
from ui.models import MontageForm


def reset_form_defaults(
    app,
    form: MontageForm,
    intro: Path | None,
    outro: Path | None,
    music: Path | None,
) -> None:
    form.raw_var.set(DEFAULT_RAW_DIR)
    if form.is_manual:
        form.list_var.set(str(DATA_DIR / DEFAULT_MANUAL_LIST) if DATA_DIR.is_dir() else DEFAULT_MANUAL_LIST)
        form.output_var.set(str(DATA_DIR / DEFAULT_MANUAL_OUTPUT) if DATA_DIR.is_dir() else DEFAULT_MANUAL_OUTPUT)
        if form.recursive_var is not None:
            form.recursive_var.set(False)
        if form.randomize_var is not None:
            form.randomize_var.set(False)
    else:
        form.list_var.set(DEFAULT_SELECTED_LIST)
        form.output_var.set(DEFAULT_OUTPUT_NAME)

    form.clip_dur_var.set(str(DEFAULT_CLIP_DUR))
    form.trim_end_var.set(str(DEFAULT_TRIM_END))
    form.debug_var.set(False)
    form.blur_preset_var.set(BLUR_PRESETS[DEFAULT_BLUR_PRESET][0])
    form.blur_strength_var.set(str(DEFAULT_BLUR_STRENGTH))

    for flag, f_var, s_var, d_var, lbl, default_d in (
        (form.use_intro, form.intro_file_var, form.intro_start_var, form.intro_dur_var, form.lbl_intro_info, "5.0"),
        (form.use_outro, form.outro_file_var, form.outro_start_var, form.outro_dur_var, form.lbl_outro_info, "5.0"),
        (form.use_music, form.music_file_var, form.music_start_var, form.music_vol_var, form.lbl_music_info, str(DEFAULT_MUSIC_VOLUME)),
    ):
        flag.set(False)
        f_var.set("")
        s_var.set("0.0")
        d_var.set(default_d)
        if lbl:
            lbl.config(text="")

    form.use_logo.set(False)
    form.logos.clear()
    form.logo_file_var.set("")
    form.logo_x_var.set(DEFAULT_LOGO_X)
    form.logo_y_var.set(DEFAULT_LOGO_Y)
    form.logo_scale_var.set(DEFAULT_LOGO_SCALE)
    form.logo_opacity_var.set(DEFAULT_LOGO_OPACITY)
    app._update_logo_hint(form)

    for detected, flag, f_var, d_var, lbl in (
        (intro, form.use_intro, form.intro_file_var, form.intro_dur_var, form.lbl_intro_info),
        (outro, form.use_outro, form.outro_file_var, form.outro_dur_var, form.lbl_outro_info),
        (music, form.use_music, form.music_file_var, None, form.lbl_music_info),
    ):
        if detected and lbl:
            flag.set(True)
            f_var.set(str(detected))
            app._probe_media_duration(detected, lbl, d_var, form)

    app._toggle_media_fields(form)
    app._refresh_form_stats(form)


def apply_auto_defaults(app) -> None:
    app.pv_raw_var.set(DEFAULT_RAW_DIR)
    app.pv_recursive_var.set(False)
    app.pv_trim_end_var.set(str(DEFAULT_TRIM_END))
    app.pv_out_var.set(DEFAULT_PREVIEW_DIR)
    app.pv_prefix_var.set(DEFAULT_PREFIX)
    app.pv_interleave_var.set(True)

    app.pr_target_dur_var.set("90")
    app.pr_mode_combo.current(0)
    app.pr_extra_var.set(
        "Різноманіття за типами цілей, днем/ніччю та ракурсами. Без порожніх прольотів і сильних перешкод."
    )

    intro = auto_detect_file(VIDEO_EXTS, keyword="intro")
    outro = auto_detect_file(VIDEO_EXTS, keyword="outro")
    music = auto_detect_file(AUDIO_EXTS, keyword="music") or auto_detect_file(AUDIO_EXTS)

    reset_form_defaults(app, app.ai_form, intro, outro, music)
    reset_form_defaults(app, app.manual_form, intro, outro, music)
    app._refresh_preview_stats(update_batches=True)
    app._refresh_prompt()
