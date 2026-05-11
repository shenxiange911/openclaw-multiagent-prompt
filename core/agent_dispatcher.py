# -*- coding: utf-8 -*-
"""
多 Agent 派发：为每个阶段生成 N 个有差异化分工的 Agent Prompt

核心改进：
- T2（代码定位）：按前端/后端分工
- T3（代码修改）：按模块/文件分工，明确每个 Agent 负责哪些文件
- T4（自测生成）：按单测/集成测试分工
"""
from pathlib import Path
from .prompt_builder import build_agent_prompt


def _infer_agent_assignments(stage_id: str, num_agents: int, memory: dict, task_text: str) -> list:
    """
    根据阶段和项目画像，推断每个 Agent 的具体分工。
    返回 list[dict]，每个 dict 包含该 Agent 的专属指令。
    """
    stores = memory.get("stores", [])
    lib_modules = memory.get("lib_modules", [])
    edge_functions = memory.get("edge_functions", [])
    key_files = memory.get("key_files", [])
    tech_stack = memory.get("tech_stack", [])

    if stage_id == "T2":
        # 代码定位：按前端/后端分
        assignments = []
        if num_agents >= 2:
            assignments.append({
                "role": "前端代码定位",
                "scope": "前端 store / lib / components / hooks",
                "target_files": [f for f in key_files if any(p in f for p in ('src/store', 'src/lib', 'src/components', 'src/hooks', 'src/pages'))],
                "instruction": "在前端代码中定位需要修改的文件、函数、行号。重点关注 store 状态管理和 lib 工具函数。",
            })
            assignments.append({
                "role": "后端代码定位",
                "scope": "后端 Edge Functions / API / 数据库",
                "target_files": [f for f in key_files if any(p in f for p in ('supabase/functions', 'api/', 'server/', 'backend/'))],
                "instruction": "在后端代码中定位需要修改的 Edge Function、API 路由、数据库 schema。",
            })
            # 如果有第三个 agent
            for i in range(2, num_agents):
                assignments.append({
                    "role": f"辅助定位 #{i+1}",
                    "scope": "配置文件 / 类型定义 / 工具函数",
                    "target_files": [f for f in key_files if any(p in f for p in ('config', 'types', 'utils'))],
                    "instruction": "定位配置文件、类型定义、共享工具函数中需要修改的部分。",
                })
        else:
            assignments.append({
                "role": "全栈代码定位",
                "scope": "全部代码",
                "target_files": key_files[:30],
                "instruction": "在整个项目中定位需要修改的文件、函数、行号。",
            })
        return assignments[:num_agents]

    elif stage_id == "T3":
        # 代码修改：按模块分工，明确文件归属
        assignments = []

        # 分析任务涉及的模块
        frontend_files = [f for f in key_files if any(p in f for p in ('src/store', 'src/lib', 'src/components', 'src/hooks', 'src/pages'))]
        backend_files = [f for f in key_files if any(p in f for p in ('supabase/functions', 'api/', 'server/'))]
        config_files = [f for f in key_files if any(p in f for p in ('config', 'types.ts', 'schema'))]

        if num_agents >= 3:
            # 三路分工：后端 / 前端核心 / 前端 UI
            assignments.append({
                "role": "后端 Agent",
                "scope": "Supabase Edge Functions + 数据库 Schema + SQL Migration",
                "owns_files": backend_files[:15] + config_files[:5],
                "forbidden_files": frontend_files,
                "instruction": (
                    "负责：\n"
                    "1. 新建/修改 Edge Function\n"
                    "2. 编写 SQL migration（建表、RLS 策略）\n"
                    "3. 修改 API 接口\n\n"
                    f"你管辖的 Edge Functions: {', '.join(edge_functions) if edge_functions else '无'}\n"
                    "禁止修改前端文件。"
                ),
            })
            assignments.append({
                "role": "前端核心 Agent",
                "scope": "Store 状态管理 + Lib 工具函数 + 数据流",
                "owns_files": [f for f in frontend_files if any(p in f for p in ('store/', 'lib/'))],
                "forbidden_files": backend_files,
                "instruction": (
                    "负责：\n"
                    "1. 修改/新建 store（状态管理）\n"
                    "2. 修改/新建 lib 工具函数\n"
                    "3. 数据流和 API 调用逻辑\n\n"
                    f"你管辖的 Stores: {', '.join(stores[:8]) if stores else '无'}\n"
                    f"你管辖的 Lib 模块: {', '.join(lib_modules[:10]) if lib_modules else '无'}\n"
                    "禁止修改后端 Edge Function 和 UI 组件。"
                ),
            })
            assignments.append({
                "role": "前端 UI Agent",
                "scope": "Components + Pages + Hooks + 样式",
                "owns_files": [f for f in frontend_files if any(p in f for p in ('components/', 'pages/', 'hooks/'))],
                "forbidden_files": backend_files + [f for f in frontend_files if 'store/' in f],
                "instruction": (
                    "负责：\n"
                    "1. 修改/新建 UI 组件\n"
                    "2. 修改页面布局和交互\n"
                    "3. 新建 hooks\n\n"
                    "禁止修改 store 和后端文件。"
                ),
            })
        elif num_agents == 2:
            # 两路分工：后端 / 前端
            assignments.append({
                "role": "后端 Agent",
                "scope": "Edge Functions + SQL + API",
                "owns_files": backend_files[:20] + config_files[:5],
                "forbidden_files": frontend_files,
                "instruction": (
                    "负责所有后端改动：Edge Function、SQL migration、API 接口。\n"
                    f"Edge Functions: {', '.join(edge_functions) if edge_functions else '无'}\n"
                    "禁止修改前端文件。"
                ),
            })
            assignments.append({
                "role": "前端 Agent",
                "scope": "Store + Lib + Components + Pages",
                "owns_files": frontend_files[:30],
                "forbidden_files": backend_files,
                "instruction": (
                    "负责所有前端改动：store、lib、components、pages、hooks。\n"
                    f"Stores: {', '.join(stores[:8]) if stores else '无'}\n"
                    f"Lib: {', '.join(lib_modules[:10]) if lib_modules else '无'}\n"
                    "禁止修改后端 Edge Function。"
                ),
            })
        else:
            assignments.append({
                "role": "全栈 Agent",
                "scope": "全部代码",
                "owns_files": key_files[:30],
                "forbidden_files": [],
                "instruction": "负责所有代码修改。按最小修改原则执行。",
            })

        # 补齐到 num_agents
        while len(assignments) < num_agents:
            assignments.append({
                "role": f"辅助 Agent #{len(assignments)+1}",
                "scope": "配置 / 类型 / 文档",
                "owns_files": config_files,
                "forbidden_files": [],
                "instruction": "负责配置文件、类型定义、文档更新等辅助工作。",
            })
        return assignments[:num_agents]

    elif stage_id == "T4":
        # 自测生成：按测试类型分
        assignments = []
        if num_agents >= 2:
            assignments.append({
                "role": "单元测试 Agent",
                "scope": "单元测试 + 类型检查",
                "instruction": (
                    "负责：\n"
                    "1. 为 T3 修改的每个函数编写单元测试\n"
                    "2. 运行类型检查命令并报告结果\n"
                    "3. 确保测试覆盖边界条件\n\n"
                    f"类型检查命令: {memory.get('type_check_command', 'npx tsc --noEmit')}"
                ),
            })
            assignments.append({
                "role": "集成测试 + 回归 Agent",
                "scope": "集成测试 + 回归测试建议 + Lint",
                "instruction": (
                    "负责：\n"
                    "1. 编写集成测试（API 调用链、数据流）\n"
                    "2. 运行 lint 并修复问题\n"
                    "3. 输出回归测试建议（3-5 条）\n\n"
                    f"Lint 命令: {memory.get('lint_command', 'npm run lint')}"
                ),
            })
        else:
            assignments.append({
                "role": "测试 Agent",
                "scope": "全部测试",
                "instruction": "编写单元测试 + 集成测试 + 类型检查 + lint + 回归建议。",
            })
        return assignments[:num_agents]

    # 其他阶段（T0/T1/T5/T6）通常只有 1 个 Agent，不需要分工
    return [{"role": "执行 Agent", "scope": "本阶段全部", "instruction": ""}] * num_agents


def _format_assignment_block(assignment: dict) -> str:
    """将分工信息格式化为 Prompt 中的 markdown 块"""
    lines = []
    lines.append(f"\n# 🎪 本 Agent 分工\n")
    lines.append(f"**角色**: {assignment.get('role', '通用')}")
    lines.append(f"**职责范围**: {assignment.get('scope', '全部')}")

    if assignment.get("instruction"):
        lines.append(f"\n## 具体指令\n{assignment['instruction']}")

    if assignment.get("owns_files"):
        files = assignment["owns_files"][:20]
        lines.append(f"\n## 你负责的文件（可修改）\n```")
        for f in files:
            lines.append(f"  {f}")
        lines.append("```")

    if assignment.get("forbidden_files"):
        files = assignment["forbidden_files"][:15]
        lines.append(f"\n## 🚫 禁止修改的文件\n```")
        for f in files:
            lines.append(f"  {f}")
        lines.append("```")
        lines.append("\n> ⚠️ 如果你的任务需要改动上述文件，请在输出中标注【需要其他 Agent 配合】，不要自己改。")

    if assignment.get("target_files"):
        files = assignment["target_files"][:20]
        lines.append(f"\n## 重点排查文件\n```")
        for f in files:
            lines.append(f"  {f}")
        lines.append("```")

    return "\n".join(lines)


def dispatch_agents(task_dir: Path, project, memory, task_type, priority, task_text, stages):
    """为每个阶段生成有差异化分工的 Agent Prompt"""
    for s in stages:
        flag = "并行" if s["parallel"] else "串行"
        warn = "⚠️用户手动" if s.get("deploy") else ""
        sdir = task_dir / f"{s['id']}_{s['name']}_{flag}{s['agents']}A{warn}"
        sdir.mkdir(parents=True, exist_ok=True)

        # 获取分工方案
        assignments = _infer_agent_assignments(s["id"], s["agents"], memory, task_text)

        for i in range(1, s["agents"] + 1):
            base_prompt = build_agent_prompt(s, i, project, memory, task_type, priority, task_text)

            # 注入分工信息
            assignment = assignments[i - 1] if i <= len(assignments) else {}
            if assignment and assignment.get("role") != "执行 Agent":
                assignment_block = _format_assignment_block(assignment)
                # 在 "# 📤 输出" 之前插入分工块
                if "# 📤 输出" in base_prompt:
                    base_prompt = base_prompt.replace(
                        "# 📤 输出",
                        f"{assignment_block}\n\n# 📤 输出"
                    )
                else:
                    base_prompt += assignment_block

            (sdir / f"Agent_{i}_Prompt.md").write_text(base_prompt, encoding="utf-8")

        # 阶段说明
        stage_readme = f"# {s['id']} {s['name']}\n\n- 模式: {flag}\n- Agent 数: {s['agents']}\n- 目标: {s['goal']}\n"
        if s["agents"] > 1:
            stage_readme += "\n## Agent 分工\n"
            for i, a in enumerate(assignments[:s["agents"]], 1):
                stage_readme += f"- Agent #{i}: **{a.get('role', '通用')}** — {a.get('scope', '')}\n"
        if s.get('deploy'):
            stage_readme += "\n> ⚠️ 本阶段需要用户手动部署,Agent 不得执行部署命令\n"
        (sdir / "_STAGE_README.md").write_text(stage_readme, encoding="utf-8")
