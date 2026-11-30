"""Deterministic headline artwork for the WeChat daily. No network or model."""
import io
import math
import re
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from src.wechat.constants import COVER_H, COVER_W
from src.wechat.cover import _find_chinese_font

FONT_DIR = Path("/usr/share/fonts/opentype/noto")
PALETTES = {
    "voice": ("#D7F867", "#5A89DC", "语音交互"),
    "model": ("#83CAFF", "#4385DC", "模型发布"),
    "paper": ("#D1B7FF", "#866AD1", "论文精选"),
    "news": ("#FFD89B", "#B68968", "今日头条"),
}


def _font(size, bold=False):
    path = FONT_DIR / ("NotoSansCJK-Bold.ttc" if bold else "NotoSansCJK-Regular.ttc")
    if path.is_file():
        return ImageFont.truetype(str(path), size, index=2)
    return _find_chinese_font(size)


def _fit(draw, text, font, width):
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text.rstrip() + "…", font=font) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def _split(draw, text, font, width):
    if draw.textlength(text, font=font) <= width:
        return [text]
    end = 1
    while end < len(text) and draw.textlength(text[:end + 1], font=font) <= width:
        end += 1
    # Avoid cutting an English word when a nearby space is an option.
    if end < len(text) and text[end - 1:end].isascii() and text[end:end + 1].isascii():
        space = text.rfind(" ", 0, end)
        if space > end * 0.7:
            end = space
    return [text[:end].rstrip(), text[end:].lstrip()]


def _topic(title, category, is_paper):
    if is_paper:
        return "paper"
    if re.search(r"语音|声音|全双工|边听边说|speech|voice|audio", title, re.I):
        return "voice"
    if category in {"ai-models", "模型发布/更新", "模型发布", "模型更新"}:
        return "model"
    if category in {"paper", "论文研究"}:
        return "paper"
    return "news"


def _illustrate(draw, kind, accent, soft):
    if kind == "voice":
        for phase, color, weight in ((1.1, soft, 4), (0, accent, 5)):
            points = []
            for x in range(533, 866, 2):
                t = (x - 533) / 332
                amp = 11 + 71 * math.sin(math.pi * t) ** 1.4
                points.append((x, 188 + amp * math.sin(t * math.tau * 1.75 + phase)))
            draw.line(points, fill=color, width=weight, joint="curve")
            for x, y in (points[0], points[-1]):
                draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=color)
    elif kind == "model":
        points = [(550, 215), (615, 149), (615, 266), (695, 212),
                  (767, 132), (767, 277), (843, 206)]
        for first, last in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3),
                            (3, 4), (3, 5), (4, 5), (4, 6), (5, 6)):
            draw.line((points[first], points[last]), fill=soft, width=3)
        for index, (x, y) in enumerate(points):
            r = 9 if index in (0, 3, 6) else 6
            draw.ellipse((x - r, y - r, x + r, y + r), fill=accent)
    elif kind == "paper":
        for shift, color in ((45, soft), (22, soft), (0, accent)):
            points = [(550, 195 + shift), (690, 138 + shift),
                      (837, 195 + shift), (690, 252 + shift), (550, 195 + shift)]
            draw.line(points, fill=color, width=4, joint="curve")
    else:
        for i, length in enumerate((185, 239, 152)):
            x, y = 570 + i * 33, 157 + i * 48
            draw.rounded_rectangle((x, y, x + length, y + 10), radius=5,
                                   fill=accent if i == 0 else soft)
            draw.ellipse((x - 20, y + 2, x - 12, y + 10), fill=accent)


def generate_headline_cover(today: str, news: list[dict], papers: list[dict]) -> bytes:
    """Render the lead story, or the first titled paper when there is no story."""
    news_lead = next((item for item in news if str(item.get("title") or "").strip()), None)
    paper_lead = next((item for item in papers if str(item.get("title") or "").strip()), None)
    lead = news_lead or paper_lead
    if lead is None:
        raise ValueError("No titled item for headline cover")
    is_paper = news_lead is None
    title = re.sub(r"\s+", " ", str(lead["title"])).strip()
    summary = lead.get("summary") or ""
    topic_text = f"{title} {summary}"
    kind = _topic(topic_text, lead.get("category"), is_paper)
    accent, soft, label = PALETTES[kind]
    if kind == "paper" and not is_paper:
        label = "研究动态"

    image = Image.new("RGB", (COVER_W, COVER_H), "#10182A")
    draw = ImageDraw.Draw(image)
    for x in range(480, COVER_W):
        k = ((x - 480) / (COVER_W - 480)) ** 1.35
        draw.line((x, 0, x, COVER_H), fill=(int(16 + 10*k), int(24 + 17*k), int(42 + 20*k)))
    for x in range(544, COVER_W, 42):
        draw.line((x, 0, x, COVER_H), fill="#243148")
    for y in range(26, COVER_H, 42):
        draw.line((528, y, COVER_W, y), fill="#243148")
    _illustrate(draw, kind, accent, soft)

    draw.rounded_rectangle((48, 36, 57, 64), radius=4, fill=accent)
    draw.text((70, 33), "AI DAILY", font=_font(25, True), fill="#F4F7FB")
    draw.text((217, 36), date.fromisoformat(today).strftime("%m.%d"),
              font=_font(20), fill="#A1AFC6")
    counts = f"{len(news)} 条热点 · {len(papers)} 篇论文"
    counts_font = _font(23)
    right = COVER_W - 45
    count_w = math.ceil(draw.textlength(counts, font=counts_font))
    draw.rounded_rectangle((right - count_w - 28, 31, right, 70),
                           radius=10, fill="#1D2B42")
    draw.text((right - 14, 33), counts, font=counts_font, fill="#CDD8E8", anchor="rt")

    display_title = title
    subtitle = label
    parts = re.split(r"[:：]", title, maxsplit=1)
    if len(parts) == 2 and 6 <= len(parts[0].strip()) <= 23 and parts[1].strip():
        display_title = parts[0].strip()
        subtitle = f"{label} · {parts[1].strip()}"

    for size in (75, 68, 61, 54, 47, 42):
        font = _font(size, True)
        lines = _split(draw, display_title, font, 465)
        if draw.textlength(lines[-1], font=font) <= 465:
            break
    if len(lines) == 2:
        lines[-1] = _fit(draw, lines[-1], font, 465)
    for i, line in enumerate(lines):
        y = (132 if len(lines) == 1 else 92) + i * 87
        draw.text((48, y), line, font=font, fill="#F4F7FB" if i == 0 else accent)
    draw.line((51, 302, 110, 302), fill="#667791", width=2)
    subtitle_font = _font(23)
    draw.text((50, 321), _fit(draw, subtitle, subtitle_font, 465),
              font=subtitle_font, fill="#BCC7D8")

    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()
