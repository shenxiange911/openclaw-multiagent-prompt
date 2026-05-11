# -*- coding: utf-8 -*-
"""
OpenClaw MultiAgent Prompt Skill - Entry
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from core.project_detector import detect_project
from core.task_classifier import detect_task_type, detect_priority
from core.memory_manager import load_or_init_memory, save_memory
from core.stage_planner import plan_stages
from core.folder_builder import create_task_structure
from core.agent_dispatcher import dispatch_agents
from core.prompt_builder import build_master_prompt


BANNER = r"""
╔══════════════════════════════════════════════════════════╗
║      OpenClaw MultiAgent Prompt Generator   v2.0         ║
║  自动识别项目 · 自动拆阶段 · 自动派发多 Agent · 自动回写  ║
╚══════════════════════════════════════════════════════════╝
"""


def run(user_input: str, project_path: str = "."):
    print(BANNER)
    project_path = Path(project_path).resolve()

    # 1. 识别项目
    project = detect_project(user_input, project_path)
    print(f"[1/6] 项目识别: {project['name']}  类型={project['type']}")

    # 2. 加载/初始化项目画像
    memory = load_or_init_memory(project, project_path)
    print(f"[2/6] 项目画像: {memory['template']}  并行上限={memory['max_parallel_agents']}")

    # 3. 任务类型 + 优先级
    task_type = detect_task_type(user_input)
    priority = detect_priority(user_input)
    print(f"[3/6] 任务类型: {task_type}  优先级={priority}")

    # 4. 阶段规划
    stages = plan_stages(task_type, memory)
    print(f"[4/6] 阶段规划: 共 {len(stages)} 阶段")

    # 5. 创建任务目录
    task_dir = create_task_structure(
        project_name=project['name'],
        task_title=user_input,
        task_type=task_type,
        priority=priority,
        stages=stages,
    )
    print(f"[5/6] 任务目录: {task_dir}")

    # 6. 生成 Master + 各 Agent Prompt
    master = build_master_prompt(project, memory, task_type, priority, user_input, stages)
    (task_dir / "MASTER_PROMPT.md").write_text(master, encoding="utf-8")
    dispatch_agents(task_dir, project, memory, task_type, priority, user_input, stages)

    save_memory(project, memory)
    print(f"[6/6] 完成 ✅")
    print()

    # 输出所有生成的 Prompt 文件路径和内容
    print("═" * 60)
    print("  📄 生成的 Prompt 文件")
    print("═" * 60)
    prompt_files = sorted(task_dir.rglob("*.md"))
    agent_prompts = [f for f in prompt_files if "Agent_" in f.name and "Prompt" in f.name]
    print(f"\n📁 任务目录: {task_dir.resolve()}")
    print(f"📋 Master Prompt: {(task_dir / 'MASTER_PROMPT.md').resolve()}")
    print(f"🤖 Agent Prompts ({len(agent_prompts)} 个):")
    for f in agent_prompts:
        rel = f.relative_to(task_dir)
        print(f"   → {rel}")

    # 逐个输出 Agent Prompt 内容
    print()
    for f in agent_prompts:
        rel = f.relative_to(task_dir)
        print("─" * 60)
        print(f"📎 {rel}")
        print("─" * 60)
        print(f.read_text(encoding="utf-8"))
        print()

    return task_dir


def _extract_path_from_input(text: str) -> str | None:
    """从用户输入中提取项目路径（支持 Linux/Windows 绝对路径）"""
    import re
    m = re.search(r'(?:项目路径[：:]\s*|path[：:]\s*)([/\\A-Za-z][^\s,，;；]+)', text)
    if m:
        return m.group(1).rstrip('，。,.')
    # 尝试匹配独立的绝对路径
    m = re.search(r'(/(?:home|mnt|opt|usr|var|tmp)[/\w._-]+)', text)
    if m:
        return m.group(1)
    return None


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="OpenClaw MultiAgent Prompt Generator")
    parser.add_argument("task", nargs="*", help="任务描述")
    parser.add_argument("--path", "-p", default=None, help="项目路径（不指定则从输入中提取）")
    args = parser.parse_args()

    text = " ".join(args.task) if args.task else input("请输入任务描述: ").strip()
    if not text:
        print("空输入,退出")
        sys.exit(1)

    # 优先用 --path，其次从输入中提取，最后用当前目录
    project_path = args.path or _extract_path_from_input(text) or "."
    run(text, project_path=project_path)
