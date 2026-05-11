# OpenClaw MultiAgent Prompt Generator Skill  v2.0

> 一个为 OpenClaw 设计的 **多 Agent 编程提示词自动生成 Skill**。  
> 自动识别项目 → 自动套用模板 → 自动判定 BUG/FEATURE → 自动拆阶段 → 自动派发多 Agent Prompt → 自动回写文档 + 图谱 → 自动生成测试 + 最终报告。

---

## 一、核心能力

| 能力 | 说明 |
|------|------|
| 🧠 项目自动识别 | 关键词 + 目录特征 + 历史 memory 三重识别 |
| 📦 项目模板库 | 内置 Web / Desktop / AIAgent / Game / Embedded / DataPipeline 6 套模板,首次识别后自动落入 `project_memory/` |
| 🐞 BUG/FEATURE 自动判定 | 关键词 + 语义双判定,自动打优先级 P0/P1/P2 |
| 🎯 代码定位 | 输出目标文件路径 + 函数 + 图谱节点 ID |
| 🪜 阶段化 | T0~T6 共 7 个阶段,每阶段标注【串行】/【可并行 N】/【⚠️ 用户必须手动部署】|
| 🤖 多 Agent 派发 | 每阶段自动生成 N 个 Agent Prompt MD 文件,文件头有显眼角色与深度思考块 |
| 📝 文档回写 | 强制更新 项目 README / 架构文档 / 图谱 |
| ✅ 自测 | 强制写测试 + 类型检查 + 回归建议 |
| 📊 最终报告 | 统一输出【本轮完成 / 改动文件 / 图谱变更 / 验证状态 / 下一轮】|

---

## 二、目录结构

```
openclaw_multiagent_skill/
├── skill.md                  ← 本说明
├── README.md
├── install.bat               ← Windows 一键安装
├── install.sh                ← Linux/Mac 一键安装
├── main.py                   ← 入口
├── manifest.json             ← OpenClaw Skill 清单
├── core/
│   ├── project_detector.py   ← 项目识别
│   ├── task_classifier.py    ← BUG/FEATURE + 优先级
│   ├── prompt_builder.py     ← Prompt 拼装
│   ├── folder_builder.py     ← 任务目录生成
│   ├── memory_manager.py     ← 项目画像持久化
│   ├── agent_dispatcher.py   ← 多 Agent 派发
│   └── stage_planner.py      ← 阶段规划 & 并行度
├── project_templates/        ← 内置项目模板
│   ├── web_fullstack.json
│   ├── desktop_app.json
│   ├── ai_agent.json
│   ├── game_engine.json
│   ├── embedded_iot.json
│   └── data_pipeline.json
├── templates/                ← Prompt 片段
│   ├── role_header.md
│   ├── deep_think.md
│   ├── bug_prompt.md
│   ├── feature_prompt.md
│   ├── test_prompt.md
│   ├── doc_writeback.md
│   ├── graph_update.md
│   ├── deploy_warning.md
│   └── final_report.md
├── project_memory/           ← 项目画像缓存
└── examples/                 ← 输出样例
```

---

## 三、安装(直接安装即用)

### Windows
```bat
双击 install.bat
```
或:
```bat
cd openclaw_multiagent_skill
install.bat
```

### Linux / Mac
```bash
bash install.sh
```

安装脚本会:
1. 复制本目录到 `%USERPROFILE%/.openclaw/skills/multiagent_prompt/`
2. 注册到 OpenClaw Skill 列表
3. 自检 Python 3.8+

---

## 四、使用

```bash
python main.py
```
输入示例:
```
修复 TitanX 视频转码黑屏 BUG
新增 CEVRP 多车辆路径优化算法
```

输出目录:
```
项目文档/
└── BUG_TitanX_视频转码黑屏_20260508_183000/
    ├── 用户反馈.md
    ├── 总文档.md
    ├── 执行日志.md
    ├── 最终报告.md
    ├── T0_项目识别/         (1 agent · 串行)
    │   └── Agent_1_Prompt.md
    ├── T1_图谱与文档分析/    (1 agent · 串行)
    ├── T2_代码定位/          (2 agent · 并行)
    ├── T3_代码修改/          (3 agent · 并行)
    ├── T4_自测生成/          (2 agent · 并行)
    ├── T5_文档+图谱回写/     (1 agent · 串行)
    └── T6_用户部署提示/      (⚠️ 仅生成提示,需用户手动执行)
```
