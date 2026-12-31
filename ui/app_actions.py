"""Міксин методів-делегатів MontageApp у контролери."""

from ui.controllers import (
    file_dialogs,
    form_stats,
    job_launchers,
    media_hints,
    media_probe,
    preview_stats,
    prompt_actions,
)
from ui.dialogs.bpm_dialog import open_bpm_calculator
from ui.dialogs.logo_placer import open_logo_placer


class AppActionsMixin:
    """Підключає дії кнопок і подій вкладок до відповідних контролерів."""

    def _append_log(self, text: str) -> None:
        self.runner.append_log(text)

    def _clear_log(self) -> None:
        self.runner.clear_log()

    def _cancel_job(self) -> None:
        self.runner.cancel()

    def _get_cached_duration(self, path_str: str):
        return media_probe.get_cached_duration(self._media_durations, path_str)

    def _probe_media_duration(self, fp, lbl, dur_var, form) -> None:
        media_probe.probe_media_duration(self, fp, lbl, dur_var, form)

    def _update_logo_hint(self, form) -> None:
        media_hints.update_logo_hint(form)

    def _toggle_blur_fields(self, form) -> None:
        media_probe.toggle_blur_fields(form)

    def _toggle_media_fields(self, form) -> None:
        media_probe.toggle_media_fields(self, form)

    def _refresh_preview_stats(self, update_batches: bool = False) -> None:
        preview_stats.refresh_preview_stats(self, update_batches)

    def _update_batch_hint(self) -> None:
        preview_stats.update_batch_hint(self)

    def _refresh_form_stats(self, form) -> None:
        form_stats.refresh_form_stats(self, form)

    def _refresh_prompt(self) -> None:
        prompt_actions.refresh_prompt(self)

    def _copy_prompt(self) -> None:
        prompt_actions.copy_prompt(self)

    def _save_prompt_file(self) -> None:
        prompt_actions.save_prompt_file(self)

    def _generate_manual_timecodes(self, form) -> None:
        prompt_actions.generate_manual_timecodes(self, form)

    def _browse_pv_out(self) -> None:
        file_dialogs.browse_pv_out(self)

    def _refresh_timecodes_list(self, form) -> None:
        file_dialogs.refresh_timecodes_list(form)

    def _select_form_timecode(self, form, filename: str) -> None:
        file_dialogs.select_form_timecode(self, form, filename)

    def _create_form_timecode(self, form) -> None:
        file_dialogs.create_form_timecode(self, form)

    def _browse_form_list(self, form) -> None:
        file_dialogs.browse_form_list(self, form)

    def _browse_intro(self, form) -> None:
        file_dialogs.browse_intro(self, form)

    def _browse_outro(self, form) -> None:
        file_dialogs.browse_outro(self, form)

    def _browse_music(self, form) -> None:
        file_dialogs.browse_music(self, form)

    def _browse_logo(self, form) -> None:
        file_dialogs.browse_logo(self, form)

    def _browse_form_output(self, form) -> None:
        file_dialogs.browse_form_output(form)

    def _open_path(self, path) -> None:
        file_dialogs.open_path(path)

    def _open_bpm_calculator(self, form) -> None:
        open_bpm_calculator(self.root, form, self._get_cached_duration)

    def _open_logo_placer(self, form) -> None:
        open_logo_placer(self.root, form, media_probe.find_first_preview_clip, self._toggle_media_fields)

    def _start_preview(self) -> None:
        job_launchers.start_preview(self)

    def _start_montage(self, form) -> None:
        job_launchers.start_montage(self, form)
