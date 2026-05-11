# -*- coding: utf-8 -*-
"""
阶段规划: 根据任务类型和项目模板返回阶段列表

T0（项目识别）和 T1（图谱分析）由 skill 内部完成，不生成 Agent Prompt。
只输出需要外部 Agent 执行的阶段（T2-T6）。
"""

# 外部 Agent 执行的阶段（T0/T1 由 skill 内部完成）
DEFAULT_STAGES = [
    {"id": "T2", "name": "代码定位", "agents": 2, "parallel": True, "deploy": False,
     "goal": "在代码中精确定位需要修改/新增的目标文件、函数、行号。"},
    {"id": "T3", "name": "代码修改", "agents": 3, "parallel": True, "deploy": False,
     "goal": "按最小修改原则编写补丁/新增代码,禁止顺手重构。"},
    {"id": "T4", "name": "自测生成", "agents": 2, "parallel": True, "deploy": False,
     "goal": "为修改点生成单元测试 + 类型检查 + 回归测试建议。"},
    {"id": "T5", "name": "文档与图谱回写", "agents": 1, "parallel": False, "deploy": False,
     "goal": "更新 README / 架构文档 / CHANGELOG,并刷新图谱节点。"},
    {"id": "T6", "name": "用户手动部署提示", "agents": 1, "parallel": False, "deploy": True,
     "goal": "⚠️ 仅生成部署清单与命令,**禁止 Agent 执行**,需用户手动操作。"},
]


def plan_stages(task_type: str, memory: dict):
    stages = [dict(s) for s in DEFAULT_STAGES]
    cap = int(memory.get("max_parallel_agents", 3))
    for s in stages:
        # 核心规则：串行阶段强制 1 Agent，不允许分工
        if not s["parallel"]:
            s["agents"] = 1
        elif s["agents"] > cap:
            s["agents"] = cap
    if task_type == "BUG":
        # BUG 时 T3 改为更保守的 2 agent
        for s in stages:
            if s["id"] == "T3":
                s["agents"] = min(2, cap)
    return stages
