# AGENTS.md — Программа для монтажа відео БПЛА

Компактна довідка по архітектурі проєкту, щоб швидко орієнтуватися без перечитування всіх модулів.

## 1. Огляд і запуск
- **Стек:** Python 3.13, Tkinter (`ttk`), `ffmpeg` / `ffprobe` у PATH.
- **Точка входу:** `start.bat` → `pythonw -m ui` (`ui/__main__.py` → `ui/app.py:MontageApp`).
- **Вихідний формат:** `1920x1080`, `30 fps`, `libx264` (`CRF 18`, `medium`, `yuv420p`), звук `AAC 48kHz stereo 192k` (`core/config.py`).
- **Конфіг GUI:** `montage_config.json` у корені проєкту (зберігає стан вкладок `preview`, `prompt`, `montage` (ШІ), `manual`).
- **Мова інтерфейсу і логів:** українська.

## 2. Карта модулів

### `core/` (бізнес-логіка та FFmpeg)
- `core/config.py` — усі константи, параметри відео/прев'ю, `BLUR_PRESETS`, `BLUR_FILENAME_RULES`, `DEFAULT_AUTO_BLUR_FALLBACK`.
- `core/filters/blur.py` — `base_video_filter()`, `resolve_blur_preset(blur_preset, filename)`, `build_blur_filter_complex()`, `_build_osd_terrain_filter()`.
- `core/filters/logo.py` — `build_clip_filter_complex()` — об'єднує блюр і накладання логотипу **після** блюру та `pad` (логотип завжди чіткий).
- `core/montage/pipeline.py` — `run_montage_job()`: Етап 1 (кліпи) → Етап 2 (музика) → Етап 3 (інтро/аутро + фінальний concat).
- `core/montage/clip_stage.py` — `encode_all_clips()`: цикл по `entries`, для `"auto"` резолвить пресет по `src.name` і логує обраний шаблон.
- `core/montage/encoders.py` — `encode_clip_silent()` (покадровий `-ss` після `-i`, теж викликає `resolve_blur_preset`), `encode_bumper_with_audio()`.
- `core/montage/audio.py` — накладання музики (`attach_music_to_clips`) і склейка (`concat_segments`).
- `core/preview/pipeline.py`, `batches.py` — генерація пачок низькороздільних прев'ю (`854x480 @ 15fps`) для відбору кліпів.
- `core/paths.py` — парсинг кількох папок через `;` (`parse_raw_dirs`), збір відео (`collect_clips_with_roots`), парсинг таймкодів (`parse_timecode`).
- `core/timecodes.py` — пошук кліпу (`resolve_clip_path`), парсинг списку `файл | позиція | тривалість` (`parse_selected_list`), розрахунок вікна (`compute_clip_window`: підтримує `end`, від'ємний зсув `-1.0` від кінця або старт у сек/таймкоді).
- `core/timecode_generator.py` — автогенерація списку таймкодів для ручного режиму.
- `core/ffmpeg_utils.py` — `run_ffmpeg()` із `cancel_event`, `get_duration()`, `has_audio_stream()`, `write_concat_list()`.
- `core/ffmpeg_text.py` — екранування тексту і пошук шрифту для `drawtext`.

### `ui/` (Tkinter GUI)
- `ui/app.py`, `ui/app_actions.py` — головне вікно `MontageApp` (2 режими: `ШІ` з 3 вкладками Прев'ю/Промпт/Монтаж і `Ручний`) + міксин делегатів.
- `ui/models.py` — `MontageForm`, `blur_preset_key()`, прапорці `SHOW_TRIM_END_FIELD`, `SHOW_DEBUG_LABELS_OPTION`.
- `ui/form_factory.py` — створення `MontageForm`.
- `ui/tabs/montage/` — `fx_section.py` (довжина/BPM, випадайка блюру + сила, логотип), `media_section.py` (інтро/аутро/музика), `sources.py` (папки і список), `layout.py`.
- `ui/controllers/` — `job_validators.py` (збір kwargs для `run_montage_job`), `job_launchers.py`, `media_probe.py` (кеш тривалостей, `toggle_blur_fields`), `worker.py` (`JobRunner` у фоновому потоці), `file_dialogs.py`, `form_stats.py`, `preview_stats.py`, `prompt_actions.py`.
- `ui/config/` — `defaults.py`, `form_io.py`, `storage.py` (читання/запис `montage_config.json`).
- `ui/dialogs/` — `logo_placer/` (інтерактивне розміщення логотипу), `bpm_dialog.py`, `folders_dialog.py`.

## 3. Система блюру OSD + місцевості

### Підтримувані типи специфікацій у `BLUR_PRESETS` (`core/config.py`)
1. `[]` — без блюру (`"none"`).
2. `list[(rx, ry, rw, rh)]` — розмити тільки вказані прямокутники (`bottom`, `top_bottom`, `mavic`, `corners`).
3. `"center_window"` — розмити весь кадр крім центрального вікна (`DEFAULT_CENTER_WINDOW_PCT`).
4. `"auto"` — автопідбір пресету за назвою файлу через `BLUR_FILENAME_RULES` (fallback: `DEFAULT_AUTO_BLUR_FALLBACK = "center_window"`).
5. `dict{"mode": "osd_terrain", "keep_sharp": [...], "force_blur": [...]}`:
   - Один прохід `boxblur` по всьому кадру → `[blurred_full]` (швидко, без артефактів на межах).
   - Поверх `[blurred_full]` накладаються чіткі вікна `keep_sharp` (ціль у центрі + назва борту).
   - Поверх них накладаються розмиті патчі `force_blur` із `[blurred_full]` (троттл та висота, що потрапляють у центр).

### Конвенція назв файлів і діючі OSD-шаблони (1920×1080)
Правила у `BLUR_FILENAME_RULES` перевіряються зверху вниз (специфічні варіанти **обов'язково вище** загальних):
- `(Черешня низ)` → `osd_cherry_low` — `GEN.CHERRY_AIR` у найнижчому рядку зліва (`y: 0.960..0.998`), під телеметрією.
- `(Черешня 4x3)` → `osd_cherry_4x3` — 4:3 кадр із чорною смугою зліва (`4%`), OSD зміщено вниз на ~5%.
- `(Черешня)` → `osd_cherry` — стандартний 16:9 HD OSD (`GEN.CHERRY_AIR` / `GEN_CHERRY.AIR`, `y: 0.848..0.904`).
- `(Стрікс)` / `(Стрикс)` / `Strix` → `osd_strix` — 16:9 HD OSD (`STRIX SWORD`, `y: 0.848..0.904`, верхній RSSI та `ARMED` у блюрі).
- `(Шрайк)` / `Shrike` / `аналог` → `osd_shrike` — 4:3 аналоговий DVR, зсунутий вліво (`x: 0.00..0.83`), вікно цілі центроване по `x: 0.20..0.64`, `S XX` і `ALT XX.Xm` заблюрені окремо.
- `(Sting Альфа)` / `(Стінг Альфа)` → `osd_sting_alpha` — Sting у вікні Альфа (`1818×1080`), назва `STING` вгорі (`y: 0.068..0.112`), вікно цілі по центру (`y: 0.20..0.90`).
- `(Sting)` / `(Стінг)` → `osd_sting` — стандартний Sting (Онікс `2032×1080`), назва `STING` (`y: 0.105..0.147`), вікно цілі по центру (`x: 0.294..0.656`, `y: 0.20..0.875`).
- `(P1-Sun OBS)` / `(P1-Sun Грифон)` → `osd_p1sun_obs` — P1-Sun (`VB140` / `FBWA`) у вікні OBS (`1970×1080`, `68 ГРИФОН`), вікно цілі `x: 0.27..0.70`, `y: 0.27..0.775`, `VB140` (`y: 0.785..0.840`).
- `(P1-Sun)` / `(Писюн)` / `VB140` → `osd_p1sun` — P1-Sun повний екран (`1920×1080`, `68 СІГМА`), вікно цілі `x: 0.24..0.76`, `y: 0.21..0.83`, `VB140` (`y: 0.870..0.932`).
- `(Мавік)` / `Mavic` / `DJI` → `mavic`.

### Як додати новий шаблон OSD
1. Витягти перший кадр еталонного відео, накласти нормалізовану сітку `0.00..1.00` (координати у частках кадру), зняти `keep_sharp` (ціль + назва борту) і `force_blur` (троттл/висота).
2. Додати запис у `BLUR_PRESETS` та регулярку в `BLUR_FILENAME_RULES` у `core/config.py` (UI підхопить новий пресет автоматично з `BLUR_PRESETS`).
3. Перевірити реальним рендером одного кадру через `build_clip_filter_complex(...)` + `ffmpeg`.

## 4. Важливі нюанси та обмеження
- Усі координати кропів/оверлеїв приводяться до парних пікселів (`trunc(.../2)*2`) — критично для `yuv420p`.
- `boxblur` використовує `_safe_boxblur_filter(strength)` з обмеженням радіуса від розмірів кропу (інакше FFmpeg падає на вузьких зонах).
- На Windows `ffmpeg drawtext` потребує явного `fontfile` (`core/ffmpeg_text.py`), бо Fontconfig не налаштований.
- Для PowerShell-скриптів із кириличними шляхами використовувати `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` та `-LiteralPath`.
- Не змінювати існуючі ключі `BLUR_PRESETS` без потреби — вони зберігаються в `montage_config.json`.
