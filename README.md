# IELTS 离线学习诊断工具（Trainer-001）

这是一个**偏 EXE 交付**的本地工具原型，用于构建“可训练、可复盘、可统计、可生成任务”的剑桥雅思题库系统（Cambridge 5-20）。

## 设计选择
- 文件打开方式：优先 EXE（而非本地网页）。
- 核心原则：第一性原理、费曼教学法、遗忘曲线、苏格拉底法。
- 数据驱动：知识点可量化、知识结构网可追踪、错题可排程复习。

## 系统分层
1. Exam Database（真题库）
2. Training System（训练系统）
3. Knowledge Base（知识库）
4. Error System（错题系统）
5. Output Library（表达素材库）
6. AI Prompt System（AI训练指令）

当前版本聚焦在离线 MVP：
- SQLite 数据库建模。
- 今日训练任务生成。
- 错题日志 + 遗忘曲线复习。
- 知识点量化展示 + 知识结构网关系。

## 本地运行
```bash
python3 main.py
```

## 打包 EXE（Windows）
```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name IELTSTrainer main.py
```

生成文件：`dist/IELTSTrainer.exe`

## 数据字段（核心）
- Question_ID
- Exam / Test / Section / Skill
- Question_Type / Topic / Difficulty
- Question / Answer / Explanation
- Keywords / Paraphrase / Vocabulary
- Error_Type / Reason / Correct_Thinking / Review_Date

## 每日流程
1. 随机抽题 + 到期错题优先
2. AI/规则解析训练动作
3. 记录错误类型与原因
4. 自动安排下一次复习
5. 循环迭代（建议 30 天）
