"""Pydantic 数据模型：API 请求/响应的数据结构。"""

from pydantic import BaseModel


# --- 摘要相关 ---

class SummarizeRequest(BaseModel):
    """文章摘要请求。"""
    url: str


# --- 出题相关 ---

class GenerateQuizRequest(BaseModel):
    """生成题目请求（基于已获取的文章内容）。"""
    article_text: str


class QuizQuestion(BaseModel):
    """单道题目。"""
    question: str
    options: list[str]
    answer: str


class GenerateQuizResponse(BaseModel):
    """生成题目响应。"""
    questions: list[QuizQuestion]


# --- 答题相关 ---

class SubmitQuizRequest(BaseModel):
    """提交答案请求。"""
    questions: list[QuizQuestion]
    answers: list[str]


class QuestionResult(BaseModel):
    """单题批改结果。"""
    index: int
    question: str
    your_answer: str
    correct_answer: str
    is_correct: bool


class SubmitQuizResponse(BaseModel):
    """提交答案响应。"""
    score: int
    total: int
    results: list[QuestionResult]
