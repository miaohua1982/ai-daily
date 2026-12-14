# ======================================================================
# 【白盒测试修改标识｜2026-10-18｜新增】
# 文件：test/test_utils.py
# 修改内容及原因：覆盖配置解析、Embedding、语义去重、HTTP 重试、日期与模拟 Git 分支。
# 范围：仅测试/测试配置；不修改生产逻辑，不执行真实外部发布。
# ======================================================================
"""配置、HTTP 重试、语义去重、日期及 Git 分支；所有外部结果显式模拟。"""
import builtins
import importlib
import io
import json
from unittest.mock import Mock
from urllib.error import HTTPError
import pytest
u = importlib.import_module('utils.utils')

def test_dotenv(tmp_path, monkeypatch):
    p=tmp_path/'env'
    assert u.load_dot_env(p)=={}
    p.write_text('# comment\n\n KEY = "value"\nS=\'quoted\'\nbadline\n')
    assert u.load_dot_env(p)=={'KEY':'value','S':'quoted'}
    monkeypatch.setattr(u,'_dot_env_cache',None)
    loader=Mock(return_value={'ONLY':'fake'})
    monkeypatch.setattr(u,'load_dot_env',loader)
    assert u.get_dot_env()==u.get_dot_env()=={'ONLY':'fake'}
    loader.assert_called_once()

@pytest.mark.parametrize('text,value',[('',None),('"a:b"','a:b'),("'x'",'x'),('true',True),('False',False),('null',None),('12',12),('1.25',1.25),('word','word')])
def test_scalars(text,value): assert u._parse_scalar(text)==value

@pytest.mark.parametrize('text,value', [('"a:b": value',('"a:b"','value')),('key: "a:b"',('key','"a:b"')),('bare',('bare',''))])
def test_split(text,value): assert u._split_key_value(text)==value

def test_config_loaders(tmp_path,monkeypatch):
    p=tmp_path/'c.yaml'
    assert u.load_config(p)=={}
    p.write_text('a: 1\n')
    assert u.load_config(p)=={'a':1}
    p.write_text('')
    assert u.load_config(p)=={}
    p.write_text('a: [\n')
    assert u.load_config(p)=={}
    p.write_text('a: true\n')
    original=builtins.__import__
    def missing(name,*a,**kw):
        if name=='yaml': raise ImportError('simulate no PyYAML')
        return original(name,*a,**kw)
    monkeypatch.setattr(builtins,'__import__',missing)
    assert u.load_config(p)=={'a':True}

@pytest.mark.parametrize('text,expected',[
    ('# comment\n\n',{}),
    ('root:\n  list:\n    - a\n    - b\nflag: false\n',{'root':{'list':['a','b']},'flag':False}),
    ('items:\n  - name: one\n    count: 2\n    child:\n      flag: true\n  - name: two\n    body: |\n      hello\n      world\n',{'items':[{'name':'one','count':2,'child':{'flag':True}},{'name':'two','body':'hello\nworld'}]}),
    ('message: |\n  first\n  second\nempty:\n',{'message':'first\nsecond','empty':None}),
])
def test_minimal_yaml(tmp_path,text,expected):
    p=tmp_path/'minimal.yaml';p.write_text(text)
    assert u._load_yaml_minimal(p)==expected

@pytest.mark.parametrize('errors',[False,True])
def test_embeddings(monkeypatch,response,errors):
    assert u.get_embeddings([],'k','https://example.org','m')==[]
    opener=Mock()
    opener.open.side_effect=RuntimeError('offline') if errors else [response({'data':[{'embedding':[1,0]}]}),response({'data':[{'embedding':[0,1]}]})]
    monkeypatch.setattr(u.urllib.request,'build_opener',Mock(return_value=opener))
    result=u.get_embeddings(['a','b'],'fake','https://example.org','m',1)
    assert result is None if errors else result==[[1,0],[0,1]]
    assert json.loads(opener.open.call_args_list[0].args[0].data)['input']==['a']

def test_similarity_and_semantic(monkeypatch):
    assert u.cosine_similarity([1,0],[1,0])==1
    assert u.cosine_similarity([0,0],[1,0])==0
    assert u.semantic_dedup([],0.75,'k','u','m')==[]
    items=[{'title':str(i)} for i in range(4)]
    for embeddings,expected in [(None,items),([[1,0]],items),([[1,0],[1,0],[1,0],[0,1]],[items[0],items[3]]),([[1,0],[0,1],[-1,0],[0,-1]],items)]:
        monkeypatch.setattr(u,'get_embeddings',Mock(return_value=embeddings))
        assert u.semantic_dedup(items,0.75,'k','u','m')==expected

@pytest.mark.parametrize('enabled,key,shrink',[(False,False,False),(True,False,False),(True,True,False),(True,True,True)])
def test_dedup(monkeypatch,enabled,key,shrink):
    a={'title':'a','url':'https://x/a#one'}; b={'title':'b','sourceUrl':'https://x/a#two'}; c={'title':'c','mobileUrl':'https://x/c'}
    items=[a,b,c,{}]
    if key: monkeypatch.setenv('EMBEDDING_API_KEY','fake')
    sem=Mock(side_effect=lambda values,*args: values[:1] if shrink else values)
    monkeypatch.setattr(u,'semantic_dedup',sem)
    result=u.dedup_data(items,{'semantic_dedup':{'enabled':enabled,'base_url':'https://example.org'}})
    assert result==([a] if shrink else [a,c,{}])
    assert sem.call_count==int(enabled and key)

def test_dates_escape_write(tmp_path):
    assert u.get_now_date_str('2026-10-18')=='2026-10-18'
    assert len(u.get_now_date_str())==10
    recent={'publishedAt':'2026-10-17T00:00:00Z'}
    data=[recent,{'publishedAt':'2025-01-01T00:00:00Z'},{},{'publishedAt':'bad'}]
    assert u.filter_by_date(data,'2026-10-18',5)==[recent]
    assert u.filter_by_date(data,'2026-10-18',0) is data
    assert u.esc_html('<a&>')=='&lt;a&amp;&gt;'
    assert u.esc_attr('"&')=='&quot;&amp;'
    u.write_files('content','2026-10-18',tmp_path/'index.html',tmp_path/'archive')
    assert (tmp_path/'index.html').read_text()==(tmp_path/'archive/2026-10-18.html').read_text()=='content'

@pytest.mark.parametrize('mode',['success','http','error','retry'])
def test_api_get(monkeypatch,response,mode):
    error=HTTPError('https://example.org',503,'unavailable',{},io.BytesIO(b'failed')) if mode=='http' else TimeoutError('timeout')
    opener=Mock();opener.open.side_effect=[response({'ok':True})] if mode=='success' else [error,response({'ok':True})] if mode=='retry' else [error,error]
    monkeypatch.setattr(u.urllib.request,'build_opener',Mock(return_value=opener))
    assert u.api_get('/path','https://example.org',2)==({'ok':True} if mode in ('success','retry') else None)

# 【防误提交回归｜2026-12-14】全部模拟 Git，不触碰开发者仓库，也不连接远端。
@pytest.fixture
def auto_git(monkeypatch, tmp_path):
    """为每个测试准备独立的生成文件和模拟 Git 环境。

    参数
        monkeypatch
            pytest 提供的临时替换工具，用于设置环境变量、替换 subprocess.run。
        tmp_path
            当前用例独享的临时目录，模拟项目根目录并存放测试用的 HTML 文件。

    返回值
        (files, calls, replies) 三元组。files 是主页面和归档的相对路径列表，
        calls 按顺序记录执行的命令，replies 将模拟操作映射到（退出码，标准输出）。
        用例可修改 replies 来模拟分支不符、提交失败等情形。
    """
    import subprocess

    monkeypatch.setenv("AI_DAILY_AUTO_COMMIT", "1")
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    files = ["daily_news.html", "archive/news/2026-10-18.html"]
    for name in files:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("news")
    replies = {
        "branch": (0, "main\n"),
        "rev-parse": (0, "base\n"),
        "ls-remote": (0, "base\trefs/heads/main\n"),
        "rev-list": (0, "new base\n"),
        "diff": (0, ""),
        "diff-output": (1, ""),
    }
    calls = []

    def run(cmd, *, cwd, capture_output, text, check):
        """模拟 subprocess.run，记录命令并返回预设的 Git 执行结果。

        参数
            cmd
                完整命令列表，如 ["git", "diff", "--cached", "--quiet"]。
                带路径分隔符 "--" 的 diff 使用 diff-output 对应的模拟结果。
            cwd
                命令的工作目录，必须等于当前用例的 tmp_path。
            capture_output
                是否捕获标准输出和标准错误，本测试要求为 True。
            text
                是否以字符串返回命令输出，本测试要求为 True。
            check
                为 True 时，模拟命令返回非零退出码会抛出 subprocess.CalledProcessError。

        返回值
            模拟的 subprocess.CompletedProcess。未配置的命令默认成功且输出为空。
        """
        assert cwd == tmp_path and capture_output and text
        calls.append(cmd)
        key = "diff-output" if cmd[1] == "diff" and "--" in cmd else cmd[1]
        rc, out = replies.get(key, (0, ""))
        result = subprocess.CompletedProcess(cmd, rc, out, "")
        if check:
            result.check_returncode()
        return result

    monkeypatch.setattr(u.subprocess, "run", run)
    return files, calls, replies


@pytest.mark.parametrize("enabled,actions", [(None, False), ("0", False), ("1", True)])
def test_git_is_opt_in_and_skipped_in_actions(auto_git, tmp_path, monkeypatch, enabled, actions):
    """验证本地未开启自动提交或处于 GitHub Actions 时不会运行 Git。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
        monkeypatch  临时修改本用例的环境变量。
        enabled  AI_DAILY_AUTO_COMMIT 的取值，None 表示未设置。
        actions  为 True 时模拟 GitHub Actions 环境。
    """
    files, calls, _ = auto_git
    if enabled is None:
        monkeypatch.delenv("AI_DAILY_AUTO_COMMIT")
    else:
        monkeypatch.setenv("AI_DAILY_AUTO_COMMIT", enabled)
    if actions:
        monkeypatch.setenv("GITHUB_ACTIONS", "true")
    u.git_commit("2026-10-18", files, "test", tmp_path)
    assert not calls


@pytest.mark.parametrize("key,reply", [
    ("branch", (0, "feature\n")), ("branch", (0, "")),
    ("diff", (1, "")), ("ls-remote", (0, "other\trefs/heads/main\n")),
    ("diff-output", (0, "")),
])
def test_git_skips_unsafe_or_unchanged_state(auto_git, tmp_path, key, reply):
    """验证分支、暂存区或远端状态不合要求，以及生成文件无变化时均跳过提交。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
        key  要覆盖的 Git 操作，diff 检查整个暂存区，diff-output 只检查生成文件。
        reply  为该操作指定的（退出码，标准输出）。
    """
    files, calls, replies = auto_git
    replies[key] = reply
    u.git_commit("2026-10-18", files, "test", tmp_path)
    assert all(cmd[1] not in ("commit", "push") for cmd in calls)
    assert any(cmd[1] == "add" for cmd in calls) == (key == "diff-output")


@pytest.mark.parametrize("key", ["diff", "ls-remote", "add", "diff-output", "commit", "push"])
def test_git_error_stops_immediately(auto_git, tmp_path, key):
    """验证 Git 命令报错后不再执行后续步骤。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
        key  模拟返回退出码 128 的 Git 操作。
    """
    files, calls, replies = auto_git
    replies[key] = (128, "")
    with pytest.raises(u.subprocess.CalledProcessError):
        u.git_commit("2026-10-18", files, "test", tmp_path)
    assert calls[-1][1] == key.split("-output")[0]
    assert not any(cmd[1] == "push" for cmd in calls[:-1])


@pytest.mark.parametrize("files", [
    [], ["utils/utils.py", "archive/news/2026-10-18.html"],
    ["daily_news.html", "archive/news/"], ["daily_news.html", "archive/news/*.html"],
    ["daily_news.html", "archive/news/2026-10-19.html"], ["daily_news.html", "../other"],
    ["daily_news.html", "archive/news/2026-10-18.html", "extra.py"],
])
def test_git_rejects_paths_outside_generated_pair(auto_git, tmp_path, files):
    """验证文件列表不符合生成规则时，在调用 Git 前拒绝提交。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
        files  待校验的异常路径列表，如额外的源码文件或日期不匹配的归档。
    """
    with pytest.raises(ValueError):
        u.git_commit("2026-10-18", files, "test", tmp_path)
    assert not auto_git[1]


@pytest.mark.parametrize("kind", ["missing", "link"])
def test_git_requires_real_output_files(auto_git, tmp_path, kind):
    """验证主页面必须是已生成的普通文件。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
        kind  missing 表示文件缺失，link 表示文件是符号链接。
    """
    files, calls, _ = auto_git
    other = ["papers.html", "archive/papers/2026-10-18.html"]
    if kind == "link":
        (tmp_path / other[0]).symlink_to(tmp_path / files[0])
    with pytest.raises(ValueError, match="Expected a generated file: papers.html"):
        u.git_commit("2026-10-18", other, "test", tmp_path)
    assert not calls


def test_git_unexpected_parent_prevents_push(auto_git, tmp_path):
    """模拟父提交意外变化，验证程序阻止推送。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
    """
    files, calls, replies = auto_git
    replies["rev-list"] = (0, "new unrelated\n")
    with pytest.raises(RuntimeError, match="push cancelled"):
        u.git_commit("2026-10-18", files, "test", tmp_path)
    assert not any(cmd[1] == "push" for cmd in calls)


@pytest.mark.parametrize("page,section,date", [
    ("daily_news.html", "news", "2026-10-18"),
    ("papers.html", "papers", "2026-10-18"),
    ("trending.html", "trending", "2026-10-18-13"),
])
def test_git_only_commits_generated_pair(auto_git, tmp_path, page, section, date):
    """验证三条生成管线只提交指定文件，并按新提交号推送。

    参数
        auto_git  提供测试文件路径、Git 调用记录和模拟响应的夹具。
        tmp_path  模拟项目根目录的临时路径。
        page  主页面文件名，如 daily_news.html。
        section  archive 下的子目录名，如 news。
        date  归档文件名使用的日期字符串，趋势雷达额外包含小时。
    """
    _, calls, _ = auto_git
    files = [page, f"archive/{section}/{date}.html"]
    for name in files:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("generated")
    u.git_commit(date, files, "test", tmp_path)
    assert calls[-5:] == [
        ["git", "add", "-f", "--", *files],
        ["git", "diff", "--cached", "--quiet", "--", *files],
        ["git", "commit", "--only", "-m", f"chore: update test {date}", "--", *files],
        ["git", "rev-list", "--parents", "-n", "1", "HEAD"],
        ["git", "push", "origin", "new:refs/heads/main"],
    ]


def test_minimal_yaml_empty_nested_mapping(tmp_path):
    p=tmp_path/'empty-child.yaml'
    p.write_text('outer:\n  empty:\nend: value\n')
    assert u._load_yaml_minimal(p)=={'outer':{'empty':None},'end':'value'}
