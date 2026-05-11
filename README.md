# OpenClaw MultiAgent Prompt Skill  v2.0

> 一键安装 → 一行命令 → 自动产出 **完整多 Agent 多阶段编程提示词**。

---

## 快速使用

```bash
# 1. 安装
install.bat            # Windows
bash install.sh        # Linux / Mac

# 2. 运行
python main.py
> 修复 TitanX 视频转码黑屏 BUG
```

---

## 它会做什么

1. **识别项目**(关键词 + 目录扫描 + memory 缓存)
2. **匹配模板**(从 `project_templates/` 找最贴近的项目类型,落 memory)
3. **判定 BUG / FEATURE + 优先级 P0/P1/P2**
4. **创建任务目录** `项目文档/<类型>_<项目>_<标题>_<时间>/`
5. **生成 7 阶段 Agent Prompt**(T0~T6)
   - T0 项目识别 · 1 Agent · 串行
   - T1 图谱+文档分析 · 1 Agent · 串行
   - T2 代码定位 · 2 Agent · 并行
   - T3 代码修改 · 3 Agent · 并行
   - T4 自测生成 · 2 Agent · 并行
   - T5 文档+图谱回写 · 1 Agent · 串行
   - T6 ⚠️ 用户手动部署提示
6. 任务根目录默认带四份文档:
   - `用户反馈.md`
   - `总文档.md`
   - `执行日志.md`
   - `最终报告.md`

---

## 设计原则

- **每份 Agent Prompt 顶部**:显眼角色 banner + 深度思考块 + 项目路径 + 文档路径 + 图谱路径
- **强制最小修改**,禁止顺手重构
- **强制自测**,改完必须写测试 + 类型检查
- **强制回写文档 & 图谱**
- **部署相关**只生成提示与警告,绝不声称已部署
