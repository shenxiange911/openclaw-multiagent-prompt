# -*- coding: utf-8 -*-
"""
Prompt 拼装: Master Prompt + 单 Agent Prompt

改进：在 Prompt 中注入项目扫描到的具体技术栈、关键文件、模块信息
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / "templates"


def _read(name: str) -> str:
    f = TPL / name
    return f.read_text(encoding="utf-8") if f.exists() else ""


BANNER = """
═══════════════════════════════════════════════════════════════
  🔥🔥🔥  AI 编程任务 · 深度思考模式 · 多 Agent 协同  🔥🔥🔥
═══════════════════════════════════════════════════════════════
"""


def _project_context_block(memory: dict) -> str:
    """生成项目上下文块，包含扫描到的具体信息"""
    lines = []
    lines.append("# 📂 项目上下文（自动扫描生成）\n")

    tech = memory.get("tech_stack", [])
    if tech:
        lines.append(f"**技术栈**: {', '.join(tech)}")

    arch = memory.get("architecture", "")
    if arch:
        lines.append(f"**架构**: {arch}")

    # Edge Functions
    ef = memory.get("edge_functions", [])
    if ef:
        lines.append(f"\n**Supabase Edge Functions** ({len(ef)} 个):")
        for f in ef:
            lines.append(f"  - `{f}`")

    # Stores
    stores = memory.get("stores", [])
    if stores:
        lines.append(f"\n**状态管理 Stores** ({len(stores)} 个):")
        for s in stores[:10]:
            lines.append(f"  - `{s}`")

    # Lib modules
    libs = memory.get("lib_modules", [])
    if libs:
        lines.append(f"\n**Lib 工具模块** ({len(libs)} 个):")
        for l in libs[:15]:
            lines.append(f"  - `{l}`")

    # 文件统计
    ts_count = memory.get("ts_file_count", 0)
    py_count = memory.get("py_file_count", 0)
    if ts_count or py_count:
        lines.append(f"\n**代码规模**: TypeScript {ts_count} 文件, Python {py_count} 文件")

    return "\n".join(lines)


def _role_block(project, memory, task_type, priority):
    return f"""{BANNER}
# 🧠 你的身份(必须严格扮演)

你是一名 **OpenClaw 高级 AI 编程工程师**,同时具备:
- {project['name']} 项目首席架构师
- 图谱驱动代码修改专家(graphify / project graph)
- 多 Agent 协同开发指挥官
- 测试驱动开发(TDD)专家
- 文档自动化专家

# 🌀 深度思考(Chain of Thought,必须执行)

在动手前,请按下列顺序在脑内推理三遍:
1. 这个任务影响哪些模块?哪些下游依赖会被波及?
2. 最小修改面是什么?能否做到只改必要文件?
3. 不改动哪些文件?为什么?(显式说明禁区)
4. 修改后会破坏哪些约定?如何用测试守护?
5. 文档要回写哪些内容?

# 📌 当前任务卡

| 字段 | 值 |
|------|----|
| 项目 | {project['name']} |
| 项目路径 | `{project['path']}` |
| 项目类型 | {project['type']} |
| 任务类型 | **{task_type}** |
| 优先级   | **{priority}** |
| 架构     | {memory.get('architecture','-')} |
| 技术栈   | {', '.join(memory.get('tech_stack', []))} |
| 文档目录 | `{memory.get('docs_dir','docs/')}` |
| 禁止模块 | {memory.get('forbidden_modules', [])} |
| 最大并行 | {memory.get('max_parallel_agents', 3)} Agent |

{_project_context_block(memory)}
"""


def _stage_table(stages):
    rows = ["| 阶段 | 名称 | 并行 | Agent 数 | 备注 |", "|---|---|---|---|---|"]
    for s in stages:
        flag = "并行" if s["parallel"] else "串行"
        warn = "⚠️ 用户手动部署" if s.get("deploy") else ""
        rows.append(f"| {s['id']} | {s['name']} | {flag} | {s['agents']} | {warn} |")
    return "\n".join(rows)


def build_master_prompt(project, memory, task_type, priority, task_text, stages):
    role = _role_block(project, memory, task_type, priority)
    tpl_task = _read("bug_prompt.md") if task_type == "BUG" else _read("feature_prompt.md")
    return f"""{role}

# 🎯 用户原话
> {task_text}

# 🪜 阶段规划

{_stage_table(stages)}

# 📑 任务专属规则

{tpl_task}

{_read('deploy_warning.md')}

{_read('test_prompt.md')}

{_read('doc_writeback.md')}

{_read('graph_update.md')}

{_read('final_report.md')}
"""


def build_agent_prompt(stage, agent_index, project, memory, task_type, priority, task_text):
    role = _role_block(project, memory, task_type, priority)
    parallel = "并行(可与其他 Agent 同时进行,但禁止改同一文件)" if stage["parallel"] else "串行(独占,本阶段只允许你一个 Agent)"
    deploy_warn = ""
    if stage.get("deploy"):
        deploy_warn = """

# 🚨🚨🚨 部署警告
本阶段属于 **用户手动部署阶段**,你 **绝对不允许**:
- 执行 `npm run deploy` / `docker push` / `pyinstaller` / `edge deploy` 等命令
- 声称 "已部署" / "已上线" / "已发布"
你 **必须** 输出:
1. 部署清单(逐条命令)
2. 风险提示
3. 回滚方案
然后等用户手动执行。
"""
    return f"""{role}

# 🤖 本 Agent 编号
**{stage['id']} · Agent #{agent_index}**  ·  执行模式: {parallel}

# 🎯 本阶段目标
{stage['goal']}

# 📥 输入
- 用户原话: {task_text}
- Master Prompt: ../MASTER_PROMPT.md
- 项目路径: `{project['path']}`
- 文档: `{memory.get('docs_dir','docs/')}`

# 📤 输出(必须按格式)
1. 【思考过程】: 至少 3 条推理
2. 【产物】: 文件 / 代码 / 报告
3. 【与其他 Agent 的边界】: 我**不动**哪些文件
4. 【交接给下一阶段的内容】

{deploy_warn}

{_read('test_prompt.md') if stage['id']=='T4' else ''}
{_read('doc_writeback.md') if stage['id']=='T5' else ''}
{_read('graph_update.md') if stage['id']=='T5' else ''}
{_read('final_report.md') if stage['id']=='T5' else ''}
"""
