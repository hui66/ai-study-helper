"""文章摘要模块：分段提取知识点，合并生成结构化摘要。"""

from openai import OpenAI
from config import MILM_API_KEY, MILM_API_BASE_URL, MILM_MODEL_NAME


def _get_client():
    """创建 OpenAI 客户端。"""
    return OpenAI(api_key=MILM_API_KEY, base_url=MILM_API_BASE_URL)


def _split_text(text: str, chunk_size: int = 2000) -> list[str]:
    """将文本按 chunk_size 分段，尽量在换行处断开。

    Args:
        text: 原始文本
        chunk_size: 每段目标字数

    Returns:
        分段列表
    """
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    lines = text.split("\n")
    current = ""

    for line in lines:
        # 如果当前段加上新行超过限制，且当前段不为空，先保存
        if len(current) + len(line) + 1 > chunk_size and current:
            chunks.append(current.strip())
            current = line
        else:
            current = current + "\n" + line if current else line

    if current.strip():
        chunks.append(current.strip())

    return chunks


def _extract_key_points(client: OpenAI, chunk: str, chunk_index: int, total: int) -> str:
    """从单个文本段中提取关键知识点。

    Args:
        client: OpenAI 客户端
        chunk: 文本段内容
        chunk_index: 当前段序号（从1开始）
        total: 总段数

    Returns:
        该段的关键知识点文本
    """
    prompt = f"""请从以下文章片段中提取关键知识点（这是第 {chunk_index}/{total} 段）。

要求：
- 用简洁的要点列出核心信息
- 保留重要的事实、数据、概念、结论
- 不要遗漏关键细节

文章片段：
{chunk}"""

    response = client.chat.completions.create(
        model=MILM_MODEL_NAME,
        messages=[
            {"role": "system", "content": "你是一个知识提炼助手，擅长从文章中提取关键信息。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


def _generate_summary(client: OpenAI, all_key_points: str) -> str:
    """将所有知识点合并生成最终的结构化摘要。

    Args:
        client: OpenAI 客户端
        all_key_points: 所有段落提取的知识点汇总

    Returns:
        结构化摘要文本
    """
    prompt = f"""以下是文章各片段的知识要点汇总，请整合生成一份结构化的文章摘要。

要求：
- 按以下格式输出：
  1. 文章主题：一句话概括文章核心主题
  2. 关键知识点：分条列出文章的重要知识点（6-10条）
  3. 核心结论：总结文章的主要结论或观点
- 内容精炼，便于学习理解
- 去除重复信息，合并相似要点

知识要点汇总：
{all_key_points}"""

    response = client.chat.completions.create(
        model=MILM_MODEL_NAME,
        messages=[
            {"role": "system", "content": "你是一个学习助手，擅长将知识要点整理成易于学习的结构化摘要。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


def _is_english(text: str) -> bool:
    """判断文本是否主要为英文。

    通过统计 ASCII 字母字符占比来判断，超过 60% 认为是英文。
    """
    sample = text[:2000]
    ascii_letters = sum(1 for c in sample if c.isascii() and c.isalpha())
    total_alpha = sum(1 for c in sample if c.isalpha())
    if total_alpha == 0:
        return False
    return ascii_letters / total_alpha > 0.6


def _translate_chunk(client: OpenAI, chunk: str) -> str:
    """翻译单个英文段落为中文。

    Args:
        client: OpenAI 客户端
        chunk: 英文段落

    Returns:
        中文翻译
    """
    prompt = f"""请将以下英文段落逐句忠实翻译为中文。

要求：
- 严格忠实于原文，不增不删不改
- 保留原文的段落结构和顺序
- 专业术语保留英文并在括号中给出中文
- 不要添加任何总结、评价或解释

英文段落：
{chunk}"""

    response = client.chat.completions.create(
        model=MILM_MODEL_NAME,
        messages=[
            {"role": "system", "content": "你是一个专业的英中翻译助手。你的任务是忠实翻译，不做任何总结或改写。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    return response.choices[0].message.content


def summarize_article(article_text: str):
    """对文章进行分段摘要，生成结构化的学习摘要（generator 模式）。

    使用 Map-Reduce 策略，每一步 yield 进度事件：
    1. 将文章按 ~2000 字分段
    2. 对每段调用大模型提取关键知识点
    3. 将所有知识点合并，生成最终的结构化摘要
    4. 如果是英文原文，额外生成逐段忠实翻译

    Args:
        article_text: 文章完整正文

    Yields:
        dict: 进度事件，格式为 {"step": str, "message": str, ...}
        最后一个事件 step="done"，包含 summary 和 translation
    """
    client = _get_client()

    # 第1步：分段
    chunks = _split_text(article_text)
    n = len(chunks)
    yield {"step": "splitting", "message": f"文章已分为 {n} 段，开始提取知识点..."}

    # 第2步：逐段提取知识点
    key_points_list = []
    for i, chunk in enumerate(chunks, 1):
        points = _extract_key_points(client, chunk, i, n)
        key_points_list.append(f"--- 第 {i} 段知识点 ---\n{points}")
        yield {"step": "extracting", "message": f"已提取第 {i}/{n} 段知识点", "progress": i, "total": n}

    all_key_points = "\n\n".join(key_points_list)

    # 第3步：合并生成最终摘要
    yield {"step": "summarizing", "message": "正在整合生成最终摘要..."}
    summary = _generate_summary(client, all_key_points)

    # 第4步：如果是英文原文，生成逐段忠实翻译
    translation = ""
    if _is_english(article_text):
        trans_chunks = _split_text(article_text, chunk_size=2000)
        m = len(trans_chunks)
        for i, chunk in enumerate(trans_chunks, 1):
            translated = _translate_chunk(client, chunk)
            translation += translated + "\n\n"
            yield {"step": "translating", "message": f"已翻译第 {i}/{m} 段", "progress": i, "total": m}

    yield {
        "step": "done",
        "message": "完成",
        "summary": summary,
        "translation": translation.strip(),
    }
