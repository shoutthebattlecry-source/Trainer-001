from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from .db import get_connection, init_db, seed_data
from .engine import generate_daily_tasks, log_error


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("IELTS 离线学习诊断工具（EXE版）")
        self.geometry("1000x680")

        self.conn = get_connection()
        init_db(self.conn)
        seed_data(self.conn)

        self._build_layout()
        self.refresh_tasks()
        self.refresh_knowledge()

    def _build_layout(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)

        self.tab_tasks = ttk.Frame(notebook)
        self.tab_errors = ttk.Frame(notebook)
        self.tab_knowledge = ttk.Frame(notebook)

        notebook.add(self.tab_tasks, text="今日训练")
        notebook.add(self.tab_errors, text="错题复盘")
        notebook.add(self.tab_knowledge, text="知识结构网")

        self.task_text = tk.Text(self.tab_tasks, height=28)
        self.task_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        ttk.Button(self.tab_tasks, text="生成今日任务", command=self.refresh_tasks).pack(pady=6)

        form = ttk.Frame(self.tab_errors)
        form.pack(fill=tk.X, padx=12, pady=12)

        self.qid_var = tk.StringVar()
        self.error_var = tk.StringVar(value="Keyword Miss")
        self.reason_var = tk.StringVar()
        self.correct_var = tk.StringVar()
        self.level_var = tk.IntVar(value=2)

        fields = [
            ("Question_ID", self.qid_var),
            ("错误原因", self.reason_var),
            ("正确思路", self.correct_var),
        ]
        for label, var in fields:
            ttk.Label(form, text=label).pack(anchor=tk.W)
            ttk.Entry(form, textvariable=var).pack(fill=tk.X, pady=4)

        ttk.Label(form, text="错误类型").pack(anchor=tk.W)
        ttk.Combobox(
            form,
            textvariable=self.error_var,
            values=["Keyword Miss", "Paraphrase Fail", "Grammar", "Vocabulary", "Logic"],
            state="readonly",
        ).pack(fill=tk.X, pady=4)

        ttk.Label(form, text="复习强度(1/2/3/4 => 1/3/7/14天)").pack(anchor=tk.W)
        ttk.Spinbox(form, from_=1, to=4, textvariable=self.level_var).pack(fill=tk.X, pady=4)

        ttk.Button(form, text="写入错题系统", command=self.save_error).pack(pady=8)

        self.error_hint = ttk.Label(
            form,
            text="原则：先解释为什么错，再给下一次如何做（费曼+苏格拉底）。",
        )
        self.error_hint.pack(anchor=tk.W)

        self.knowledge_text = tk.Text(self.tab_knowledge, height=30)
        self.knowledge_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        ttk.Button(self.tab_knowledge, text="刷新知识网", command=self.refresh_knowledge).pack(pady=6)

    def refresh_tasks(self) -> None:
        tasks = generate_daily_tasks(self.conn)
        self.task_text.delete("1.0", tk.END)
        self.task_text.insert(
            tk.END,
            "训练策略：第一性原理 + 费曼教学法 + 遗忘曲线 + 苏格拉底法\n\n",
        )
        for i, task in enumerate(tasks, start=1):
            self.task_text.insert(
                tk.END,
                f"[{i}] {task.question_id} | {task.skill} | Topic={task.topic} | D{task.difficulty}\n"
                f"题目: {task.prompt}\n"
                f"训练指令: {task.principle}\n\n",
            )

    def refresh_knowledge(self) -> None:
        rows = self.conn.execute(
            "SELECT id, name, skill, quant_target, current_score, description FROM knowledge_points ORDER BY skill"
        ).fetchall()
        edges = self.conn.execute(
            """
            SELECT ks.name AS source, kt.name AS target, relation
            FROM knowledge_edges e
            JOIN knowledge_points ks ON e.source_id = ks.id
            JOIN knowledge_points kt ON e.target_id = kt.id
            """
        ).fetchall()

        self.knowledge_text.delete("1.0", tk.END)
        self.knowledge_text.insert(tk.END, "可量化知识点（目标/当前）：\n")
        for row in rows:
            self.knowledge_text.insert(
                tk.END,
                f"- {row['name']} ({row['skill']}) -> {row['current_score']}/{row['quant_target']} | {row['description']}\n",
            )

        self.knowledge_text.insert(tk.END, "\n知识结构网关系：\n")
        for edge in edges:
            self.knowledge_text.insert(
                tk.END,
                f"{edge['source']} --[{edge['relation']}]--> {edge['target']}\n",
            )

    def save_error(self) -> None:
        if not self.qid_var.get().strip():
            messagebox.showwarning("提示", "请填写 Question_ID")
            return

        log_error(
            self.conn,
            question_id=self.qid_var.get().strip(),
            error_type=self.error_var.get(),
            reason=self.reason_var.get().strip() or "未填写",
            correct_thinking=self.correct_var.get().strip() or "未填写",
            level=self.level_var.get(),
        )
        messagebox.showinfo("完成", "错题已写入，系统将按遗忘曲线安排复习。")


if __name__ == "__main__":
    app = App()
    app.mainloop()
