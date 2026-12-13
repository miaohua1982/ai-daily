"""
新闻管线 — NewsPipeline 实现了 GeneratorPipeline 抽象接口。

职责：fetch（aihot + newsnow）→ dedup（URL + 语义）→ render → write → git
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

from src.pipeline import GeneratorPipeline

# 延迟导入避免顶层循环依赖
from src.news.fetcher import fetch_data as _fetch_impl
from src.news.renderer import generate_html as _render_impl


_BARE_URL = re.compile(r"(?:(?:https?://|www\.)[^\s<>]+|<(?:https?://|www\.)[^\s<>]+>)", re.IGNORECASE)


def _is_link_only_news(item: Dict[str, Any]) -> bool:
    """标题、摘要和描述都没有正文，非空部分只包含网址时，才丢弃该热点。"""
    # 不检查来源链接字段：正常新闻也有链接。单独检查 description，
    # 避免 summary 只是 URL 时，把仍有文字描述的条目误删。
    tokens = [
        token
        for key in ("title", "summary", "description")
        for token in str(item.get(key) or "").split()
    ]
    return bool(tokens) and all(_BARE_URL.fullmatch(token) for token in tokens)


class NewsPipeline(GeneratorPipeline):
    """AI 日报新闻管线。

    Usage::

        pipeline = NewsPipeline()
        pipeline.run(config, index_file, archive_dir, "daily news dashboard", output_dir)
    """

    OUTPUT_DIR  = Path(__file__).parent.parent.parent  # ai-daily 根目录
    ARCHIVE_DIR = OUTPUT_DIR / "archive" / "news"
    INDEX_FILE  = OUTPUT_DIR / "daily_news.html"
    CONFIG_FILE = OUTPUT_DIR / "config" / "news_config.yaml"

    # ── 抽象方法实现 ──────────────────────────────────────

    def fetch_data(self, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Step 1: 获取每日新闻原始数据（aihot 主源 → newsnow 备用源）。返回 items 列表，每条含 publishTime。"""
        return _fetch_impl(config)

    def generate_html(self, items: List[Dict[str, Any]]) -> str:
        """Step 4: 将 item 列表渲染为 HTML 字符串。"""
        return _render_impl(items)

    def filter_data(self, items: List[Dict[str, Any]], config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """过滤无正文的纯链接条目，以及未达到配置最短摘要长度的新闻。"""
        min_len = config.get("filter", {}).get("min_summary_len", 20)
        kept = []
        link_only_count = 0
        short_summary_count = 0
        for item in items:
            # 长 URL 也可能通过字数门槛，先排除只有网址的条目。
            if _is_link_only_news(item):
                link_only_count += 1
                continue
            summary = item.get("summary") or item.get("description") or ""
            if len(summary.strip()) < min_len:
                short_summary_count += 1
                continue
            kept.append(item)
        if link_only_count:
            print(f"[INFO] News filter_data dropped {link_only_count} link-only items")
        if short_summary_count:
            print(f"[INFO] News filter_data dropped {short_summary_count} short-summary items (<{min_len} chars)")
        return kept
