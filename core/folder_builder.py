# -*- coding: utf-8 -*-
"""任务目录创建"""
from pathlib import Path
from datetime import datetime
import re


def _slug(text: str, n=30) -> str:
    text = re.sub(r"[\\/:*?\"<>|]", "", text).strip()
    text = re.sub(r"\s+", "_", text)
    return text[:n] or "task"


def create_task_structure(project_name, task_title, task_type, priority, stages):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    title = _slug(task_title)
    base = Path("项目文档") / f"{task_type}_{priority}_{project_name}_{title}_{ts}"
    base.mkdir(parents=True, exist_ok=True)

    for s in stages:
        flag = "并行" if s["parallel"] else "串行"
        warn = "⚠️用户手动" if s.get("deploy") else ""
        sdir = base / f"{s['id']}_{s['name']}_{flag}{s['agents']}A{warn}"
        sdir.mkdir(exist_ok=True)

    (base / "用户反馈.md").write_text(
        f"# 用户反馈\n\n> 项目: {project_name}\n> 任务: {task_title}\n> 类型: {task_type} / 优先级: {priority}\n\n## 反馈记录\n- [ ] \n",
        encoding="utf-8")
    (base / "总文档.md").write_text(
        f"# 总文档\n\n## 任务\n- 项目: {project_name}\n- 标题: {task_title}\n- 类型: {task_type}\n- 优先级: {priority}\n- 时间: {ts}\n\n## 阶段\n" +
        "\n".join([f"- {s['id']} {s['name']} · {'并行' if s['parallel'] else '串行'} · {s['agents']} Agent" for s in stages]),
        encoding="utf-8")
    (base / "执行日志.md").write_text("# 执行日志\n", encoding="utf-8")
    (base / "最终报告.md").write_text(
        "# 最终报告\n\n> 由 T5 完成后由协调 Agent 自动填充\n\n## 【本轮完成】\n## 【改动文件】\n## 【图谱变更】\n## 【验证状态】\n## 【部署提示】\n## 【下一轮】\n",
        encoding="utf-8")
    return base
