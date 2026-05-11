# -*- coding: utf-8 -*-
"""
项目画像 memory 管理

首次加载：基于模板初始化 + 深度扫描结果合并
后续加载：直接读取缓存的 project.json
"""
import json
from pathlib import Path
from .project_detector import deep_scan_project

ROOT = Path(__file__).resolve().parent.parent
MEMORY = ROOT / "project_memory"
TEMPLATES = ROOT / "project_templates"


def _load_template(ptype: str) -> dict:
    f = TEMPLATES / f"{ptype}.json"
    if not f.exists():
        f = TEMPLATES / "web_fullstack.json"  # 兜底
    return json.loads(f.read_text(encoding="utf-8"))


def load_or_init_memory(project: dict, project_path) -> dict:
    """
    加载项目画像。如果是首次加载（无缓存），执行深度扫描。
    """
    MEMORY.mkdir(parents=True, exist_ok=True)
    pdir = MEMORY / project["name"]
    pdir.mkdir(exist_ok=True)
    f = pdir / "project.json"

    # 已有缓存 → 直接加载
    if f.exists():
        try:
            mem = json.loads(f.read_text(encoding="utf-8"))
            # 验证路径一致（防止同名项目不同路径）
            if mem.get("project_path") == str(Path(project_path).resolve()):
                print(f"  → 加载已有项目画像: {f}")
                return mem
            else:
                print(f"  → 项目路径变更，重新扫描...")
        except Exception:
            pass

    # 首次加载 → 深度扫描
    print(f"  → 首次加载项目 [{project['name']}]，执行深度扫描...")
    scan_data = deep_scan_project(project_path)

    # 基于模板 + 扫描结果合并
    tpl = _load_template(project["type"])
    tpl["project_name"] = project["name"]
    tpl["project_path"] = str(Path(project_path).resolve())
    tpl["project_type"] = scan_data["project_type"]
    tpl["template"] = scan_data["project_type"]
    tpl["architecture"] = scan_data["architecture"]
    tpl["tech_stack"] = scan_data["tech_stack"]

    # 覆盖模板中的通用值为扫描到的实际值
    tpl["edge_functions"] = scan_data["edge_functions"]
    tpl["stores"] = scan_data["stores"]
    tpl["lib_modules"] = scan_data["lib_modules"]
    tpl["entry_points"] = scan_data["entry_points"]
    tpl["key_files"] = scan_data["key_files"]
    tpl["modules"] = scan_data["modules"]
    tpl["ts_file_count"] = scan_data["ts_file_count"]
    tpl["py_file_count"] = scan_data["py_file_count"]

    # 根据技术栈调整命令
    if "typescript" in scan_data["tech_stack"]:
        tpl["type_check_command"] = "npx tsc --noEmit"
    if scan_data["edge_functions"]:
        tpl["deploy_targets"] = ["supabase edge functions"]
        if "tauri" in scan_data["tech_stack"]:
            tpl["deploy_targets"].append("tauri build (desktop exe)")

    # 根据文件数量调整并行度
    total_files = scan_data["ts_file_count"] + scan_data["py_file_count"]
    if total_files > 100:
        tpl["max_parallel_agents"] = 4
    elif total_files > 50:
        tpl["max_parallel_agents"] = 3
    else:
        tpl["max_parallel_agents"] = 2

    # 根据扫描结果设置常见改动区域
    if scan_data["stores"]:
        tpl["common_feature_areas"] = [
            f"store ({', '.join(scan_data['stores'][:5])})",
            f"lib ({', '.join(scan_data['lib_modules'][:5])})",
        ]
        if scan_data["edge_functions"]:
            tpl["common_feature_areas"].append(
                f"edge functions ({', '.join(scan_data['edge_functions'][:5])})"
            )

    # 保存
    f.write_text(json.dumps(tpl, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  → 项目画像已保存: {f}")
    print(f"  → 技术栈: {', '.join(scan_data['tech_stack'])}")
    print(f"  → 架构: {scan_data['architecture']}")
    print(f"  → 文件数: {total_files} (TS: {scan_data['ts_file_count']}, PY: {scan_data['py_file_count']})")
    if scan_data["edge_functions"]:
        print(f"  → Edge Functions: {', '.join(scan_data['edge_functions'])}")
    if scan_data["stores"]:
        print(f"  → Stores: {', '.join(scan_data['stores'][:8])}")

    return tpl


def save_memory(project: dict, memory: dict):
    """保存/更新项目画像"""
    pdir = MEMORY / project["name"]
    pdir.mkdir(parents=True, exist_ok=True)
    (pdir / "project.json").write_text(
        json.dumps(memory, indent=2, ensure_ascii=False), encoding="utf-8"
    )
