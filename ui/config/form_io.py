"""Серіалізація та відновлення полів однієї форми MontageForm."""

from pathlib import Path

from core.config import BLUR_PRESETS
from ui.models import MontageForm, blur_preset_key


def collect_form_config(form: MontageForm) -> dict:
    data = {
        "raw_dir": form.raw_var.get(),
        "selected_list": form.list_var.get(),
        "clip_dur": form.clip_dur_var.get(),
        "target_dur": form.target_dur_var.get(),
        "trim_end": form.trim_end_var.get(),
        "debug_labels": form.debug_var.get(),
        "blur_preset": blur_preset_key(form.blur_preset_var.get()),
        "blur_strength": form.blur_strength_var.get(),
        "use_intro": form.use_intro.get(),
        "intro_file": form.intro_file_var.get(),
        "intro_start": form.intro_start_var.get(),
        "intro_dur": form.intro_dur_var.get(),
        "use_outro": form.use_outro.get(),
        "outro_file": form.outro_file_var.get(),
        "outro_start": form.outro_start_var.get(),
        "outro_dur": form.outro_dur_var.get(),
        "use_music": form.use_music.get(),
        "music_file": form.music_file_var.get(),
        "music_start": form.music_start_var.get(),
        "music_vol": form.music_vol_var.get(),
        "use_logo": form.use_logo.get(),
        "logo_file": form.logo_file_var.get(),
        "logo_x": round(form.logo_x_var.get(), 4),
        "logo_y": round(form.logo_y_var.get(), 4),
        "logo_scale": round(form.logo_scale_var.get(), 2),
        "logo_opacity": round(form.logo_opacity_var.get(), 3),
        "output": form.output_var.get(),
    }
    if form.recursive_var is not None:
        data["recursive"] = form.recursive_var.get()
    if form.randomize_var is not None:
        data["randomize"] = form.randomize_var.get()
    return data


def apply_form_config(app, form: MontageForm, mt: dict, media_only: bool = False) -> None:
    if not media_only:
        for key, var in (
            ("raw_dir", form.raw_var),
            ("selected_list", form.list_var),
            ("clip_dur", form.clip_dur_var),
            ("target_dur", form.target_dur_var),
            ("trim_end", form.trim_end_var),
            ("blur_strength", form.blur_strength_var),
            ("output", form.output_var),
        ):
            if key in mt:
                var.set(str(mt[key]))
        if "debug_labels" in mt:
            form.debug_var.set(bool(mt["debug_labels"]))
        if "blur_preset" in mt and str(mt["blur_preset"]) in BLUR_PRESETS:
            form.blur_preset_var.set(BLUR_PRESETS[str(mt["blur_preset"])][0])
        if form.recursive_var is not None and "recursive" in mt:
            form.recursive_var.set(bool(mt["recursive"]))
        if form.randomize_var is not None and "randomize" in mt:
            form.randomize_var.set(bool(mt["randomize"]))

    for key, var in (
        ("use_intro", form.use_intro),
        ("use_outro", form.use_outro),
        ("use_music", form.use_music),
        ("use_logo", form.use_logo),
    ):
        if key in mt:
            var.set(bool(mt[key]))

    for key, var in (
        ("intro_file", form.intro_file_var),
        ("intro_start", form.intro_start_var),
        ("intro_dur", form.intro_dur_var),
        ("outro_file", form.outro_file_var),
        ("outro_start", form.outro_start_var),
        ("outro_dur", form.outro_dur_var),
        ("music_file", form.music_file_var),
        ("music_start", form.music_start_var),
        ("music_vol", form.music_vol_var),
        ("logo_file", form.logo_file_var),
    ):
        if key in mt:
            var.set(str(mt[key]))

    for key, var, lo, hi in (
        ("logo_x", form.logo_x_var, 0.0, 1.0),
        ("logo_y", form.logo_y_var, 0.0, 1.0),
        ("logo_scale", form.logo_scale_var, 2.0, 60.0),
        ("logo_opacity", form.logo_opacity_var, 0.05, 1.0),
    ):
        if key in mt:
            try:
                var.set(max(lo, min(hi, float(mt[key]))))
            except (TypeError, ValueError):
                pass

    app._update_logo_hint(form)
    for path_str, lbl in (
        (form.intro_file_var.get().strip(), form.lbl_intro_info),
        (form.outro_file_var.get().strip(), form.lbl_outro_info),
        (form.music_file_var.get().strip(), form.lbl_music_info),
    ):
        if lbl is None:
            continue
        if path_str and Path(path_str).is_file():
            app._probe_media_duration(Path(path_str), lbl, None, form)
        else:
            lbl.config(text="")

    app._toggle_media_fields(form)
    app._refresh_form_stats(form)
