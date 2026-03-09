from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

DB_PATH = Path("ielts_trainer.db")


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id TEXT UNIQUE NOT NULL,
            exam TEXT NOT NULL,
            test_no INTEGER NOT NULL,
            section TEXT NOT NULL,
            skill TEXT NOT NULL,
            question_type TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty INTEGER NOT NULL,
            prompt TEXT NOT NULL,
            answer TEXT,
            explanation TEXT,
            keywords TEXT,
            paraphrase TEXT,
            vocabulary TEXT
        );

        CREATE TABLE IF NOT EXISTS knowledge_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            skill TEXT NOT NULL,
            quant_target INTEGER NOT NULL,
            current_score REAL NOT NULL DEFAULT 0,
            description TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS knowledge_edges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id INTEGER NOT NULL,
            target_id INTEGER NOT NULL,
            relation TEXT NOT NULL,
            FOREIGN KEY(source_id) REFERENCES knowledge_points(id) ON DELETE CASCADE,
            FOREIGN KEY(target_id) REFERENCES knowledge_points(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS error_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id TEXT NOT NULL,
            error_type TEXT NOT NULL,
            reason TEXT NOT NULL,
            correct_thinking TEXT NOT NULL,
            next_review_date TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            study_date TEXT NOT NULL,
            principle TEXT NOT NULL,
            summary TEXT NOT NULL,
            score_delta REAL NOT NULL
        );
        """
    )
    conn.commit()


def seed_data(conn: sqlite3.Connection) -> None:
    question_count = conn.execute("SELECT COUNT(*) AS c FROM questions").fetchone()["c"]
    if question_count == 0:
        seed_questions = [
            (
                "C05-T1-L-S1-Q01",
                "Cambridge_05",
                1,
                "Section_1",
                "Listening",
                "Form Completion",
                "Education",
                2,
                "Student registration details",
                "John Carter",
                "定位姓名拼写+数字",
                "name, number, registration",
                "enrolment details",
                "registration, candidate, enrol",
            ),
            (
                "C12-T3-R-P2-Q14",
                "Cambridge_12",
                3,
                "Passage_2",
                "Reading",
                "True/False/Not Given",
                "Technology",
                4,
                "AI adoption in workplaces",
                "NOT GIVEN",
                "判断信息是否被明确陈述",
                "adoption, productivity, concern",
                "integration of automation",
                "automation, efficiency, ethics",
            ),
            (
                "C18-T2-W-T2-Q01",
                "Cambridge_18",
                2,
                "Task_2",
                "Writing",
                "Opinion Essay",
                "Environment",
                5,
                "Some people think climate education should be mandatory in schools.",
                "Agree/Disagree",
                "双边论证并给出立场",
                "climate literacy, curriculum",
                "environmental awareness course",
                "sustainable, policy, emissions",
            ),
            (
                "C20-T1-S-P3-Q02",
                "Cambridge_20",
                1,
                "Part_3",
                "Speaking",
                "Discussion",
                "Society",
                3,
                "How can cities improve public health?",
                "open",
                "因果链+举例",
                "public health, city planning",
                "urban wellbeing",
                "infrastructure, preventative, accessible",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO questions (
                question_id, exam, test_no, section, skill, question_type, topic,
                difficulty, prompt, answer, explanation, keywords, paraphrase, vocabulary
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            seed_questions,
        )

    kp_count = conn.execute("SELECT COUNT(*) AS c FROM knowledge_points").fetchone()["c"]
    if kp_count == 0:
        points = [
            ("同义替换识别", "Listening", 120, 42, "识别录音与题干的paraphrase映射"),
            ("信息定位", "Reading", 150, 55, "在文章中快速定位题目证据"),
            ("论证结构", "Writing", 80, 28, "观点-论据-例子-回扣结构"),
            ("追问展开", "Speaking", 90, 31, "Part3中抽象问题的分层回答"),
        ]
        conn.executemany(
            """
            INSERT INTO knowledge_points (name, skill, quant_target, current_score, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            points,
        )
        edge_rows: Iterable[tuple[int, int, str]] = [(1, 2, "supports"), (2, 3, "feeds"), (3, 4, "transfers")]
        conn.executemany(
            "INSERT INTO knowledge_edges (source_id, target_id, relation) VALUES (?, ?, ?)",
            edge_rows,
        )

    conn.commit()
