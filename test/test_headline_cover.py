# ======================================================================
# 【测试新增标识｜2026-11-30｜headline cover】
# 文件：test/test_headline_cover.py
# 原因：远端新增 16 个编辑主题和通用兜底，需要验证分类、排版及真实 PNG 输出。
# 全部离线：不调用模型或网络，图片仅在内存/pytest 临时目录生成。
# ======================================================================
"""Headline cover 的主题语义、输入选择、排版边界和图像契约。"""
import hashlib
import importlib
import io
from types import SimpleNamespace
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
    assert h._topic(title, '', '') == theme
    content = h.generate_headline_cover('2026-11-30', [{'title':title}], [])
    assert_png(content)
    with Image.open(io.BytesIO(content)) as image:
        assert image.getpixel((0, 0)) == h.hexes(h.PALETTES[theme][0])
        # 右侧必须真的绘制图形，不能只有单色背景。
        assert len(image.crop((532, 76, 867, 321)).getcolors(335 * 245)) > 10


def test_theme_registry_and_motifs_are_complete():
    assert len(h.PALETTES) == 17
    assert set(h.PALETTES) == {theme for theme, _ in THEMES}
    assert len({palette[3] for palette in h.PALETTES.values()}) == 17


@pytest.mark.parametrize('title,summary,tag,expected', [
    ('机器人发现供应链风险漏洞', '', '', 'security'),
    ('基准评测语音安全', '', '', 'security'),
    ('临床医疗药物研发中的语音', '', '', 'health'),
    ('工具资讯', '', '模型发布/更新', 'models_arch'),
    ('公司动态', '', '行业动态', 'industry'),
    ('机器人控制', '融资' * 500, '', 'robotics'),
    ('今日简报', ' ' * 431 + '语音模型', '', 'other'),
])
def test_specific_signals_summary_caps_and_category_tags(title, summary, tag, expected):
    assert h._topic(title, summary, tag) == expected


def test_text_normalization():
    assert h._text({'title_zh':' \n ','title':'  A\t B\nC '}, 'title_zh','title') == 'A B C'
    assert h._text({'title':None}, 'title') == ''
    assert h._text({'title':123}, 'title') == '123'


@pytest.fixture
def drawing_spy(monkeypatch):
    original = ImageDraw.Draw
    rendered = []
    def capture(image, *args, **kwargs):
        drawing = original(image, *args, **kwargs)
        text = drawing.text
        def record(position, value, *a, **kw):
            rendered.append(value)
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
    assert expected_title == ''.join(drawing_spy[3:-1])
    assert expected_label in drawing_spy
    assert f'{len(news)} 条热点 · {len(papers)} 篇论文' in drawing_spy
    assert '11.30' in drawing_spy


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
    rewrite = Mock()
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    h.generate_headline_cover('2026-11-30', [{'title':'六个汉字标题：正文细节'}], [])
    assert ''.join(drawing_spy[3:-1]) == '六个汉字标题：正文细节'
    assert drawing_spy[-1] == '今日头条'
    rewrite.assert_not_called()


LONG_TITLE = '字节 Seed 发布 Seed Audio 1.5，支持视频参考、音频分轨与 6 分钟长生成'


def test_long_title_uses_fitting_rewrite_once(drawing_spy, monkeypatch):
    summary = '支持音频分轨，单次生成最长 6 分钟。'
    lines = ['字节 Seed Audio 1.5', '分轨生成，最长6分钟']
    rewrite = Mock(return_value=lines)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    lead = {'title': LONG_TITLE, 'summary': summary}
    assert_png(h.generate_headline_cover('2026-12-01', [lead], []))
    assert drawing_spy[3:-1] == lines
    assert drawing_spy[-1] == '语音与音频'
    assert lead['title'] == LONG_TITLE
    rewrite.assert_called_once_with(LONG_TITLE, summary)


@pytest.mark.parametrize('response', [
    None, {'title': '错误结构'}, ['一行', '两行', '三行'], ['标题…'],
    ['字' * 12], ['W' * 20], TimeoutError('request timed out'),
])
def test_invalid_or_unfitting_rewrite_uses_original_with_ellipsis(drawing_spy, monkeypatch, response):
    rewrite = Mock(side_effect=response) if isinstance(response, Exception) else Mock(return_value=response)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-01', [{'title': LONG_TITLE}], []))
    assert drawing_spy[3].startswith('字节 Seed')
    assert drawing_spy[-2].endswith('…')
    assert drawing_spy[-1] == '语音与音频'
    rewrite.assert_called_once()


def test_over_prompt_budget_is_accepted_when_pixel_width_fits(drawing_spy, monkeypatch, capsys):
    candidate = ['语音模型新增分轨功能']
    rewrite = Mock(return_value=candidate)
    monkeypatch.setattr(h, '_rewrite_cover_title', rewrite)
    assert_png(h.generate_headline_cover('2026-12-01', [{'title': LONG_TITLE}], []))
    assert drawing_spy[3:-1] == candidate
    assert 'over_prompt_budget line=1 units=20 target=18' in capsys.readouterr().out
    rewrite.assert_called_once()


def test_cover_request_reuses_config_and_limits_output(monkeypatch):
    import json
    import utils

    config = {'translation': {
        'api_key_env': 'COVER_TEST_FAKE_KEY',
        'base_url': 'https://example.test/v1',
        'model': 'configured-model',
        'timeout_seconds': 60,
    }}
    monkeypatch.setattr(utils, 'load_config', Mock(return_value=config))
    monkeypatch.setenv('COVER_TEST_FAKE_KEY', 'fake-test-value')
    result = {'choices': [{'message': {'content': '{"lines":["模型发布","支持分轨"]}'}}]}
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
    assert '最多 18 单位' in payload['messages'][0]['content']
    assert '返回前逐行核对' in payload['messages'][0]['content']
    assert json.loads(payload['messages'][1]['content']) == {'title': '标题', 'summary': '摘要'}
    assert utils.load_config.call_args.args[0].name == 'papers_config.yaml'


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


def test_fit_and_split_contracts():
    draw = SimpleNamespace(textlength=lambda value, font:len(value) * 10)
    assert h._fit(draw, 'abc', None, 30) == 'abc'
    shortened = h._fit(draw, 'abcdefghijk', None, 50)
    assert shortened.endswith('…') and len(shortened) * 10 <= 50
    assert h._split(draw, 'short', None, 50) == ['short']
    assert h._split(draw, 'hello world', None, 70) == ['hello', 'world']
    assert h._split(draw, 'abcdefghij', None, 50) == ['abcde', 'fghij']
    assert h._split(draw, '中文排版', None, 20) == ['中文', '排版']


def test_color_blending_endpoints():
    assert h.hexes('#142847') == (20, 40, 71)
    assert h.blend('#000000','#FFFFFF',0) == (0,0,0)
    assert h.blend('#000000','#FFFFFF',1) == (255,255,255)


@pytest.mark.parametrize('paper', [False, True])
def test_summary_language_and_category_normalization(monkeypatch, paper):
    classify = Mock(return_value='other')
    monkeypatch.setattr(h, '_topic', classify)
    if paper:
        h.generate_headline_cover('2026-11-30', [], [{'title':'English', 'title_zh':'中文标题', 'summary':'English summary', 'summary_zh':'中文摘要'}])
        classify.assert_called_once_with('中文标题', '中文摘要', '')
    else:
        h.generate_headline_cover('2026-11-30', [{'title':'模型标题', 'description':'备用摘要', 'category':'ai-models'}], [])
        classify.assert_called_once_with('模型标题', '备用摘要', '模型发布/更新')
