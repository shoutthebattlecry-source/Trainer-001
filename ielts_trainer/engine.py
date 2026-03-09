from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
import sqlite3
from typing import Sequence


@dataclass
class TrainingTask:
    question_id: str
    skill: str
    topic: str
    difficulty: int
    prompt: str
    principle: str


PRINCIPLES = {
    "first_principles": "第一性原理：拆到最小可训练动作（关键词、定位、结构、表达）。",
    "feynman": "费曼教学法：要求用户用30秒复述题目逻辑与解题理由。",
    "forgetting_curve": "遗忘曲线：对错题按1/3/7/14天复现。",
    "socratic": "苏格拉底法：用连续追问逼近薄弱认知。",
}


def generate_daily_tasks(conn: sqlite3.Connection, limit: int = 6) -> Sequence[TrainingTask]:
    due = conn.execute(
        """
        SELECT q.question_id, q.skill, q.topic, q.difficulty, q.prompt
        FROM error_logs e
        JOIN questions q ON q.question_id = e.question_id
        WHERE date(e.next_review_date) <= date('now')
        ORDER BY e.next_review_date ASC
        LIMIT ?
        """,
        (limit // 2,),
    ).fetchall()

    fresh = conn.execute(
        """
        SELECT question_id, skill, topic, difficulty, prompt
        FROM questions
        ORDER BY difficulty DESC, RANDOM()
        LIMIT ?
        """,
        (max(limit - len(due), 0),),
    ).fetchall()

    rows = list(due) + list(fresh)
    principles = ["first_principles", "feynman", "forgetting_curve", "socratic"]
    tasks: list[TrainingTask] = []
    for i, row in enumerate(rows):
        key = principles[i % len(principles)]
        tasks.append(
            TrainingTask(
                question_id=row["question_id"],
                skill=row["skill"],
                topic=row["topic"],
                difficulty=row["difficulty"],
                prompt=row["prompt"],
                principle=PRINCIPLES[key],
            )
        )
    return tasks


def log_error(
    conn: sqlite3.Connection,
    question_id: str,
    error_type: str,
    reason: str,
    correct_thinking: str,
    level: int,
) -> None:
    intervals = {1: 1, 2: 3, 3: 7, 4: 14}
    days = intervals.get(level, 3)
    next_day = (date.today() + timedelta(days=days)).isoformat()
    conn.execute(
        """
        INSERT INTO error_logs (question_id, error_type, reason, correct_thinking, next_review_date)
        VALUES (?, ?, ?, ?, ?)
        """,
        (question_id, error_type, reason, correct_thinking, next_day),
    )
    conn.commit()
