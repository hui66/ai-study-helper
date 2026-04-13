"""API 路由：文章摘要（SSE） + 生成题目 + 提交答案批改。"""

import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from backend.schemas import (
    SummarizeRequest,
    GenerateQuizRequest,
    GenerateQuizResponse,
    QuizQuestion,
    SubmitQuizRequest,
    SubmitQuizResponse,
    QuestionResult,
)
from scraper import fetch_article
from summarizer import summarize_article
from quiz_generator import generate_quiz

router = APIRouter(prefix="/api")


def _sse(data: dict) -> str:
    """格式化为 SSE 消息。"""
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/summarize")
def api_summarize(req: SummarizeRequest):
    """根据文章 URL 抓取内容并生成学习摘要（SSE 流式返回）。"""
    url = req.url.strip()
    if not url:
        raise HTTPException(status_code=400, detail="URL 不能为空")

    def event_stream():
        # 抓取网页
        try:
            article_text = fetch_article(url)
        except SystemExit:
            yield _sse({"step": "error", "message": "无法抓取该网址的内容，请检查 URL 是否正确"})
            return

        yield _sse({"step": "fetched", "message": "网页抓取成功"})

        # 逐步生成摘要
        try:
            for event in summarize_article(article_text):
                # 将 article_text 和 url 注入最终的 done 事件
                if event.get("step") == "done":
                    event["article_text"] = article_text
                    event["url"] = url
                yield _sse(event)
        except SystemExit:
            yield _sse({"step": "error", "message": "大模型生成摘要失败，请稍后重试"})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/generate-quiz", response_model=GenerateQuizResponse)
def api_generate_quiz(req: GenerateQuizRequest):
    """根据文章内容生成 10 道单选题。"""
    if not req.article_text.strip():
        raise HTTPException(status_code=400, detail="文章内容不能为空")

    try:
        questions = generate_quiz(req.article_text)
    except SystemExit:
        raise HTTPException(status_code=500, detail="大模型生成题目失败，请稍后重试")

    return GenerateQuizResponse(
        questions=[QuizQuestion(**q) for q in questions]
    )


@router.post("/submit-quiz", response_model=SubmitQuizResponse)
def api_submit_quiz(req: SubmitQuizRequest):
    """提交用户答案，批改并返回结果。"""
    questions = req.questions
    answers = req.answers

    if len(answers) != len(questions):
        raise HTTPException(status_code=400, detail="答案数量与题目数量不匹配")

    results = []
    score = 0

    for i, (q, user_answer) in enumerate(zip(questions, answers), 1):
        correct_answer = q.answer.upper()
        is_correct = user_answer.upper() == correct_answer
        if is_correct:
            score += 1
        results.append(
            QuestionResult(
                index=i,
                question=q.question,
                your_answer=user_answer.upper(),
                correct_answer=correct_answer,
                is_correct=is_correct,
            )
        )

    return SubmitQuizResponse(score=score, total=len(questions), results=results)
