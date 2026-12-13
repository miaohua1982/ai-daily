"""
wechat - 微信公众号草稿发布辅助模块。

  - constants:  封面图常量（尺寸、字体路径）
  - fetcher:    内容获取（复用 generate_daily / generate_papers 的 fetch + dedup）
  - headline_cover: 日报和论文周报共用的主题封面
  - api:        微信 API 客户端（HTTP + access_token + 上传 + 草稿）
"""

from .fetcher import fetch_news, fetch_papers
# 【统一封面｜2026-12-13】包级入口只导出接收新闻和论文内容的新版生成器。
from .headline_cover import generate_headline_cover
from .api import (
    wechat_get,
    wechat_post,
    get_access_token,
    upload_image,
    create_draft,
)

__all__ = [
    # fetcher
    "fetch_news", "fetch_papers",
    # headline_cover
    "generate_headline_cover",
    # api
    "wechat_get", "wechat_post",
    "get_access_token", "upload_image", "create_draft",
]
