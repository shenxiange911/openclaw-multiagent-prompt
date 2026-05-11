# 🕸️ 图谱更新要求(T5 必做)

1. 运行图谱引擎重新生成:`graphify scan` / 项目自定义命令
2. 对受影响节点写入字段:
   - `last_modified_at`
   - `last_modified_by`(任务 ID)
   - `change_type`: bug | feature
   - `linked_pr` / `linked_task`
3. 校验图谱无孤儿节点 / 循环依赖
4. 把 diff 摘要写到任务的 `执行日志.md`
