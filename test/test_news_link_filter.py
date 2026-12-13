"""微信日报在去重、截断、写正文前过滤无正文的纯链接热点。"""
from unittest.mock import Mock

import pytest

import generate_wechat as daily
import generate_daily as dashboard
from src.wechat import fetcher, headline_cover


LINK_TITLE = "https://x.com/OpenAI/status/2131466959531442389?a=YeSr2t86SCoYYs1Q-3M&s=20"
SHARED_SOURCE_URL = "https://x.com/arena/status/2131844174781845787"
CLAUDE_HEADLINE = "Anthropic 的 Ado Kukic 演示 Claude Code 新增 Learn by Doing 输出风格"


@pytest.mark.parametrize(
    ("item", "drop"),
    [
        ({"title": LINK_TITLE, "summary": LINK_TITLE}, True),
        ({"title": LINK_TITLE, "description": "<" + LINK_TITLE + ">"}, True),
        ({"title": "www.example.com", "summary": LINK_TITLE + " " + LINK_TITLE}, True),
        ({"title": LINK_TITLE}, True),
        ({"title": "真实标题", "summary": LINK_TITLE}, False),
        ({"title": LINK_TITLE, "summary": "有实质信息：" + LINK_TITLE}, False),
        ({"title": LINK_TITLE, "summary": LINK_TITLE, "description": "有用的正文"}, False),
    ],
)
def test_only_items_without_text_are_dropped(item, drop):
    # 经看板的公开过滤入口验证，避免规则只在微信入口生效。
    result = dashboard.filter_data([item], {"filter": {"min_summary_len": 0}})
    assert result == ([] if drop else [item])


def test_link_only_news_never_reaches_body_or_cover(monkeypatch, tmp_path):
    # 复现 12 月 13 日。额外安排两条共享同一来源地址，验证过滤在去重和截断前。
    news = [
        {"title": LINK_TITLE, "summary": LINK_TITLE, "sourceUrl": SHARED_SOURCE_URL},
        {
            "title": CLAUDE_HEADLINE,
            "summary": "Claude Code 会在用户完成练习后点评，再继续下一步。",
            "sourceUrl": SHARED_SOURCE_URL,
        },
    ]
    monkeypatch.setattr(fetcher.gd, "fetch_data", lambda **kwargs: news)
    monkeypatch.setattr(daily, "fetch_papers", lambda: [])
    monkeypatch.setattr(daily, "get_now_date_str", lambda: "2026-12-13")
    monkeypatch.setattr(daily, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(daily, "MAX_NEWS", 1)
    generated_news, _, date, html = daily.build_local_artifacts()
    markdown = (tmp_path / "archive/wechat_draft/2026-12-13.md").read_text()
    assert [item["title"] for item in generated_news] == [CLAUDE_HEADLINE]
    assert LINK_TITLE not in markdown and LINK_TITLE not in html
    assert f"**1. [{CLAUDE_HEADLINE}]" in markdown
    assert "热点资讯（1条）" in markdown

    render = Mock(return_value=b"png")
    monkeypatch.setattr(headline_cover, "_render_editorial_cover", render)
    headline_cover.generate_headline_cover(date, generated_news, [])
    assert render.call_args.args[1:4] == (1, 0, CLAUDE_HEADLINE)
