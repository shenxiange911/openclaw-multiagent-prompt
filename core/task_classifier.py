# -*- coding: utf-8 -*-
"""任务类型 + 优先级"""
import re

BUG_KW = ["bug", "修复", "错误", "黑屏", "崩溃", "卡死", "异常", "报错", "fix", "故障", "无法", "失败"]
FEAT_KW = ["新增", "feature", "功能", "增加", "添加", "实现", "支持", "升级", "扩展"]

P0_KW = ["崩溃", "线上", "生产", "p0", "紧急", "无法启动", "黑屏", "数据丢失", "安全"]
P1_KW = ["影响", "重要", "p1", "性能", "卡顿"]


def detect_task_type(text: str) -> str:
    t = text.lower()
    bug = any(k in t for k in BUG_KW)
    feat = any(k in t for k in FEAT_KW)
    if bug and not feat:
        return "BUG"
    if feat and not bug:
        return "FEATURE"
    if bug and feat:
        return "BUG"  # 同时出现优先按 BUG
    return "FEATURE"


def detect_priority(text: str) -> str:
    t = text.lower()
    if any(k in t for k in P0_KW):
        return "P0"
    if any(k in t for k in P1_KW):
        return "P1"
    return "P2"
