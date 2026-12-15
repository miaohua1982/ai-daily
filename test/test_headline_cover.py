# ======================================================================
# 【测试新增标识｜2026-11-30｜headline cover】
# 文件：test/test_headline_cover.py
# 原因：远端新增 16 个编辑主题和通用兜底，需要验证分类、排版及真实 PNG 输出。
# 全部离线：不调用模型或网络，图片仅在内存/pytest 临时目录生成。
# ======================================================================
# 【统一封面测试｜2026-12-08】以中央文字边界验证裁切安全，日报和周报共享图像契约。
# 【模型改写回归｜2026-12-13】分别验证跳过模型、采用模拟返回值和改写失败后的本地缩写。
"""日报和论文周报的选题、断词、模型改写及中央方形裁切测试（离线）。"""
import hashlib
import importlib
import io
from unittest.mock import Mock

from PIL import Image, ImageDraw
import pytest

h = importlib.import_module('src.wechat.headline_cover')

THEMES = [
    ('models_release', '全新基础模型正式发布'),
    ('models_arch', 'Transformer注意力架构训练方法'),
    ('agents', '智能体记忆模块'),
    ('workflow', '多智能体工具调用工作流编排'),
    ('coding', '编程智能体代码生成终端工具'),
    ('voice', '全双工语音交互模型'),
    ('vision', '图像生成与文生视频新进展'),
    ('chips', 'GPU芯片和数据中心'),
    ('efficiency', '4-bit量化降低推理成本'),
    ('bench', '基准评测能力测量'),
    ('security', '开源模型发现安全漏洞'),
    ('products', '发布平台新功能公测'),
    ('industry', '公司融资营收财报'),
    ('robotics', '机器人控制机械臂具身智能'),
    ('science', '数学证明量子科学发现'),
    ('health', '临床药物研发医疗诊断'),
    ('other', '今日简报整理'),
]


def assert_png(content):
    assert isinstance(content, bytes)
    assert content.startswith(b'\x89PNG\r\n\x1a\n')
    with Image.open(io.BytesIO(content)) as image:
        assert image.size == (h.COVER_W, h.COVER_H)
        assert image.mode == 'RGB'
        image.verify()


@pytest.mark.parametrize('theme,title', THEMES)
def test_all_themes_classify_and_render(theme, title):
    assert h._topic(title, '') == theme
    content = h.generate_headline_cover('2026-11-30', [{'title':title}], [])
    assert_png(content)
    with Image.open(io.BytesIO(content)) as image:
        assert image.getpixel((899, 0)) == h.hexes(h.PALETTES[theme][0])
        # 右侧必须真的绘制图形，不能只有单色背景。
        assert len(image.crop((532, 76, 867, 321)).getcolors(335 * 245)) > 10


def test_theme_registry_and_motifs_are_complete():
    assert len(h.PALETTES) == 17
    assert set(h.PALETTES) == {theme for theme, _ in THEMES}
    assert len({palette[3] for palette in h.PALETTES.values()}) == 17


@pytest.mark.parametrize('title,summary,expected', [
    ('机器人发现供应链风险漏洞', '', 'security'),
    ('基准评测语音安全', '', 'security'),
    ('临床医疗药物研发中的语音', '', 'health'),
    ('工具资讯', '', 'other'),
    ('公司动态', '', 'other'),
    ('机器人控制', '融资' * 500, 'robotics'),
    ('今日简报', ' ' * 431 + '语音模型', 'other'),
])
def test_specific_signals_and_summary_caps(title, summary, expected):
    assert h._topic(title, summary) == expected


@pytest.mark.parametrize('title', ['工具资讯', '公司动态', '机械臂具身智能'])
def test_cover_does_not_use_source_category(title):
    args = ('2026-12-02', [{'title': title}], [])
    original = h.generate_headline_cover(*args)
    for category in ('ai-models', '模型发布/更新', 'industry', '行业动态', '产品发布/更新', '论文研究'):
        assert h.generate_headline_cover('2026-12-02', [{'title': title, 'category': category}], []) == original


def test_text_normalization():
    assert h._text({'title_zh':' \n ','title':'  A\t B\nC '}, 'title_zh','title') == 'A B C'
    assert h._text({'title':None}, 'title') == ''
    assert h._text({'title':123}, 'title') == '123'


@pytest.fixture
def drawing_spy(monkeypatch):
    original = ImageDraw.Draw
    class CapturedText(list):
        def __init__(self):
            super().__init__()
            self.ink = []

        @property
        def core(self):
            # 【统一封面测试】只提取中央主标题区，不依赖辅助文字的绘制顺序。
            return [value for value, bounds in self.ink
                    if h.SQUARE_LEFT <= bounds[0] and bounds[2] <= h.SQUARE_RIGHT
                    and 85 <= bounds[1] and bounds[3] <= 300]

    rendered = CapturedText()
    def capture(image, *args, **kwargs):
        drawing = original(image, *args, **kwargs)
        text = drawing.text
        def record(position, value, *a, **kw):
            rendered.append(value)
            rendered.ink.append((value, drawing.textbbox(position, value, *a, **{
                key: val for key, val in kw.items() if key in ('font', 'anchor')
            })))
            return text(position, value, *a, **kw)
        drawing.text = record
        return drawing
    monkeypatch.setattr(h.ImageDraw, 'Draw', capture)
    return rendered


@pytest.mark.parametrize('news,papers,expected_title,expected_label', [
    ([{'title':'新闻优先'}], [{'title':'论文次选'}], '新闻优先', '今日头条'),
    ([{'title':' \n '},{'title':'有效新闻'}], [{'title':'论文次选'}], '有效新闻', '今日头条'),
    ([], [{'title':'English title','title_zh':'中文论文','summary_zh':'中文摘要'}], '中文论文', '论文精选'),
    ([{'title':None}], [{'title':'  '},{'title':'有效论文'}], '有效论文', '论文精选'),
    ([], [{'title_zh':'纯中文标题'}], '纯中文标题', '论文精选'),
    ([], [{'title':'临床药物研发医疗诊断'}], '临床药物研发医疗诊断', '论文精选 · 医疗与生命科学'),
])
def test_lead_selection_and_chinese_preference(drawing_spy, news, papers, expected_title, expected_label):
    assert_png(h.generate_headline_cover('2026-11-30', news, papers))
    # 标题允许分两行绘制；应断言合并后的文字完整，而非强求单次绘制。
    assert expected_title == ''.join(drawing_spy.core)
    assert expected_label in drawing_spy
    assert f'{len(news)} 条热点 · {len(papers)} 篇论文' in drawing_spy
    assert '2026年11月30日' in drawing_spy  # 【完整日期】同步更新原有日期显示断言。


@pytest.mark.parametrize(
    "link_title",
    [
        "https://x.com/OpenAI/status/2131466959531442389?a=YeSr2t86SCoYYs1Q-3M&s=20",
        "  <https://example.com/update>  ",
        "www.example.com/update",
    ],
)
def test_daily_cover_skips_bare_link_and_uses_next_hotspot(monkeypatch, link_title):
    # 复现 12 月 13 日：第一条只有链接，选第二条的标题和摘要，但不改变正文计数。
    next_title = "Anthropic 的 Ado Kukic 演示 Claude Code 新增 Learn by Doing 输出风格"
    next_summary = "Claude Code 等用户完成练习后给出反馈。"
    render = Mock(return_value=b"png")
    monkeypatch.setattr(h, "_render_editorial_cover", render)
    news = [
        {"title": link_title, "summary": link_title},
        {"title": next_title, "summary": next_summary},
        {"title": "另一条有效新闻"},
    ]
    assert h.generate_headline_cover("2026-12-13", news, []) == b"png"
    render.assert_called_once_with(
        "2026-12-13", 3, 0, next_title, next_summary, False, edition="daily"
    )


def test_daily_cover_uses_paper_if_all_news_titles_are_links(drawing_spy):
    news = [{"title": "https://example.com/news", "summary": "https://example.com/news"}]
    assert_png(h.generate_headline_cover("2026-12-13", news, [{"title_zh": "有效论文"}]))
    assert "".join(drawing_spy.core) == "有效论文"
    assert "1 条热点 · 1 篇论文" in drawing_spy


def test_daily_cover_keeps_a_real_title_with_a_link(monkeypatch):
    title = "Claude Code 更新：https://example.com/update"
    render = Mock(return_value=b"png")
    monkeypatch.setattr(h, "_render_editorial_cover", render)
    h.generate_headline_cover("2026-12-13", [{"title": title}], [])
    render.assert_called_once_with("2026-12-13", 1, 0, title, "", False, edition="daily")


@pytest.mark.parametrize('news,papers', [([], []), ([{'title':'  '}], []), ([], [{'title_zh':'','title':None}])])
def test_no_titled_content_is_explicit_error(news, papers):
    with pytest.raises(ValueError, match='No titled item'):
        h.generate_headline_cover('2026-11-30', news, papers)


@pytest.mark.parametrize('day', ['not-a-date','2026-02-30'])
def test_invalid_date_is_rejected(day):
    with pytest.raises(ValueError):
        h.generate_headline_cover(day, [{'title':'普通标题'}], [])


@pytest.mark.parametrize('title', [
    '六个汉字标题：副标题',
    'Model Launch: Details',
    '短题：副标题',
    '很长的标题前缀' * 5 + '：副标题',
    '六个汉字标题：  ',
    '长标题测试' * 70,
    'A long English headline ' * 30,
])
def test_title_layout_and_colon_variants(title, monkeypatch):
    monkeypatch.setattr(h, '_rewrite_cover_title', Mock(return_value=None))
    assert_png(h.generate_headline_cover('2026-11-30', [{'title':title}], []))


def test_colon_keeps_the_full_title_in_large_type(drawing_spy, monkeypatch):
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    h.generate_headline_cover('2026-11-30', [{'title':'六个汉字标题：正文细节'}], [])
    assert ''.join(drawing_spy.core) == '六个汉字标题：正文细节'
    assert '今日头条' in drawing_spy
    rewrite.assert_called_once()


def test_cover_request_uses_wechat_config_and_limits_output(monkeypatch):
    import json
    import utils

    config = {'cover_rewrite': {
        'api_key_env': 'COVER_TEST_FAKE_KEY',
        'base_url': 'https://example.test/v1',
        'model': 'configured-model',
        'timeout_seconds': 60,
    }}
    monkeypatch.setattr(utils, 'load_config', Mock(return_value=config))
    monkeypatch.setenv('COVER_TEST_FAKE_KEY', 'fake-test-value')
    result = {'choices': [{'message': {'content': '{"segments":["模型发布","支持分轨"]}'}}]}
    opener = Mock()
    from unittest.mock import MagicMock
    response = MagicMock()
    response.__enter__.return_value.read.return_value = json.dumps(result).encode()
    opener.open.return_value = response
    monkeypatch.setattr(h.urllib.request, 'build_opener', Mock(return_value=opener))

    assert h._rewrite_cover_title('标题', '摘要') == ['模型发布', '支持分轨']
    (request,), kwargs = opener.open.call_args
    payload = json.loads(request.data)
    assert request.full_url == 'https://example.test/v1/chat/completions'
    assert request.get_method() == 'POST'
    assert kwargs == {'timeout': 8}
    assert payload['model'] == 'configured-model'
    assert payload['thinking'] == {'type': 'disabled'}
    assert payload['response_format'] == {'type': 'json_object'}
    assert 'segments' in payload['messages'][0]['content']
    assert '1 到 3 个' in payload['messages'][0]['content']
    assert '省略其姓名' in payload['messages'][0]['content']
    assert '正式产品名、功能名' in payload['messages'][0]['content']
    assert json.loads(payload['messages'][1]['content']) == {'title': '标题', 'summary': '摘要'}
    assert utils.load_config.call_args.args[0].name == 'wechat_config.yaml'
    # 【分类缩写】周报使用论文编辑提示，也适用于只有论文的日报。
    h._rewrite_cover_title('论文', '摘要', is_paper=True)
    paper_prompt = json.loads(opener.open.call_args.args[0].data)['messages'][0]['content']
    assert '论文周报编辑' in paper_prompt and '保留方法名' in paper_prompt


def test_real_png_is_deterministic_and_content_sensitive():
    first = h.generate_headline_cover('2026-11-30', [{'title':'新闻甲'}], [])
    repeat = h.generate_headline_cover('2026-11-30', [{'title':'新闻甲'}], [])
    changed = h.generate_headline_cover('2026-11-30', [{'title':'新闻乙'}], [])
    assert first == repeat
    assert hashlib.sha256(first).digest() != hashlib.sha256(changed).digest()


@pytest.mark.parametrize('bold', [False, True])
def test_noto_font_when_available(monkeypatch, tmp_path, bold):
    name = 'NotoSansCJK-Bold.ttc' if bold else 'NotoSansCJK-Regular.ttc'
    (tmp_path / name).write_bytes(b'fake-font')
    monkeypatch.setattr(h, 'FONT_DIR', tmp_path)
    font = object()
    truetype = Mock(return_value=font)
    monkeypatch.setattr(h.ImageFont, 'truetype', truetype)
    assert h._font(24, bold) is font
    truetype.assert_called_once_with(str(tmp_path / name), 24, index=2)


def test_font_falls_back_to_project_finder(monkeypatch, tmp_path):
    monkeypatch.setattr(h, 'FONT_DIR', tmp_path)
    font = object()
    finder = Mock(return_value=font)
    monkeypatch.setattr(h, '_find_chinese_font', finder)
    assert h._font(24) is font
    finder.assert_called_once_with(24)


def test_color_blending_endpoints():
    assert h.hexes('#142847') == (20, 40, 71)
    assert h.blend('#000000','#FFFFFF',0) == (0,0,0)
    assert h.blend('#000000','#FFFFFF',1) == (255,255,255)


@pytest.mark.parametrize('paper', [False, True])
def test_summary_language_and_description_fallback(monkeypatch, paper):
    classify = Mock(return_value='other')
    monkeypatch.setattr(h, '_topic', classify)
    if paper:
        h.generate_headline_cover('2026-11-30', [], [{'title':'English', 'title_zh':'中文标题', 'summary':'English summary', 'summary_zh':'中文摘要'}])
        classify.assert_called_once_with('中文标题', '中文摘要')
    else:
        h.generate_headline_cover('2026-11-30', [{'title':'模型标题', 'description':'备用摘要', 'category':'ai-models'}], [])
        classify.assert_called_once_with('模型标题', '备用摘要')


def test_editorial_cellgemma_keeps_full_product_name_inside_square(drawing_spy, monkeypatch):
    lead = {
        'title': 'Google DeepMind 开源 CellGemma 细胞响应预测模型',
        'summary': 'Google DeepMind 发布 CellGemma，用于预测人类细胞对候选治疗的响应。',
        'category': 'ai-models',
    }
    before = lead.copy()
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-02', [lead], [{}] * 3))
    # 【统一封面测试】中央保留动作与完整名称，辅助摘要不挤占方形主标题区。
    assert drawing_spy.core == ['Google DeepMind 开源', 'CellGemma']
    assert 'AI 情报' in drawing_spy
    assert '1 条热点 · 3 篇论文' in drawing_spy
    assert lead == before
    rewrite.assert_called_once()


def test_editorial_preserves_product_version_and_drops_long_detail(drawing_spy, monkeypatch):
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    title = '字节 Seed 发布 Seed Audio 1.5，' + '支持视频参考与音频分轨生成' * 50
    assert_png(h.generate_headline_cover('2026-12-02', [{'title': title}], []))
    assert drawing_spy.core == ['字节 Seed 发布', 'Seed Audio 1.5']
    rewrite.assert_called_once()


CLAUDE_DEMO_TITLE = "Anthropic 的 Ado Kukic 演示 Claude Code 新增 Learn by Doing 输出风格"
CLAUDE_DEMO_SUMMARY = (
    "Anthropic 开发者关系的 Ado Kukic 演示 Claude Code 的 Learn by Doing 输出风格："
    "Claude 给出含 Context、Your Task 和 Guidance 的提示后暂停，等你写完代码并确认，"
    "它会先点评一条见解再继续。开启方式为在 v2.1.269 及以上版本运行 /output-style learning。"
)


def test_long_demo_uses_deepseek_candidate_on_cover(drawing_spy, monkeypatch, capsys):
    # 【语义提炼回归】用旧文案验证超宽片段也能重新断行，模型返回的片段并非最终行。
    candidate = ["Claude Code新增学习风格", "写完代码再点评继续"]
    rewrite = Mock(return_value=candidate)
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    news = [{"title": CLAUDE_DEMO_TITLE, "summary": CLAUDE_DEMO_SUMMARY}]

    assert_png(h.generate_headline_cover("2026-12-13", news, []))

    rewrite.assert_called_once_with(CLAUDE_DEMO_TITLE, CLAUDE_DEMO_SUMMARY, is_paper=False)
    assert "".join(drawing_spy.core).replace(" ", "") == "".join(candidate).replace(" ", "")
    assert drawing_spy.core == ["Claude Code", "新增学习风格", candidate[-1]]
    assert not any("Ado Kukic" in line or "..." in line for line in drawing_spy.core)
    assert "Cover title: rewritten" in capsys.readouterr().out


@pytest.mark.parametrize("response", [["Claude Code新增学习风格", "写完代码再点评继续"], None])
def test_model_precedes_local_first_clause(monkeypatch, response):
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    # 先请求模型，只有无结果时才使用本地语义缩写。
    title = "演示新功能：" + CLAUDE_DEMO_TITLE * 5
    rewrite = Mock(return_value=response)
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)

    layout = h._select_cover_layout(draw, title, CLAUDE_DEMO_SUMMARY, h.SQUARE_TITLE_WIDTH, False)

    rewrite.assert_called_once_with(title, CLAUDE_DEMO_SUMMARY, is_paper=False)
    assert layout["selection_method"] == ("rewritten" if response else "source_shortened")
    expected = "".join(response) if response else "Claude Code 新增 Learn by Doing"
    assert "".join(layout["headline"]["lines"]).replace(" ", "") == expected.replace(" ", "")


def test_short_demo_keeps_original_if_model_unavailable(monkeypatch):
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    title = "Claude Code 新增 Learn by Doing 输出风格"

    layout = h._select_cover_layout(draw, title, CLAUDE_DEMO_SUMMARY, h.SQUARE_TITLE_WIDTH, False)

    assert layout["selection_method"] == "original"
    assert "".join(layout["headline"]["lines"]).replace(" ", "") == title.replace(" ", "")
    rewrite.assert_called_once()


def test_editorial_wrap_keeps_words_and_entire_title():
    draw = ImageDraw.Draw(Image.new('RGB', (900, 380)))
    title = 'Understanding shared experts across AI model layers'
    font = h._font(35, True)
    width = max(h._editorial_width(draw, part, font)
                for part in ('Understanding shared experts', 'across AI model layers'))
    lines, fitted_font = h._editorial_wrap(draw, title, width, (35,))
    assert len(lines) == 2
    assert ' '.join(lines) == title
    assert all(h._editorial_width(draw, line, fitted_font) <= width for line in lines)


VERY_LONG_PAPER = '超长论文题目用于考察不同训练策略在共享专家池中的影响' * 10
PAPER_SUMMARY = '这项研究比较共享专家池里的训练策略。后续结果见摘要。'


@pytest.mark.parametrize('response,expected,mode', [
    (['共享专家池', '影响训练策略'], '共享专家池影响训练策略', 'rewritten'),
    (['W' * 150], '这项研究比较共享专家池里的训练策略', 'source_shortened'),
    (['标题…'], '这项研究比较共享专家池里的训练策略', 'source_shortened'),
    (['性能提升99倍'], '这项研究比较共享专家池里的训练策略', 'source_shortened'),
    ({'title': '错误结构'}, '这项研究比较共享专家池里的训练策略', 'source_shortened'),
    (None, '这项研究比较共享专家池里的训练策略', 'source_shortened'),
    (TimeoutError('simulated timeout'), '这项研究比较共享专家池里的训练策略', 'source_shortened'),
])
def test_editorial_model_is_called_once_and_fallback_has_no_ellipsis(
        drawing_spy, monkeypatch, capsys, response, expected, mode):
    rewrite = Mock(side_effect=response) if isinstance(response, Exception) else Mock(return_value=response)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    paper = {'title': 'English fallback', 'title_zh': VERY_LONG_PAPER, 'summary_zh': PAPER_SUMMARY}
    assert_png(h.generate_headline_cover('2026-12-02', [], [paper]))
    assert ''.join(drawing_spy.core) == expected
    assert not any('…' in value or '...' in value for value in drawing_spy)
    assert f'Cover title: {mode}' in capsys.readouterr().out
    rewrite.assert_called_once_with(VERY_LONG_PAPER, PAPER_SUMMARY, is_paper=True)


def test_editorial_preserves_source_excerpt_instead_of_generic_label(drawing_spy, monkeypatch):
    monkeypatch.setattr(h, '_rewrite_cover_title', Mock(return_value=None))
    assert_png(h.generate_headline_cover('2026-12-02', [], [{'title_zh': VERY_LONG_PAPER}]))
    # 【主题保留修复】兜底仍展示原题片段，并用省略号说明有删节。
    visible = ''.join(drawing_spy.core)
    assert visible.endswith('...') and VERY_LONG_PAPER.startswith(visible[:-3])
    assert '本期论文精选' not in drawing_spy


@pytest.mark.parametrize('edition', ['daily', 'weekly'])
def test_editorial_render_failure_keeps_square_safe_layout(monkeypatch, drawing_spy, edition):
    # 【统一封面测试】异常不能恢复会截断标题的历史布局，也不能重复请求模型。
    monkeypatch.setattr(h, '_render_editorial_cover', Mock(side_effect=RuntimeError('drawing failure')))
    rewrite = Mock(side_effect=AssertionError('fallback must not call model'))
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-02', [], [{'title_zh': '短标题'}], edition=edition))
    assert drawing_spy.core == ['短标题']
    assert ('AI 论文周报' if edition == 'weekly' else 'AI 情报') in drawing_spy
    rewrite.assert_not_called()


# 【统一封面回归｜2026-12-08】周报和日报的选题规则、中央裁切边界与兜底。
@pytest.mark.parametrize('edition,label', [('daily', 'AI 情报'), ('weekly', 'AI 论文周报')])
def test_edition_is_explicit_with_paper_only_input(drawing_spy, edition, label):
    papers = [{'title': 'English ignored', 'title_zh': '中文首篇'}, {'title_zh': '第二篇'}]
    before = [dict(paper) for paper in papers]
    assert_png(h.generate_headline_cover('2026-12-08', [], papers, edition=edition))
    assert drawing_spy.core == ['中文首篇']
    assert label in drawing_spy
    assert papers == before


# 【选题规则回归】刊物类型决定展示样式，新闻和论文的优先级由输入内容决定。
@pytest.mark.parametrize("edition", ["daily", "weekly"])
@pytest.mark.parametrize("papers", [[], [{"title_zh": "首篇论文", "summary_zh": "论文摘要"}]])
def test_valid_news_takes_priority(monkeypatch, drawing_spy, edition, papers):
    """使用 edition 切换刊物，papers 模拟有无论文。monkeypatch 捕获模型输入，drawing_spy 核对封面。"""
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    news = [{"title": " "}, {"title": "首条新闻", "summary": "新闻摘要"}, {"title": "后续新闻"}]
    assert_png(h.generate_headline_cover("2026-12-08", news, papers, edition=edition))
    rewrite.assert_called_once_with("首条新闻", "新闻摘要", is_paper=False)
    assert drawing_spy.core == ["首条新闻"]
    assert ("AI 论文周报" if edition == "weekly" else "AI 情报") in drawing_spy


def test_weekly_uses_first_valid_paper_when_news_unusable(drawing_spy):
    papers = [{'title_zh': ' '}, {'title': 'English version', 'title_zh': '首篇论文'}, {'title_zh': '后续论文'}]
    assert_png(h.generate_headline_cover('2026-12-08', [{'title': 'https://example.org'}], papers, edition='weekly'))
    assert drawing_spy.core == ['首篇论文']
    assert '3 篇精选论文' in drawing_spy


def test_weekly_uses_english_when_chinese_missing(drawing_spy):
    assert_png(h.generate_headline_cover('2026-12-08', [], [{'title_zh': ' ', 'title': 'Shared Experts'}], edition='weekly'))
    assert 'Shared Experts' == ' '.join(drawing_spy.core)


def test_weekly_requires_valid_content_and_rejects_unknown_edition():
    with pytest.raises(ValueError, match='No titled item'):
        h.generate_headline_cover('2026-12-08', [], [], edition='weekly')
    with pytest.raises(ValueError, match='Unknown cover edition'):
        h.generate_headline_cover('2026-12-08', [], [{'title_zh': '论文'}], edition='monthly')


@pytest.mark.parametrize('edition', ['daily', 'weekly'])
@pytest.mark.parametrize('theme,title', THEMES)
def test_real_text_ink_stays_inside_center_crop(drawing_spy, monkeypatch, edition, theme, title):
    # 不仅检查输出尺寸：验证 Pillow 实际绘制的字形未穿过方形裁切边界。
    monkeypatch.setattr(h, '_rewrite_cover_title', Mock(return_value=['主题研究', '方法进展']))
    if edition == 'weekly':
        content = h.generate_headline_cover('2026-12-08', [], [{'title_zh': title}], edition=edition)
    else:
        content = h.generate_headline_cover('2026-12-08', [{'title': title}], [])
    assert drawing_spy.core
    square_left, square_right = (900 - 380) // 2, (900 + 380) // 2
    central = []
    for value, (left, top, right, bottom) in drawing_spy.ink:
        assert not left < square_left < right, value
        assert not left < square_right < right, value
        if left >= square_left and right <= square_right:
            assert square_left + 28 <= left <= right <= square_right - 28, value
            assert 0 <= top <= bottom <= 380, value
            central.append(value)
    assert ('AI 论文周报' if edition == 'weekly' else 'AI 情报') in central
    # 【完整日期回归｜2026-12-09】完整年月日仍须位于中央方形裁切安全区内。
    assert '2026年12月8日' in central
    with Image.open(io.BytesIO(content)) as image:
        thumbnail = image.crop((square_left, 0, square_right, 380)).resize((160, 160))
        assert len(thumbnail.getcolors(160 * 160)) > 30


@pytest.mark.parametrize('response', [None, TimeoutError('fake timeout')])
def test_weekly_long_paper_calls_model_once_and_keeps_safe_fallback(drawing_spy, monkeypatch, response):
    rewrite = Mock(side_effect=response) if isinstance(response, Exception) else Mock(return_value=response)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    papers = [{'title_zh': VERY_LONG_PAPER}]
    assert_png(h.generate_headline_cover('2026-12-08', [], papers, edition='weekly'))
    # 【主题保留修复】兜底仍展示原题片段，并用省略号说明有删节。
    visible = ''.join(drawing_spy.core)
    assert visible.endswith('...') and VERY_LONG_PAPER.startswith(visible[:-3])
    assert '本期论文精选' not in drawing_spy
    assert 'AI 论文周报' in drawing_spy
    rewrite.assert_called_once_with(VERY_LONG_PAPER, '', is_paper=True)


def test_weekly_rewrite_uses_first_paper_and_chinese_summary(drawing_spy, monkeypatch):
    rewrite = Mock(return_value=['共享专家', '训练策略'])
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    papers = [{'title': 'English', 'title_zh': VERY_LONG_PAPER, 'summary': 'English summary', 'summary_zh': '中文摘要'}]
    assert_png(h.generate_headline_cover('2026-12-08', [], papers, edition='weekly'))
    assert drawing_spy.core == ['共享专家', '训练策略']
    rewrite.assert_called_once_with(VERY_LONG_PAPER, '中文摘要', is_paper=True)


def test_illustration_failure_keeps_crop_safe_title(drawing_spy, monkeypatch):
    monkeypatch.setattr(h, '_illustrate', Mock(side_effect=OSError('fake drawing error')))
    assert_png(h.generate_headline_cover('2026-12-08', [], [{'title_zh': '首篇论文'}], edition='weekly'))
    assert drawing_spy.core == ['首篇论文']
    assert 'AI 论文周报' in drawing_spy


def test_overflow_does_not_draw_text_outside_safe_area():
    draw = ImageDraw.Draw(Image.new('RGB', (900, 380)))
    with pytest.raises(ValueError, match='safe area'):
        h._centered_cover_text(draw, '超长文字' * 30, 100, h._font(60), '#FFFFFF')


# 【排版结构回归｜2026-12-08】引导行与主标题各自携带字体，调用者不再记五元组位置。
@pytest.mark.parametrize('is_paper,title,expected_intro,expected_headline', [
    (False, 'MiniMax 发布 MiniMax-M4', 'MiniMax 发布', 'MiniMax-M4'),
    (True, '首篇论文', None, '首篇论文'),
])
def test_selected_layout_groups_text_with_its_own_font(is_paper, title, expected_intro, expected_headline):
    draw = ImageDraw.Draw(Image.new('RGB', (900, 380)))
    layout = h._select_cover_layout(draw, title, '用于理解多模态内容。', h.SQUARE_TITLE_WIDTH, is_paper)
    assert set(layout) == {'intro', 'headline', 'selection_method'}
    assert layout['selection_method'] == 'original'
    headline = layout['headline']
    assert ''.join(headline['lines']) == expected_headline
    assert all(h._editorial_width(draw, line, headline['font']) <= h.SQUARE_TITLE_WIDTH
               for line in headline['lines'])
    if expected_intro is None:
        assert layout['intro'] is None
    else:
        intro = layout['intro']
        assert intro['text'] == expected_intro
        assert h._editorial_width(draw, intro['text'], intro['font']) <= h.SQUARE_TITLE_WIDTH
        assert intro['font'].size < headline['font'].size


# 【主题保留回归｜2026-12-08】覆盖真实失败标题及模型过宽、请求失败场景。
@pytest.mark.parametrize('title', [
    '蚂蚁开源百灵 Ling-3.2-flash 多模态 MoE 模型',
    '蚂蚁开源 百灵 Ling-3.2-flash 多模态 MoE 模型',
    '蚂蚁开源百灵Ling-3.2-flash 多模态 MoE 模型',
])
def test_chinese_brand_and_english_model_keep_topic_when_model_unavailable(drawing_spy, monkeypatch, title):
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-08', [{'title': title}], []))
    assert 'Ling-3.2-flash' in drawing_spy.core
    assert ''.join(drawing_spy.core).replace(' ', '') == '蚂蚁开源百灵Ling-3.2-flash'
    assert '本期热点速览' not in drawing_spy
    rewrite.assert_called_once()


def test_overwide_model_lines_are_reflowed_without_losing_text(drawing_spy, monkeypatch):
    # 模型只给了一个超宽片段，Python 能按词将全部文字原样重排成两行。
    candidate = ['共享专家池改善训练效率']
    rewrite = Mock(return_value=candidate)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-08', [], [{'title_zh': VERY_LONG_PAPER}], edition='weekly'))
    assert ''.join(drawing_spy.core) == candidate[0]
    assert len(drawing_spy.core) == 2
    rewrite.assert_called_once()


@pytest.mark.parametrize('response', [
    None, TimeoutError('fake timeout'), ['无关模型99', '虚构数据999'],
    ['蚂蚁开源Ling-3.2-flash', '560B MoE 支持1M上下文'],
])
def test_unusable_model_response_preserves_model_from_original(drawing_spy, monkeypatch, response):
    # 标题没有发布动作，刻意绕过产品发布拆分，验证后续原文型号兜底。
    title = '百灵 Ling-3.2-flash 多模态 MoE 模型的训练效率与长上下文能力研究'
    rewrite = Mock(side_effect=response) if isinstance(response, Exception) else Mock(return_value=response)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-08', [{'title': title}], []))
    assert 'Ling-3.2-flash' in drawing_spy.core
    assert not any('99' in value or '999' in value for value in drawing_spy.core)
    assert '本期热点速览' not in drawing_spy
    rewrite.assert_called_once()


def test_overwide_source_identifier_keeps_marked_original_excerpt(drawing_spy, monkeypatch):
    title = 'VeryLongModelVersion123' * 15
    monkeypatch.setattr(h, '_rewrite_cover_title', Mock(return_value=None))
    assert_png(h.generate_headline_cover('2026-12-08', [{'title': title}], []))
    visible = ''.join(drawing_spy.core)
    assert visible.endswith('...')
    assert title.startswith(visible[:-3])
    assert '本期热点速览' not in drawing_spy


def test_render_exception_does_not_erase_topic(drawing_spy, monkeypatch):
    title = '百灵 Ling-3.2-flash 多模态 MoE 模型训练效率研究' * 5
    monkeypatch.setattr(h, '_render_editorial_cover', Mock(side_effect=OSError('fake failure')))
    assert_png(h.generate_headline_cover('2026-12-08', [{'title': title}], []))
    assert 'Ling-3.2-flash' in drawing_spy.core
    assert '本期热点速览' not in drawing_spy


def test_excerpt_ink_still_fits_center_crop(drawing_spy, monkeypatch):
    monkeypatch.setattr(h, '_rewrite_cover_title', Mock(return_value=None))
    assert_png(h.generate_headline_cover('2026-12-08', [], [{'title_zh': VERY_LONG_PAPER}], edition='weekly'))
    assert len(drawing_spy.core) == 3
    for value, (left, top, right, bottom) in drawing_spy.ink:
        if value in drawing_spy.core:
            assert 288 <= left <= right <= 612
            assert 103 <= top <= bottom <= 293


# 【三行封面回归｜2026-12-08】允许三行全文，超出三行才省略，且引导行计入上限。
def test_three_line_original_is_kept_without_ellipsis():
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "共享专家训练策略改善推理效率"
    # 210px 只能容纳五个汉字，分三行也必须拆词；增至六个字宽后可完整排下。
    assert h._editorial_wrap(draw, title, 210, (40,), max_lines=3) is None
    assert h._editorial_wrap(draw, title, 245, (40,)) is None
    lines, font = h._editorial_wrap(draw, title, 245, (40,), max_lines=3)
    assert len(lines) == 3
    assert "".join(lines) == title
    assert all(h._editorial_width(draw, line, font) <= 245 for line in lines)


@pytest.mark.parametrize("intro,lines", [(None, ("甲", "乙", "丙", "丁")), ("引导", ("甲", "乙", "丙"))])
def test_cover_layout_rejects_four_total_lines(intro, lines):
    with pytest.raises(ValueError, match="including intro"):
        h._make_cover_layout(headline_lines=lines, headline_font=h._font(40),
                             intro_text=intro, intro_font=h._font(23), selection_method="original")


@pytest.mark.parametrize("edition", ["daily", "weekly"])
def test_overlong_cover_uses_three_lines_then_three_dots(drawing_spy, monkeypatch, edition):
    monkeypatch.setattr(h, "_rewrite_cover_title", Mock(return_value=None))
    news = [{"title": VERY_LONG_PAPER}] if edition == "daily" else []
    papers = [{"title_zh": VERY_LONG_PAPER}] if edition == "weekly" else []
    assert_png(h.generate_headline_cover("2026-12-08", news, papers, edition=edition))
    assert len(drawing_spy.core) == 3
    assert all(not line.endswith("...") for line in drawing_spy.core[:2])
    assert drawing_spy.core[2].endswith("...")
    assert VERY_LONG_PAPER.startswith("".join(drawing_spy.core)[:-3])


# 【英文换行回归｜2026-12-09】复现当天生产标题，验证缩小字号后机构名完整留在第一行。
def test_deepmind_source_excerpt_shrinks_instead_of_splitting_word():
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "Google DeepMind 发布图像模型 Nano Banana 3，主打精确编辑与分层控制"
    layout = h._source_title_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    lines, font = layout["headline"]["lines"], layout["headline"]["font"]
    assert lines[0] == "Google DeepMind"
    assert font.size < 40
    assert len(lines) <= 3
    assert all(h._editorial_width(draw, line, font) <= h.SQUARE_TITLE_WIDTH for line in lines)
    assert not any(line.startswith(("d ", "nd ")) for line in lines)


def test_excerpt_moves_whole_english_word_to_next_line():
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "研究新模型DeepMind提升多模态生成效果" * 6
    layout = h._source_title_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    lines = layout["headline"]["lines"]
    # 所有可见英文字母只能来自完整单词，不允许留下一行 DeepMin、下一行 d。
    import re
    assert all(word == "DeepMind" for line in lines for word in re.findall(r"[A-Za-z]+", line))
    assert len(lines) == 3
    assert lines[-1].endswith("...")


def test_extremely_long_word_is_truncated_once_without_letter_continuation():
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "UnbreakableEnglishName" * 30
    layout = h._source_title_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    lines = layout["headline"]["lines"]
    assert len(lines) == 1
    assert lines[0].endswith("...")
    assert title.startswith(lines[0][:-3])


# 【逗号截句回归｜2026-12-09】最后一行无法完整展示后半句时，在逗号前结束，不显示残句或省略号。
@pytest.mark.parametrize("comma", ["，", ","])
def test_last_line_ends_before_comma_instead_of_ellipsis(comma):
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "Google DeepMind 发布图像模型 Nano Banana 3" + comma + "主打精确编辑与分层控制"
    layout = h._source_title_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    lines = layout["headline"]["lines"]
    assert len(lines) == 3
    assert lines[0] == "Google DeepMind"
    assert lines[-1] == "Nano Banana 3"
    assert not any("主打" in line or "..." in line or comma in line for line in lines)


def test_short_comma_clause_is_preserved_when_it_fits():
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "新模型，开源"
    layout = h._source_title_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    assert layout["headline"]["lines"] == (title,)


def test_comma_outside_last_line_width_keeps_ellipsis():
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "共享专家训练策略" * 12 + "，主打推理效率"
    layout = h._source_title_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    lines = layout["headline"]["lines"]
    assert len(lines) == 3
    assert lines[-1].endswith("...")


# 【背景融合回归｜2026-12-09】所有主题的图案空白处须露出原渐变，且不能把图案一起删除。
@pytest.mark.parametrize("theme", list(h.PALETTES))
def test_illustration_blank_corners_keep_cover_gradient(theme):
    from PIL import ImageChops
    layout = h._make_cover_layout(headline_lines=("测试主题",), headline_font=h._font(40), selection_method="original")
    decorated = h._draw_square_cover("2026-12-09", 10, 10, h.PALETTES[theme], layout, "daily")
    plain = h._draw_square_cover("2026-12-09", 10, 10, h.PALETTES[theme], layout, "daily", decorate=False)
    with Image.open(io.BytesIO(decorated)) as actual, Image.open(io.BytesIO(plain)) as background:
        for corner in ((664, 112), (871, 112), (664, 263), (871, 263)):
            assert actual.getpixel(corner) == background.getpixel(corner)
        assert ImageChops.difference(actual.crop((664, 112, 872, 264)),
                                     background.crop((664, 112, 872, 264))).getbbox() is not None

# 【发布标题回归】先请模型保留产品和变化；失败后仍保留完整产品名。
def test_alphafold_kinome_release(drawing_spy, monkeypatch):
    rewrite = Mock(side_effect=TimeoutError('simulated timeout'))
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    title = 'Google DeepMind 发布 AlphaFold Kinome 预测细胞激酶信号网络'
    h.generate_headline_cover('2026-12-11', [{'title': title}], [])
    rewrite.assert_called_once()
    assert drawing_spy.core == ['Google DeepMind 发布', 'AlphaFold Kinome']


# 【封面断句回归｜2026-12-13】这些标题来自归档或边界样例。模拟模型，避免依赖外网及密钥。
@pytest.mark.parametrize("title,intro,product", [
    ("MiniMax 发布开源多模态 MoE 模型 MiniMax-M4，2.74T 总参数、1M token 上下文", "MiniMax 发布", "MiniMax-M4"),
    ("Google DeepMind 发布图像模型 Nano Banana 3，主打精确编辑", "Google DeepMind 发布", "Nano Banana 3"),
    ("Sand.ai 发布 480B 视频模型 MAGI-2，支持视频生成", "Sand.ai 发布", "MAGI-2"),
])
def test_release_falls_back_to_product_not_architecture_or_parameters(drawing_spy, monkeypatch, title, intro, product):
    rewrite = Mock(return_value=["不应覆盖原文"])
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    h.generate_headline_cover("2026-12-13", [{"title": title}], [])
    assert drawing_spy.core == [intro, product]
    rewrite.assert_called_once()


@pytest.mark.parametrize("title", [
    "OpenAI 发布 GPT-6.2 Astra 与 GPT-6.2 Sol",
    "厂商发布 AI 模型", "厂商发布 MoE 模型", "厂商计划发布 Example",
    "厂商尚未发布 Example", "厂商否认发布 Example", "厂商发布 Example 使用指南",
    "厂商发布 A and B", "厂商收购 Example", "厂商发布 Example 新增功能",
])
def test_ambiguous_release_does_not_become_single_product(title):
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    assert h._release_layout(draw, title, h.SQUARE_TITLE_WIDTH) is None


@pytest.mark.parametrize("term", ["系统", "匹敌", "细胞", "多模态", "共享专家池", "训练策略", "推理效率", "具身智能"])
def test_common_breaks_protect_chinese_terms(term):
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    title = "比较" + term + "表现"
    cuts = set(h._breaks(title, draw, h._font(36, True), h.SQUARE_TITLE_WIDTH))
    assert not cuts.intersection(range(3, 2 + len(term)))
    for lines in (h._editorial_wrap(draw, title, 210, (36,), max_lines=3)[0],
                  h._source_title_layout(draw, title * 6, 210)["headline"]["lines"],
                  h._layout_cover_title(draw, [title[:3], title[3:]], 210)["headline"]["lines"]):
        assert any(term in line for line in lines)


@pytest.mark.parametrize("candidate", [
    "Example 成本上升30%", "Example 成本下降30倍", "Example 成本下降3%",
    "Other 成本下降30%", "Example 成本下降30", "虚构的无关说法",
])
def test_unsupported_model_claims_are_rejected(candidate):
    assert not h._supported_rewrite(candidate, "Example 成本下降 30%", "")


def test_model_claim_keeps_units_and_uncertainty():
    assert h._supported_rewrite("成本下降30%", "Example 成本下降 30％", "")
    assert not h._supported_rewrite("成本上升30%", "成本下降30%，速度上升50%", "")
    assert not h._supported_rewrite("厂商发布 Example", "厂商计划发布 Example", "")
    assert not h._supported_rewrite("厂商发布 Example", "厂商否认发布 Example", "")


def test_paper_keeps_method_and_purpose_when_model_omits_method(monkeypatch):
    title = "Motion Mamba 2.0：用于长时程人形控制的" + "自回归扩散建模研究" * 5
    monkeypatch.setattr(h, "_rewrite_cover_title", Mock(return_value=["长时程人形控制"]))
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    layout = h._select_cover_layout(draw, title, "", h.SQUARE_TITLE_WIDTH, True)
    assert "".join(layout["headline"]["lines"]) == "Motion Mamba 2.0：长时程人形控制"


def test_news_colon_keeps_substance_not_attribution(monkeypatch):
    title = "Microsoft 论文：GitHub Copilot 用单一模型统一代码补全与编辑，输出 token 减少 58.93%"
    monkeypatch.setattr(h, "_rewrite_cover_title", Mock(return_value=None))
    draw = ImageDraw.Draw(Image.new("RGB", (900, 380)))
    layout = h._select_cover_layout(draw, title, "", h.SQUARE_TITLE_WIDTH, False)
    text = "".join(layout["headline"]["lines"])
    assert "GitHub Copilot" in text and "代码补全与编辑" in text


def test_paper_with_link_only_preferred_title_is_skipped(drawing_spy):
    papers = [{"title_zh": "https://example.org", "title": "First Paper"}, {"title_zh": "下一篇"}]
    h.generate_headline_cover("2026-12-13", [], papers, edition="weekly")
    assert drawing_spy.core == ["下一篇"]


# 【版本发布回归｜2026-12-15】复现真实首条新闻。只压缩封面文案，正文保留型号中的 1214。
FLASH_RELEASE = "DeepSeek-V4.1-Flash-1214 发布，强化 Computer Use 与并行工具调用"


@pytest.mark.parametrize("broken_art", [False, True])
def test_dated_model_release_keeps_version_and_action(drawing_spy, monkeypatch, broken_art):
    """检查正常封面和简化封面都不会将发布动作截掉。

    参数
        drawing_spy  记录实际绘制的文字及像素边界。
        monkeypatch  隔离模型请求，并按需模拟插图异常。
        broken_art  为 True 时强制插图失败，验证简化绘制路径。
    """
    rewrite = Mock(return_value=None)
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    if broken_art:
        monkeypatch.setattr(h, "_illustrate", Mock(side_effect=OSError("插图不可用")))
    news = [{"title": FLASH_RELEASE}]
    assert_png(h.generate_headline_cover("2026-12-15", news, []))
    assert drawing_spy.core == ["DeepSeek", "V4.1 Flash", "发布新版本"]
    assert news[0]["title"] == FLASH_RELEASE
    rewrite.assert_called_once()
    for text, (left, top, right, bottom) in drawing_spy.ink:
        if text in drawing_spy.core:
            assert h.SQUARE_LEFT + h.SQUARE_PADDING <= left <= right <= h.SQUARE_RIGHT - h.SQUARE_PADDING
            assert 103 <= top <= bottom <= 293


@pytest.mark.parametrize("title,expected", [
    ("Example V2.0 Pro 0229 正式发布", ("Example", "V2.0 Pro", "发布新版本")),
    ("DeepSeek-V4.1-Flash-1214 发布新版本", ("DeepSeek", "V4.1 Flash", "发布新版本")),
    ("DeepSeek-V4.1-Flash-0230 发布", None),
    ("DeepSeek-V4.1-Flash-2026 发布", None),
    ("DeepSeek-V4.1-Flash-1214 尚未发布", None),
    ("DeepSeek-V4.1-Flash-1214 即将发布", None),
    ("DeepSeek-V4.1-Flash-1214 发布？", None),
    ("DeepSeek-V4.1-Flash-1214 发布，随后取消", None),
    ("DeepSeek-V4.1-Flash-1214 与 Example-V2.0-Pro-1214 发布", None),
    ("DeepSeek-V4.1-Flash-1214 发布使用指南", None),
])
def test_dated_release_requires_confirmed_single_model(title, expected):
    """检查日期与发布语气，避免根据数字后缀猜测发布事实。

    参数
        title  包含版本号、日期或易混淆信息的新闻标题。
        expected  预期的三行封面内容，None 表示应交回常规排版流程。
    """
    draw = ImageDraw.Draw(Image.new("RGB", (h.COVER_W, h.COVER_H)))
    layout = h._release_layout(draw, title, h.SQUARE_TITLE_WIDTH)
    assert (layout["headline"]["lines"] if layout else None) == expected


# 【模型优先回归｜2026-12-15】模拟真实 HTTP 响应，覆盖从单条素材到 PNG 的完整流程。
@pytest.mark.parametrize("title,segments,expected,weekly", [
    (FLASH_RELEASE, ["DeepSeek", "V4.1 Flash", "发布新版本"],
     ["DeepSeek", "V4.1 Flash", "发布新版本"], False),
    ("Google DeepMind 发布 AlphaFold Kinome 预测细胞激酶信号网络",
     ["Google DeepMind", "发布", "AlphaFold Kinome"], ["Google DeepMind 发布", "AlphaFold Kinome"], False),
    ("Google DeepMind 发布 AlphaFold Kinome", ["Google DeepMind 发布", "AlphaFold Kinome"],
     ["Google DeepMind 发布", "AlphaFold Kinome"], False),
    ("开源智能模型", ["开源", "智能模型"], ["开源智能模型"], False),
    ("星河模型正式发布", ["星河模型发布"], ["星河模型发布"], False),
    ("Motion Mamba 2.0：用于长时程人形控制的自回归扩散Mamba",
     ["Motion Mamba 2.0", "长时程人形控制", "自回归扩散"],
     ["Motion Mamba 2.0", "长时程人形控制", "自回归扩散"], True),
])
def test_semantic_segments_to_png(monkeypatch, drawing_spy, capsys, title, segments, expected, weekly):
    """验证每张封面只送出首条标题和摘要，语义片段由 Python 量宽和重排。

    参数
        monkeypatch  设置虚拟密钥并替换网络连接。
        drawing_spy  捕获实际绘制的文字与边界。
        capsys  核对最终选文来源，防止模型结果被拒绝却碰巧与兜底相同。
        title  第一条有效内容的原题。
        segments  模拟 DeepSeek 返回的短语列表。
        expected  预期最终绘制的行，数量可以不同于片段数。
        weekly  是否使用论文周报入口。
    """
    import json
    from unittest.mock import MagicMock

    monkeypatch.setenv("DEEPSEEK_API_KEY", "fake-test-value")
    opener = MagicMock()
    payload = {"message": {"content": json.dumps({"segments": segments})}, "finish_reason": "stop"}
    opener.open.return_value.__enter__.return_value.read.return_value = json.dumps({"choices": [payload]}).encode()
    monkeypatch.setattr(h.urllib.request, "build_opener", Mock(return_value=opener))
    # 【周报入口】与 generate_wechat_papers_weekly.py 一致，传空新闻列表以测试论文提示词。
    news = [] if weekly else [{"title": title, "summary": "新闻摘要"}, {"title": "第二条新闻"}]
    papers = [{"title_zh": title, "summary_zh": "论文摘要"}, {"title_zh": "第二篇论文"}]
    assert_png(h.generate_headline_cover("2026-12-15", news, papers, edition="weekly" if weekly else "daily"))
    opener.open.assert_called_once()
    body = json.loads(opener.open.call_args.args[0].data)
    assert json.loads(body["messages"][1]["content"]) == {
        "title": title, "summary": "论文摘要" if weekly else "新闻摘要",
    }
    assert ("论文周报编辑" if weekly else "AI 日报编辑") in body["messages"][0]["content"]
    assert drawing_spy.core == expected
    assert "Cover title: rewritten" in capsys.readouterr().out
    for text, (left, top, right, bottom) in drawing_spy.ink:
        if text in expected:
            assert h.SQUARE_LEFT + h.SQUARE_PADDING <= left < right <= h.SQUARE_RIGHT - h.SQUARE_PADDING
            assert 103 <= top < bottom <= 293


@pytest.mark.parametrize("response", [
    [], ["一", "二", "三", "四"], ["重复", "重复"], ["  "], [None], ["第一行\n第二行"],
    ["<b>DeepSeek</b>"], ["DeepSeek..."], ["DeepSeek", "V4.2 Flash", "发布新版本"],
    ["DeepSeek", "V4.1 Flash"], ["DeepSeek", "V4.1 Flash", "宣布开源"],
    ["DeepSeek", "V4.1 Flash", "发布" + "新版本" * 30],
    TimeoutError("simulated timeout"),
])
def test_invalid_segments_restore_source_once(monkeypatch, drawing_spy, capsys, response):
    """验证错误数据、失实或排不下时仍能生成完整封面，且不重试。

    参数
        monkeypatch  用模拟请求替代真实调用。
        drawing_spy  记录兜底布局中的实际文案。
        capsys  验证日志中的选文方式。
        response  不可用的响应片段或网络异常。
    """
    rewrite = Mock(side_effect=response) if isinstance(response, Exception) else Mock(return_value=response)
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    h.generate_headline_cover("2026-12-15", [{"title": FLASH_RELEASE}], [])
    rewrite.assert_called_once_with(FLASH_RELEASE, "", is_paper=False)
    assert drawing_spy.core == ["DeepSeek", "V4.1 Flash", "发布新版本"]
    assert "Cover title: source_shortened" in capsys.readouterr().out


def test_missing_key_uses_local_release_without_http(monkeypatch, drawing_spy):
    """验证无密钥时无 HTTP 请求。monkeypatch 隔离网络，drawing_spy 捕获本地封面文字。"""
    opener = Mock(side_effect=AssertionError("缺少密钥时不得连接模型服务"))
    monkeypatch.setattr(h.urllib.request, "build_opener", opener)
    h.generate_headline_cover("2026-12-15", [{"title": FLASH_RELEASE}], [])
    opener.assert_not_called()
    assert drawing_spy.core == ["DeepSeek", "V4.1 Flash", "发布新版本"]


@pytest.mark.parametrize("raw,finish", [
    ('{"segments":["星河模型上线"]}', "length"), ('{"segments":["星河模型上线"]}', "content_filter"),
    ("not-json", "stop"), ('{"lines":["星河模型上线"]}', "stop"),
])
def test_unusable_http_result_keeps_short_title(monkeypatch, drawing_spy, raw, finish):
    """验证响应不完整时保留短原题。raw 和 finish 分别模拟模型正文与结束原因。

    monkeypatch 设置测试密钥和模拟网络，drawing_spy 记录最终绘制的标题。
    """
    import json
    from unittest.mock import MagicMock

    monkeypatch.setenv("DEEPSEEK_API_KEY", "fake-test-value")
    opener = MagicMock()
    payload = {"message": {"content": raw}, "finish_reason": finish}
    opener.open.return_value.__enter__.return_value.read.return_value = json.dumps({"choices": [payload]}).encode()
    monkeypatch.setattr(h.urllib.request, "build_opener", Mock(return_value=opener))
    h.generate_headline_cover("2026-12-15", [{"title": "星河模型发布"}], [])
    opener.open.assert_called_once()
    assert drawing_spy.core == ["星河模型发布"]


def test_daily_paper_uses_paper_prompt_but_keeps_daily_label(monkeypatch, drawing_spy):
    """验证只有论文的日报。monkeypatch 模拟提炼请求，drawing_spy 核对刊名与提炼后的标题。"""
    rewrite = Mock(return_value=["共享专家", "训练策略"])
    monkeypatch.setattr(h, "_rewrite_cover_title", rewrite)
    papers = [{"title_zh": "共享专家的训练策略", "summary_zh": "首篇论文摘要"}, {"title_zh": "下一篇"}]
    h.generate_headline_cover("2026-12-15", [{"title": "https://example.org"}], papers)
    rewrite.assert_called_once_with("共享专家的训练策略", "首篇论文摘要", is_paper=True)
    assert "AI 情报" in drawing_spy and "".join(drawing_spy.core) == "共享专家训练策略"


@pytest.mark.parametrize("text", ["Google DeepMind 发布", "Google DeepMind 开源 AlphaFold Kinome",
                                  "Google DeepMind 发布 AlphaFold"])
def test_release_rewrite_must_keep_product_and_action(text):
    """参数 text 是删掉关键名称或改变动作的候选文案，必须拒绝。"""
    assert not h._supported_rewrite(text, "Google DeepMind 发布 AlphaFold Kinome", "")
