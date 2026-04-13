"""题目生成模块：调用小米大模型，根据文章内容生成 10 道单选题。"""

import json
from openai import OpenAI
from config import MILM_API_KEY, MILM_API_BASE_URL, MILM_MODEL_NAME


def generate_quiz(text: str) -> list[dict]:
    """根据文章内容生成 10 道单选题。

    调用小米大模型（OpenAI 兼容格式），发送文章内容和 prompt，
    让模型生成 10 道 4 选项单选题，返回结构化的题目列表。

    Args:
        text: 文章正文

    Returns:
        题目列表，每项格式：
        {
            "question": "题目描述",
            "options": ["A. xxx", "B. xxx", "C. xxx", "D. xxx"],
            "answer": "A"
        }
    """
    # 创建 OpenAI 客户端（指向小米 API 地址）
    client = OpenAI(
        api_key=MILM_API_KEY,
        base_url=MILM_API_BASE_URL,
    )

    # 发送给模型的 prompt
    prompt = f"""请根据以下文章内容，生成 10 道单选题。

要求：
- 每道题有 4 个选项（A、B、C、D）
- 只有 1 个正确答案
- 题目应覆盖文章的关键信息点
- 必须严格按照下面的 JSON 格式输出，不要输出任何其他内容

JSON 格式：
```json
[
  {{
    "question": "题目描述",
    "options": ["A. 选项内容", "B. 选项内容", "C. 选项内容", "D. 选项内容"],
    "answer": "A"
  }}
]
```

文章内容：
{text}"""

    print(f"[生成] 正在调用小米大模型生成题目（模型: {MILM_MODEL_NAME}）...")

    try:
        response = client.chat.completions.create(
            model=MILM_MODEL_NAME,
            messages=[
                {"role": "system", "content": "你是一个出题助手，根据给定文章生成单选题。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
        )
    except Exception as e:
        print(f"[错误] 调用大模型失败: {e}")
        raise SystemExit(1)

    # 获取模型回复的文本
    reply = response.choices[0].message.content
    print(f"[生成] 模型回复已收到，正在解析题目...")

    # 解析 JSON：先尝试提取 ```json ... ``` 代码块中的内容
    try:
        if "```json" in reply:
            json_str = reply.split("```json")[1].split("```")[0].strip()
        elif "```" in reply:
            json_str = reply.split("```")[1].split("```")[0].strip()
        else:
            # 直接尝试解析整个回复
            json_str = reply.strip()

        questions = json.loads(json_str)
    except (json.JSONDecodeError, IndexError) as e:
        print(f"[错误] 无法解析模型返回的题目数据: {e}")
        print(f"模型原始回复:\n{reply}")
        raise SystemExit(1)

    # 基本校验
    if not isinstance(questions, list) or len(questions) == 0:
        print("[错误] 模型未返回有效的题目列表")
        raise SystemExit(1)

    print(f"[生成] 成功生成 {len(questions)} 道题目")
    return questions
