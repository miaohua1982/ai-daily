"""【统一封面回归｜2026-12-13】验证两种刊物使用同一入口，绘制失败时禁止上传。"""
import importlib
from unittest.mock import Mock

import pytest


@pytest.fixture
def daily():
    return importlib.import_module("generate_wechat")


def test_shared_cover_entrypoint(daily):
    from src.wechat import generate_headline_cover
    weekly = importlib.import_module("generate_wechat_papers_weekly")
    assert daily.generate_headline_cover is weekly.generate_headline_cover is generate_headline_cover


@pytest.mark.parametrize("weekly", [False, True])
@pytest.mark.parametrize("failure", [None, OSError("font failure"), RuntimeError("render failure")])
def test_cover_failure_stops_publication(monkeypatch, weekly, failure):
    publisher = importlib.import_module("generate_wechat_papers_weekly" if weekly else "generate_wechat")
    monkeypatch.setattr(publisher, "APPID", "fake")
    monkeypatch.setattr(publisher, "APPSECRET", "fake")
    monkeypatch.setattr(publisher, "get_access_token", Mock(return_value="fake-token"))
    upload, draft = Mock(), Mock()
    monkeypatch.setattr(publisher, "upload_image", upload)
    monkeypatch.setattr(publisher, "create_draft", draft)

    # 无可用标题时走真实校验；其余情况模拟新版连简化绘制也无法完成。
    if failure is not None:
        monkeypatch.setattr(publisher, "generate_headline_cover", Mock(side_effect=failure))
    papers = [{"title": "https://example.org"}] if failure is None else [{"title": "论文"}]
    args = (papers,) if weekly else ([], papers)
    with pytest.raises(ValueError if failure is None else type(failure)):
        publisher.publish_to_wechat(*args, "2026-12-13", "<p>正文</p>")
    upload.assert_not_called()
    draft.assert_not_called()


def test_publish_uploads_selected_cover(monkeypatch, daily):
    monkeypatch.setattr(daily, 'APPID', 'fake')
    monkeypatch.setattr(daily, 'APPSECRET', 'fake')
    monkeypatch.setattr(daily, 'get_access_token', Mock(return_value='fake-token'))
    select = Mock(return_value=b'selected-headline-cover')
    monkeypatch.setattr(daily, 'generate_headline_cover', select)
    upload = Mock(return_value='fake-media')
    monkeypatch.setattr(daily, 'upload_image', upload)
    draft = Mock(return_value=True)
    monkeypatch.setattr(daily, 'create_draft', draft)
    news, papers = [{'title':'news'}], [{'title':'paper'}]
    assert daily.publish_to_wechat(news, papers, '2026-11-30', '<p>content</p>') == 0
    select.assert_called_once_with('2026-11-30', news, papers, edition='daily')
    upload.assert_called_once_with(daily.WECHAT_BASE, 'fake-token', b'selected-headline-cover')
    assert draft.call_args.args[2] == 'fake-media'


def test_local_mode_never_generates_or_uploads_cover(monkeypatch, daily):
    monkeypatch.setattr(daily, 'is_local_only', lambda:True)
    monkeypatch.setattr(daily, 'build_local_artifacts', Mock(return_value=([{'title':'news'}], [], '2026-11-30', 'html')))
    cover = Mock(); upload = Mock(); publish = Mock()
    monkeypatch.setattr(daily, 'generate_headline_cover', cover)
    monkeypatch.setattr(daily, 'upload_image', upload)
    monkeypatch.setattr(daily, 'publish_to_wechat', publish)
    assert daily.main() == 0
    cover.assert_not_called(); upload.assert_not_called(); publish.assert_not_called()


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
