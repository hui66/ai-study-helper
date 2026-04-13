"""终端答题模块：逐题展示、用户作答、批改并显示得分。"""


def play_quiz(questions: list[dict]) -> int:
    """在终端中让用户逐题作答，最后批改并显示得分。

    Args:
        questions: 题目列表，每项包含 question / options / answer

    Returns:
        正确题数（整数）
    """
    total = len(questions)
    correct_count = 0
    # 记录每道题的作答结果，最后统一展示
    results = []

    print("\n" + "=" * 50)
    print(f"  共 {total} 道单选题，请输入 A/B/C/D 作答")
    print("=" * 50)

    for i, q in enumerate(questions, 1):
        print(f"\n第 {i} 题: {q['question']}")
        for opt in q["options"]:
            print(f"  {opt}")

        # 循环等待用户输入合法选项
        while True:
            answer = input("你的答案: ").strip().upper()
            if answer in ("A", "B", "C", "D"):
                break
            print("  请输入 A、B、C 或 D")

        # 判断对错
        correct_answer = q["answer"].upper()
        is_correct = (answer == correct_answer)
        if is_correct:
            correct_count += 1
            print("  ✓ 正确！")
        else:
            print(f"  ✗ 错误！正确答案是 {correct_answer}")

        results.append({
            "index": i,
            "question": q["question"],
            "your_answer": answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
        })

    # 最终汇总
    print("\n" + "=" * 50)
    print("  答题结束，汇总如下")
    print("=" * 50)

    for r in results:
        mark = "✓" if r["is_correct"] else "✗"
        line = f"  {mark} 第 {r['index']} 题: 你的答案 {r['your_answer']}"
        if not r["is_correct"]:
            line += f"，正确答案 {r['correct_answer']}"
        print(line)

    score = correct_count
    print(f"\n  得分: {score}/{total}")
    print("=" * 50)

    return score
