# ======================================================================
# 【S1 安全回归测试｜2026-12-04】验证 URL 校验、HTML 属性及文本转义。
# 原因：外部 URL 不能跳出 href，页面标题和栏目不能注入 HTML。
# 仅离线解析生成字符串，不请求网络、不生成页面产物；S2/S3 不在本测试范围。
# ======================================================================
from html.parser import HTMLParser
import pytest
from src.wechat import renderer as w


class ParsedHTML(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.texts = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.texts.append(data)


BAD_URLS = [
    '', None, 42, 'example.org/p', '/relative', '//example.org',
    'javascript:alert(1)', 'data:text/html,<script>alert(1)</script>',
    'https://example.org/" onmouseover="alert(1)',
    "https://example.org/'", 'https://example.org/<script>',
    'https://example.org/\\evil', 'https://example.org/\nonclick=x',
    'https://example.org/\r', 'https://example.org/\t',
    'https://example.org/\x00', 'https://example.org/\x7f',
    'https://example.org/\x85', 'https://example.org/a b',
    'https://example.org/%0aevil', 'https://example.org/%1F',
    'https://example.org/%7F', 'https:///missing',
    'https://user:password@example.org/', 'https://@example.org/',
    'https://example.org:wrong/', 'https://example.org:65536/',
    'https://example.org:0/', 'https://example.org:/',
    'https://[::1]evil/', 'https://example.org../',
    'https://' + '.'.join(['a'*63]*4) + '/', 'https://\ud800/',
    'https://[broken/', 'https://999.999.999.999/',
    'https://bad_host/', 'https://-bad.example/',
    'https://example..org/', 'https://'+('a'*64)+'.org/',
]


@pytest.mark.parametrize('url', BAD_URLS)
def test_invalid_urls_render_plain_titles(url):
    assert w._safe_http_url(url) == ''
    item = {'title': '安全标题', 'url': url, 'summary': '安全摘要'}
    for html in (
        w._wechat_build_news_item(1, item),
        w._wechat_build_paper_item(1, item, link_button=True),
    ):
        parsed = ParsedHTML(html)
        assert not any(tag == 'a' for tag, attrs in parsed.tags)
        assert '安全标题' in ''.join(parsed.texts)
        assert not any(key.lower().startswith('on') for tag, attrs in parsed.tags for key in attrs)


@pytest.mark.parametrize('url', [
    'https://example.org/p?a=1&b=2', 'http://example.org:8080/path#part',
    'HTTPS://EXAMPLE.ORG/p', 'https://例子.中国/论文',
    'https://[2001:db8::1]:443/p', 'http://127.0.0.1/p',
    'https://example.org./p', 'https://example.org/?q=&quot;onmouseover=alert(1)',
    'https://example.org/a%20b', 'https://example.org/?q=%22text%22',
])
def test_valid_urls_survive_attribute_encoding(url):
    assert w._safe_http_url(url) == url
    item = {'title': '正常标题', 'url': url, 'sourceUrl': url}
    for html, count in (
        (w._wechat_build_news_item(1, item), 1),
        (w._wechat_build_paper_item(1, item, link_button=True), 2),
    ):
        parsed = ParsedHTML(html)
        links = [attrs for tag, attrs in parsed.tags if tag == 'a']
        assert len(links) == count
        assert all(attrs['href'] == url for attrs in links)
        assert all(attrs['rel'] == 'noopener noreferrer' for attrs in links)
        if '&' in url:
            assert '&amp;' in html


def test_text_fields_and_document_title_cannot_create_tags():
    payload = '</title><script>alert(1)</script><img src=x onerror=alert(1)>'
    fragment = w.render_wechat_html(
        [{'title': payload, 'summary': payload, 'sourceName': payload, 'category': payload}],
        [{'title_zh': payload, 'summary_zh': payload, 'source': payload}],
        payload, 'https://example.org/?a=1&b=2',
        main_title=payload, papers_label=payload, paper_link_button=True,
    )
    parsed = ParsedHTML(w.wrap_wechat_html_doc(fragment, payload, payload))
    assert not any(tag in ('script', 'img') for tag, attrs in parsed.tags)
    assert sum(tag == 'title' for tag, attrs in parsed.tags) == 1
    assert payload in ''.join(parsed.texts)
    # 内部生成的合法 HTML 结构仍然存在，不能把整个正文转义。
    assert any(tag == 'section' for tag, attrs in parsed.tags)
    assert any(attrs.get('href') == 'https://example.org/?a=1&b=2' for tag, attrs in parsed.tags)


@pytest.mark.parametrize('url', BAD_URLS)
def test_invalid_footer_url_has_no_anchor(url):
    parsed = ParsedHTML(w.render_wechat_html([], [], '2026-12-04', url))
    assert not any(tag == 'a' for tag, attrs in parsed.tags)
    assert 'ai-daily' in ''.join(parsed.texts)


def test_markdown_output_remains_unchanged_by_s1():
    html = w._wechat_md_news_item(1, {'title': '原有行为', 'url': 'example.org/p'})
    assert '[原有行为](https://example.org/p)' in html


# 【点击回归｜2026-12-04】正文链接按下和松开时，卡片不能改变位置或宽度。
def test_card_interaction_keeps_link_geometry_stable():
    html = w.render_wechat_html([], [], '2026-12-04', 'https://example.org')
    css = html.split('<style>', 1)[1].split('</style>', 1)[0]
    for selector in ('.ai-card:hover', '.ai-card:active'):
        declarations = css.split(selector + '{', 1)[1].split('}', 1)[0]
        properties = {part.split(':', 1)[0] for part in declarations.split(';') if part}
        assert properties == {'box-shadow'}
