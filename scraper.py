"""网页正文抓取模块：输入网址，返回文章纯文本。"""

import requests
from bs4 import BeautifulSoup


def fetch_article(url: str) -> str:
    """抓取指定网址的文章正文。

    流程：
    1. 发送 HTTP GET 请求获取网页 HTML
    2. 用 BeautifulSoup 解析 HTML
    3. 优先提取 <article> 标签内容，其次提取所有 <p> 段落
    4. 清洗文本：去除多余空白行

    Args:
        url: 文章的网址

    Returns:
        文章正文的纯文本字符串

    Raises:
        SystemExit: 网络请求失败时提示并退出
    """
    print(f"[抓取] 正在获取: {url}")

    # 1. 发送请求
    try:
        response = requests.get(url, timeout=15, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0.0.0 Safari/537.36"
        })
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"[错误] 无法访问该网址: {e}")
        raise SystemExit(1)

    # 2. 解析 HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # 3. 提取正文
    # 优先尝试 <article> 标签（语义化标签，通常包裹正文）
    article_tag = soup.find("article")
    if article_tag:
        text = article_tag.get_text(separator="\n", strip=True)
    else:
        # 没有 <article> 时，提取所有 <p> 段落
        paragraphs = soup.find_all("p")
        text = "\n".join(p.get_text(strip=True) for p in paragraphs)

    if not text.strip():
        print("[错误] 未能从该网页提取到正文内容")
        raise SystemExit(1)

    # 4. 清洗：将连续空行合并为单个换行
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if line:
            cleaned_lines.append(line)

    cleaned_text = "\n".join(cleaned_lines)

    # 保留最多 50000 字，极端情况下防止内存溢出
    if len(cleaned_text) > 50000:
        cleaned_text = cleaned_text[:50000] + "\n...(已截断)"

    print(f"[抓取] 成功获取 {len(cleaned_text)} 字的正文")
    return cleaned_text
