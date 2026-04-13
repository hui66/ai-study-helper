"""AI Study Helper — 主入口

输入文章网址 → 抓取正文 → 生成单选题 → 终端答题 → 批改显示得分
"""

from config import check_config
from scraper import fetch_article
from quiz_generator import generate_quiz
from quiz_player import play_quiz


def main():
    """程序主流程。"""
    print("=== AI Study Helper ===\n")

    # 第 0 步：检查配置
    if not check_config():
        return

    # 第 1 步：获取文章网址
    url = input("请输入文章网址: ").strip()
    if not url:
        print("[错误] 网址不能为空")
        return

    # 第 2 步：抓取文章正文
    article_text = fetch_article(url)

    # 第 3 步：调用大模型生成题目
    questions = generate_quiz(article_text)

    # 第 4 步：终端答题 + 批改
    play_quiz(questions)

    print("\n感谢使用 AI Study Helper！")


if __name__ == "__main__":
    main()
