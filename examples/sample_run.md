# 示例运行

```bash
$ python main.py "修复 TitanX 视频转码黑屏 BUG"
```

输出:
```
[1/6] 项目识别: TitanX  类型=unknown
[2/6] 项目画像: web_fullstack  并行上限=3
[3/6] 任务类型: BUG  优先级=P0
[4/6] 阶段规划: 共 7 阶段
[5/6] 任务目录: 项目文档\BUG_P0_TitanX_修复_TitanX_视频转码黑屏_BUG_20260508_184500
[6/6] 完成 ✅
```

生成目录树:
```
项目文档/BUG_P0_TitanX_修复_TitanX_视频转码黑屏_BUG_20260508_184500/
├── MASTER_PROMPT.md
├── 用户反馈.md
├── 总文档.md
├── 执行日志.md
├── 最终报告.md
├── T0_项目识别与上下文加载_串行1A/
│   ├── _STAGE_README.md
│   └── Agent_1_Prompt.md
├── T1_图谱与文档分析_串行1A/
│   └── Agent_1_Prompt.md
├── T2_代码定位_并行2A/
│   ├── Agent_1_Prompt.md
│   └── Agent_2_Prompt.md
├── T3_代码修改_并行2A/
│   ├── Agent_1_Prompt.md
│   └── Agent_2_Prompt.md
├── T4_自测生成_并行2A/
│   ├── Agent_1_Prompt.md
│   └── Agent_2_Prompt.md
├── T5_文档与图谱回写_串行1A/
│   └── Agent_1_Prompt.md
└── T6_用户手动部署提示_串行1A⚠️用户手动/
    └── Agent_1_Prompt.md
```
