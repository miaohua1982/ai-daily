# ======================================================================
# 【测试新增标识｜2026-11-30｜日报封面流程】
# 文件：test/test_headline_cover_flow.py
# 原因：验证 cover_style / WECHAT_COVER_STYLE、异常回退及上传所用字节。
# 只模拟上传和草稿创建，不执行真实发布；不改动生产脚本。
# ======================================================================
"""Headline/classic 的配置优先级、兼容回退与发布集成。"""
import importlib
from unittest.mock import Mock
import pytest


@pytest.fixture
def daily(monkeypatch):
    module = importlib.import_module('generate_wechat')
    monkeypatch.setattr(module, '_config', dict(module._config))
    return module


@pytest.mark.parametrize('config_style,env_style,expected', [
    ('headline', None, 'headline'),
    ('classic', None, 'classic'),
    ('headline', 'classic', 'classic'),
    ('classic', ' HEADLINE ', 'headline'),
    ('headline', 'unknown', 'classic'),
    (None, None, 'classic'),
    ('headline', '', 'headline'),
])
def test_style_precedence_and_reversible_switch(monkeypatch, daily, config_style, env_style, expected, capsys):
    headline_module = importlib.import_module('src.wechat.headline_cover')
    if config_style is None:
        daily._config.pop('cover_style', None)
    else:
        daily._config['cover_style'] = config_style
    if env_style is not None:
        monkeypatch.setenv('WECHAT_COVER_STYLE', env_style)
    headline = Mock(return_value=b'headline-png')
    classic = Mock(return_value=b'classic-png')
    monkeypatch.setattr(headline_module, 'generate_headline_cover', headline)
    monkeypatch.setattr(daily, 'generate_cover', classic)
    news, papers = [{'title':'新闻'}], [{'title':'论文'}]
    assert daily._generate_daily_cover('2026-11-30', news, papers) == (b'headline-png' if expected=='headline' else b'classic-png')
    if expected=='headline':
        headline.assert_called_once_with('2026-11-30', news, papers)
        classic.assert_not_called()
    else:
        classic.assert_called_once_with('2026-11-30', 1, 1)
        headline.assert_not_called()
    if env_style=='unknown':
        assert 'Unknown daily cover style' in capsys.readouterr().err


@pytest.mark.parametrize('exception', [ValueError('no title'), OSError('font failure'), ImportError('missing dependency')])
def test_headline_errors_use_classic(monkeypatch, daily, exception, capsys):
    headline_module = importlib.import_module('src.wechat.headline_cover')
    daily._config['cover_style'] = 'headline'
    monkeypatch.setattr(headline_module, 'generate_headline_cover', Mock(side_effect=exception))
    classic = Mock(return_value=b'classic')
    monkeypatch.setattr(daily, 'generate_cover', classic)
    assert daily._generate_daily_cover('2026-11-30', [], []) == b'classic'
    classic.assert_called_once_with('2026-11-30', 0, 0)
    assert 'using classic cover' in capsys.readouterr().err


def test_classic_failure_is_not_silently_successful(monkeypatch, daily):
    daily._config['cover_style'] = 'classic'
    monkeypatch.setattr(daily, 'generate_cover', Mock(side_effect=OSError('no fonts')))
    with pytest.raises(OSError, match='no fonts'):
        daily._generate_daily_cover('2026-11-30', [], [])


def test_publish_uploads_selected_cover(monkeypatch, daily):
    monkeypatch.setattr(daily, 'APPID', 'fake')
    monkeypatch.setattr(daily, 'APPSECRET', 'fake')
    monkeypatch.setattr(daily, 'get_access_token', Mock(return_value='fake-token'))
    select = Mock(return_value=b'selected-headline-cover')
    monkeypatch.setattr(daily, '_generate_daily_cover', select)
    upload = Mock(return_value='fake-media')
    monkeypatch.setattr(daily, 'upload_image', upload)
    draft = Mock(return_value=True)
    monkeypatch.setattr(daily, 'create_draft', draft)
    news, papers = [{'title':'news'}], [{'title':'paper'}]
    assert daily.publish_to_wechat(news, papers, '2026-11-30', '<p>content</p>') == 0
    select.assert_called_once_with('2026-11-30', news, papers)
    upload.assert_called_once_with(daily.WECHAT_BASE, 'fake-token', b'selected-headline-cover')
    assert draft.call_args.args[2] == 'fake-media'


def test_local_mode_never_generates_or_uploads_cover(monkeypatch, daily):
    monkeypatch.setattr(daily, 'is_local_only', lambda:True)
    monkeypatch.setattr(daily, 'build_local_artifacts', Mock(return_value=([{'title':'news'}], [], '2026-11-30', 'html')))
    cover = Mock(); upload = Mock(); publish = Mock()
    monkeypatch.setattr(daily, '_generate_daily_cover', cover)
    monkeypatch.setattr(daily, 'upload_image', upload)
    monkeypatch.setattr(daily, 'publish_to_wechat', publish)
    assert daily.main() == 0
    cover.assert_not_called(); upload.assert_not_called(); publish.assert_not_called()


def test_real_empty_headline_input_falls_back(monkeypatch, daily, capsys):
    daily._config['cover_style'] = 'headline'
    classic = Mock(return_value=b'classic-no-content')
    monkeypatch.setattr(daily, 'generate_cover', classic)
    assert daily._generate_daily_cover('2026-11-30', [], []) == b'classic-no-content'
    classic.assert_called_once_with('2026-11-30', 0, 0)
    assert 'ValueError' in capsys.readouterr().err


# 【统一封面发布回归｜2026-12-08】周报传完整论文列表，不再调用旧数量封面。
def test_weekly_uploads_shared_topic_cover(monkeypatch):
    weekly = importlib.import_module('generate_wechat_papers_weekly')
    monkeypatch.setattr(weekly, 'APPID', 'fake')
    monkeypatch.setattr(weekly, 'APPSECRET', 'fake')
    monkeypatch.setattr(weekly, 'get_access_token', Mock(return_value='fake-token'))
    cover = Mock(return_value=b'weekly-topic-cover')
    monkeypatch.setattr(weekly, 'generate_headline_cover', cover)
    upload = Mock(return_value='fake-media')
    monkeypatch.setattr(weekly, 'upload_image', upload)
    monkeypatch.setattr(weekly, 'create_draft', Mock(return_value=True))
    papers = [{'title_zh': '第一篇'}, {'title_zh': '第二篇'}]
    assert weekly.publish_to_wechat(papers, '2026-12-08', '<p>正文</p>') == 0
    cover.assert_called_once_with('2026-12-08', [], papers, edition='weekly')
    upload.assert_called_once_with(weekly.WECHAT_BASE, 'fake-token', b'weekly-topic-cover')


def test_weekly_local_only_still_skips_cover_and_upload(monkeypatch):
    weekly = importlib.import_module('generate_wechat_papers_weekly')
    monkeypatch.setattr(weekly, 'is_local_only', lambda: True)
    monkeypatch.setattr(weekly, 'build_local_artifacts', Mock(return_value=([{'title_zh': '论文'}], '2026-12-08', 'html')))
    cover, upload = Mock(), Mock()
    monkeypatch.setattr(weekly, 'generate_headline_cover', cover)
    monkeypatch.setattr(weekly, 'upload_image', upload)
    assert weekly.main() == 0
    cover.assert_not_called()
    upload.assert_not_called()
