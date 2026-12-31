"""Усі основні константи, шляхи та пресети проєкту."""

from pathlib import Path

# Корінь проєкту (папка з .bat та точками входу)
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
CONFIGS_DIR = ROOT_DIR / "montage_configs"
TIMECODES_DIR = ROOT_DIR / "timecodes"
DEFAULT_CONFIG_NAME = "montage_config.json"
CONFIG_FILE = ROOT_DIR / DEFAULT_CONFIG_NAME

# === ПАРАМЕТРИ ФІНАЛЬНОГО ВІДЕО ===
# Для вертикального Reels/TikTok поміняйте на 1080, 1920
FINAL_W, FINAL_H = 1920, 1080
FINAL_FPS = 30
VIDEO_CRF = "18"
VIDEO_PRESET = "medium"
VIDEO_TIMESCALE = "30000"

AUDIO_RATE = "48000"
AUDIO_CHANNELS = "2"
AUDIO_BITRATE = "192k"

MUSIC_FADE_IN = 0.4
MUSIC_FADE_OUT = 1.5

# === ПАРАМЕТРИ ПРЕВ'Ю ===
PREVIEW_W, PREVIEW_H = 854, 480
PREVIEW_FPS = 15
PREVIEW_CRF = "28"
PREVIEW_PRESET = "veryfast"
PREVIEW_TEMP_DIR = Path("_tmp_preview")
DEFAULT_PREVIEW_DIR = "previews"
DEFAULT_PREFIX = "preview"
DEFAULT_MAX_CLIPS_PER_BATCH = 80

# === РОЗШИРЕННЯ ФАЙЛІВ ТА ТИМЧАСОВІ ПАПКИ ===
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".ts", ".m4v", ".webm"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
TEMP_DIR = Path("_tmp_montage")

# === ЗНАЧЕННЯ ЗА ЗАМОВЧУВАННЯМ ===
DEFAULT_RAW_DIR = "raw"
DEFAULT_SELECTED_LIST = "selected.txt"
DEFAULT_MANUAL_LIST = "manual_selected.txt"
DEFAULT_CLIP_DUR = 3.0
DEFAULT_TRIM_END = 0.0
DEFAULT_MUSIC_VOLUME = 1.0
DEFAULT_BLUR_PRESET = "none"
DEFAULT_BLUR_STRENGTH = 20
DEFAULT_CENTER_WINDOW_PCT = 62
DEFAULT_LOGO_X = 0.84
DEFAULT_LOGO_Y = 0.04
DEFAULT_LOGO_SCALE = 12.0
DEFAULT_LOGO_OPACITY = 0.90
DEFAULT_OUTPUT_NAME = "final.mp4"
DEFAULT_MANUAL_OUTPUT = "manual_final.mp4"

# === ПРЕСЕТИ СТАТИЧНОГО БЛЮРУ ТЕЛЕМЕТРІЇ (OSD) ТА МІСЦЕВОСТІ ===
# ключ -> (назва для UI, специфікація):
#   - list[(x, y, w, h)] : розмити тільки вказані прямокутники
#   - "center_window"    : розмити все крім центрального вікна
#   - "auto"             : автопідбір пресету за назвою файлу (BLUR_FILENAME_RULES)
#   - dict{"mode": "osd_terrain", "keep_sharp": [...], "force_blur": [...]} :
#       розмити весь кадр (місцевість + OSD), залишити чіткими вікна keep_sharp
#       (ціль у центрі + назва борту) і примусово заблюрити force_blur (троттл / висота)
DEFAULT_AUTO_BLUR_FALLBACK = "center_window"

# Правила автопідбору пресету за назвою файлу (перевіряються зверху вниз, без урахування регістру)
BLUR_FILENAME_RULES: list[tuple[str, str]] = [
    (r"черешн\w*[\s_-]+низ|cherry[\s_-]+low", "osd_cherry_low"),
    (r"черешн\w*[\s_-]+4[xх:]3|cherry[\s_-]+4[xх:]3", "osd_cherry_4x3"),
    (r"черешн|cherry", "osd_cherry"),
    (r"стр[іи]кс|strix", "osd_strix"),
    (r"шрайк|shrike|бета[\s_-]+аналог|аналог[\s_-]+бета|\bаналог\b|\banalog\b", "osd_shrike"),
    (r"(?:ст[іи]нг|sting)[\s_-]+(?:альфа|alpha)", "osd_sting_alpha"),
    (r"ст[іи]нг|sting", "osd_sting"),
    (r"(?:p1[\s_-]*sun|п[іи]сюн|vb140)[\s_-]+(?:obs|грифон|gryphon|в[іи]кн)", "osd_p1sun_obs"),
    (r"p1[\s_-]*sun|п[іи]сюн|vb140", "osd_p1sun"),
    (r"мав[іи]к|mavic|\bdji\b", "mavic"),
]

BLUR_PRESETS: dict[str, tuple[str, list[tuple[float, float, float, float]] | str | dict]] = {
    "none": ("Без блюру", []),
    "auto": ("Авто по назві файлу (OSD + місцевість)", "auto"),
    "osd_cherry": (
        "Черешня — OSD + місцевість (16:9)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.324, 0.220, 0.352, 0.625),  # квадратне вікно цілі (676×675, зміщено вниз)
                (0.375, 0.848, 0.285, 0.056),  # назва борту GEN.CHERRY_AIR
            ],
            "force_blur": [
                (0.34, 0.635, 0.12, 0.085),  # троттл / швидкість у центрі
                (0.56, 0.635, 0.13, 0.085),  # висота у центрі
            ],
        },
    ),
    "osd_cherry_low": (
        "Черешня низ — OSD + місцевість (16:9)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.311, 0.240, 0.378, 0.670),  # квадратне вікно цілі (726×724, до y=0.91)
                (0.142, 0.960, 0.270, 0.038),  # GEN.CHERRY_AIR у нижньому рядку
            ],
            "force_blur": [
                (0.34, 0.635, 0.12, 0.085),  # троттл у центрі
                (0.56, 0.635, 0.13, 0.085),  # висота у центрі
            ],
        },
    ),
    "osd_cherry_4x3": (
        "Черешня 4x3 — OSD + місцевість",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.317, 0.245, 0.366, 0.650),  # квадратне вікно цілі (702×702, до GEN.CHERRY_AIR)
                (0.385, 0.900, 0.260, 0.056),  # зміщена вниз назва GEN.CHERRY_AIR
            ],
            "force_blur": [
                (0.36, 0.685, 0.10, 0.065),  # троттл
                (0.55, 0.685, 0.12, 0.065),  # висота
            ],
        },
    ),
    "osd_strix": (
        "Стрікс — OSD + місцевість (16:9)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.324, 0.220, 0.352, 0.625),  # квадратне вікно цілі (676×675, зміщено вниз)
                (0.375, 0.848, 0.235, 0.056),  # назва борту STRIX SWORD
            ],
            "force_blur": [
                (0.34, 0.635, 0.12, 0.085),   # троттл у центрі
                (0.56, 0.635, 0.13, 0.085),   # висота у центрі
                (0.435, 0.752, 0.105, 0.046), # ARMED
            ],
        },
    ),
    "osd_shrike": (
        "Шрайк — OSD + місцевість (4:3 аналог)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.225, 0.260, 0.350, 0.620),  # квадратне вікно (672×670, центр 4:3 аналогу, вниз)
            ],
            "force_blur": [
                (0.245, 0.602, 0.118, 0.066),  # S XX (троттл / швидкість)
                (0.412, 0.602, 0.198, 0.066),  # ALT XX.Xm (висота)
            ],
        },
    ),
    "osd_sting": (
        "Стінг — OSD + місцевість (Онікс)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.294, 0.180, 0.362, 0.710),  # вікно цілі по центру кадру Sting (695×724)
                (0.425, 0.080, 0.095, 0.044),  # назва борту STING (до pad)
            ],
            "force_blur": [],
        },
    ),
    "osd_sting_alpha": (
        "Стінг Альфа — OSD + місцевість",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.285, 0.195, 0.430, 0.715),  # вікно цілі Sting Альфа (до y=0.91)
                (0.445, 0.068, 0.095, 0.044),  # назва борту STING
            ],
            "force_blur": [],
        },
    ),
    "osd_p1sun": (
        "P1-Sun — OSD + місцевість (повний екран)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.235, 0.205, 0.530, 0.630),  # вікно цілі P1-Sun повний екран
                (0.400, 0.870, 0.180, 0.065),  # назва борту VB140
            ],
            "force_blur": [],
        },
    ),
    "osd_p1sun_obs": (
        "P1-Sun OBS — OSD + місцевість (Грифон / вікно)",
        {
            "mode": "osd_terrain",
            "keep_sharp": [
                (0.268, 0.255, 0.415, 0.525),  # вікно цілі P1-Sun у вікні OBS (без 4-значної висоти справа)
                (0.398, 0.790, 0.148, 0.065),  # назва борту VB140
            ],
            "force_blur": [],
        },
    ),
    "bottom": (
        "Низ (телеметрія / координати)",
        [(0.0, 0.87, 1.0, 0.13)],
    ),
    "top_bottom": (
        "Верх + низ (FPV DVR / OSD)",
        [(0.0, 0.0, 1.0, 0.12), (0.0, 0.87, 1.0, 0.13)],
    ),
    "mavic": (
        "Mavic / DJI (верх, низ, кути)",
        [
            (0.0, 0.0, 1.0, 0.10),
            (0.0, 0.86, 1.0, 0.14),
            (0.0, 0.10, 0.16, 0.18),
            (0.84, 0.10, 0.16, 0.18),
        ],
    ),
    "corners": (
        "4 кути (показники по кутах)",
        [
            (0.0, 0.0, 0.28, 0.16),
            (0.72, 0.0, 0.28, 0.16),
            (0.0, 0.84, 0.28, 0.16),
            (0.72, 0.84, 0.28, 0.16),
        ],
    ),
    "center_window": (
        "Все крім центру (місцевість / приціл)",
        "center_window",
    ),
}
