"""wechat — 微信公众号封面图生成常量（尺寸、字体路径）。"""

# 【统一封面｜2026-12-13】删除旧卡片配色和布局常量，主题配色由 headline_cover.py 管理。
# ── 封面图尺寸 ───────────────────────────────────────────────────
COVER_W = 900
COVER_H = 380

# ── 中文字体候选路径（macOS / Windows / Linux）─────────────────
CHINESE_FONT_CANDIDATES = [
    # macOS
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    # Windows - 微软雅黑（Win7+ 默认中文字体）
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/msyhbd.ttc",
    # Windows - 黑体（兼容老系统）
    "C:/Windows/Fonts/simhei.ttf",
    # Windows - 等线（Win10+ 默认）
    "C:/Windows/Fonts/Deng.ttf",
    # Windows - 宋体
    "C:/Windows/Fonts/simsun.ttc",
    # Ubuntu 24.04 - noto-cjk (opentype or truetype)
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Medium.ttc",
    # Ubuntu older - noto-cjk package
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansMonoCJK-Regular.ttc",
    # WenQuanYi (lightweight fallback)
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    # DroidSans
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    # Generic Noto fallback
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]

# Windows 字体目录（用于扫描兜底）
WIN_FONTS_DIR = "C:/Windows/Fonts"
WIN_FONT_KEYWORDS = ("msyh", "simhei", "simsun", "deng", "yahei", "song",
                     "hei", "kai", "ming", "fang")
