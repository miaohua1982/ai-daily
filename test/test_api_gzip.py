# ======================================================================
# 【同步适配测试标识｜2026-11-30｜AIHOT gzip】
# 文件：test/test_api_gzip.py
# 原因：同步代码新增 gzip 响应处理，旧测试 Response 也需提供 headers。
# HTTP 全部模拟，不请求真实接口，不写生成页面。
# ======================================================================
import gzip
import importlib
import json
from unittest.mock import Mock
import pytest
u=importlib.import_module('utils.utils')

@pytest.mark.parametrize('host,encoded', [('aihot.news',True),('aihot.news',False),('example.org',False)])
def test_api_accept_encoding_and_response_decoding(monkeypatch,response,host,encoded):
    body=json.dumps({'items':[{'title':'中文数据'}]}).encode()
    content=gzip.compress(body) if encoded else body
    headers={'Content-Encoding':' GZip '} if encoded else {}
    opener=Mock();opener.open.return_value=response(content,headers=headers)
    monkeypatch.setattr(u.urllib.request,'build_opener',Mock(return_value=opener))
    assert u.api_get('/api/v1/items',f'https://{host}',1)=={'items':[{'title':'中文数据'}]}
    sent={key.lower():value for key,value in opener.open.call_args.args[0].header_items()}
    assert sent.get('accept-encoding')==('gzip' if host=='aihot.news' else None)

@pytest.mark.parametrize('recover',[False,True])
def test_broken_gzip_retries(monkeypatch,response,recover):
    opener=Mock()
    opener.open.side_effect=[response(b'not gzip',headers={'Content-Encoding':'gzip'}),response({'ok':True}) if recover else response(b'bad',headers={'Content-Encoding':'gzip'})]
    monkeypatch.setattr(u.urllib.request,'build_opener',Mock(return_value=opener))
    assert u.api_get('/api/v1/items','https://aihot.news',2)==({'ok':True} if recover else None)
    assert opener.open.call_count==2
