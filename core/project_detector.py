# -*- coding: utf-8 -*-
"""
项目识别 + 深度扫描

首次加载项目时执行深度扫描：
1. 关键词匹配项目名
2. 目录特征判断项目类型
3. 深度扫描：遍历关键文件、识别技术栈、提取模块结构
"""
from pathlib import Path
import json, re

KNOWN_PROJECTS = {
    "TitanX":  ["titanx", "泰坦", "titan"],
    "CEVRP":   ["cevrp", "车辆路径", "vrp", "路径优化"],
    "OpenClaw": ["openclaw", "open claw", "open-claw"],
}

# 目录特征 → 项目模板类型
DIR_SIGNATURES = [
    ({"package.json", "vite.config.ts"}, "web_fullstack"),
    ({"package.json", "vite.config.js"}, "web_fullstack"),
    ({"package.json", "next.config.js"}, "web_fullstack"),
    ({"package.json", "next.config.ts"}, "web_fullstack"),
    ({"package.json", "src", "public"}, "web_fullstack"),
    ({"src-tauri", "package.json"}, "desktop_app"),
    ({"electron.js", "main.js", "package.json"}, "desktop_app"),
    ({"Cargo.toml"}, "desktop_app"),
    ({"requirements.txt", "agents", "tools"}, "ai_agent"),
    ({"pyproject.toml", "agents"}, "ai_agent"),
    ({"Assets", "ProjectSettings"}, "game_engine"),
    ({"CMakeLists.txt"}, "embedded_iot"),
    ({"platformio.ini"}, "embedded_iot"),
    ({"airflow.cfg", "dags"}, "data_pipeline"),
    ({"dvc.yaml"}, "data_pipeline"),
]

# 技术栈检测规则
TECH_DETECTORS = {
    "vite": ["vite.config.ts", "vite.config.js"],
    "react": ["react", "react-dom"],  # 在 package.json dependencies 中查找
    "vue": ["vue"],
    "next": ["next.config.js", "next.config.ts"],
    "tauri": ["src-tauri/tauri.conf.json"],
    "electron": ["electron"],
    "supabase": ["supabase/", "@supabase/supabase-js"],
    "prisma": ["prisma/schema.prisma"],
    "tailwind": ["tailwind.config.js", "tailwind.config.ts"],
    "typescript": ["tsconfig.json"],
}

# 扫描时忽略的目录
IGNORE_DIRS = {
    '.git', 'node_modules', '.venv', '__pycache__', 'dist', 'build',
    '.next', '.nuxt', 'target', '.cache', 'coverage', '.turbo',
}

# 关键文件模式（用于识别项目结构）
KEY_FILE_PATTERNS = [
    "package.json", "tsconfig.json", "vite.config.*",
    "supabase/functions/*/index.ts",
    "src/store/*.ts", "src/lib/*.ts", "src/pages/*.tsx",
    "src/components/*.tsx", "src/hooks/*.ts",
    "*.sql", "migrations/*.sql",
]


def _scan_dir_type(root: Path) -> str:
    """判断项目类型，支持根目录和一级子目录"""
    if not root.exists():
        return "unknown"
    items = {p.name for p in root.iterdir() if not p.name.startswith('.')}
    for sig, t in DIR_SIGNATURES:
        if sig.issubset(items):
            return t
    # 根目录常见文件
    if (root / "package.json").exists():
        return "web_fullstack"
    if (root / "pyproject.toml").exists() or (root / "requirements.txt").exists():
        return "ai_agent"
    # 一级子目录扫描
    for sub in root.iterdir():
        if sub.is_dir() and sub.name not in IGNORE_DIRS and not sub.name.startswith('.'):
            sub_items = {p.name for p in sub.iterdir() if not p.name.startswith('.')}
            for sig, t in DIR_SIGNATURES:
                if sig.issubset(sub_items):
                    return t
            if (sub / "package.json").exists():
                return "web_fullstack"
    return "unknown"


def _deep_scan_structure(root: Path, max_depth: int = 4) -> dict:
    """
    深度扫描项目结构，返回：
    - dirs: 关键目录列表
    - key_files: 关键文件路径列表
    - tech_stack: 检测到的技术栈
    - modules: 模块/功能区域划分
    - entry_points: 入口文件
    """
    dirs = []
    key_files = []
    all_ts_files = []
    all_py_files = []
    entry_points = []

    def _walk(path: Path, depth: int, rel_prefix: str = ""):
        if depth > max_depth:
            return
        try:
            items = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name))
        except PermissionError:
            return

        for item in items:
            if item.name in IGNORE_DIRS or item.name.startswith('.'):
                continue
            rel = f"{rel_prefix}/{item.name}" if rel_prefix else item.name
            if item.is_dir():
                dirs.append(rel)
                _walk(item, depth + 1, rel)
            else:
                # 关键文件收集
                if item.suffix in ('.ts', '.tsx') and depth <= 3:
                    all_ts_files.append(rel)
                elif item.suffix == '.py' and depth <= 3:
                    all_py_files.append(rel)
                # 入口文件
                if item.name in ('index.ts', 'index.tsx', 'main.ts', 'main.tsx', 'main.py', 'app.py', 'App.tsx'):
                    entry_points.append(rel)
                # 配置文件
                if item.name in ('package.json', 'tsconfig.json', 'vite.config.ts', 'vite.config.js',
                                 'tauri.conf.json', 'Cargo.toml', 'pyproject.toml'):
                    key_files.append(rel)
                # store / lib / hooks 文件
                if any(p in rel for p in ('/store/', '/lib/', '/hooks/', '/utils/', '/services/')):
                    key_files.append(rel)
                # supabase functions
                if '/supabase/functions/' in rel and item.name == 'index.ts':
                    key_files.append(rel)

    _walk(root, 0)

    # 技术栈检测
    tech_stack = []
    # 检查文件存在
    for tech, indicators in TECH_DETECTORS.items():
        for ind in indicators:
            if '/' in ind:
                if (root / ind).exists():
                    tech_stack.append(tech)
                    break
                # 也检查子目录
                for sub in root.iterdir():
                    if sub.is_dir() and (sub / ind).exists():
                        tech_stack.append(tech)
                        break
            elif ind.endswith('.json') or ind.endswith('.js') or ind.endswith('.ts'):
                if (root / ind).exists():
                    tech_stack.append(tech)
                    break
                for sub in root.iterdir():
                    if sub.is_dir() and (sub / ind).exists():
                        tech_stack.append(tech)
                        break

    # 从 package.json 检测依赖
    pkg_paths = [root / "package.json"]
    for sub in root.iterdir():
        if sub.is_dir() and (sub / "package.json").exists():
            pkg_paths.append(sub / "package.json")
    for pkg_path in pkg_paths:
        if pkg_path.exists():
            try:
                pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
                all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
                for tech, indicators in TECH_DETECTORS.items():
                    for ind in indicators:
                        if not ('/' in ind or '.' in ind) and ind in all_deps:
                            if tech not in tech_stack:
                                tech_stack.append(tech)
            except Exception:
                pass

    # 模块划分（按目录分组）
    modules = {}
    for f in key_files:
        parts = f.split('/')
        if len(parts) >= 2:
            # 取前两级作为模块名
            module_key = '/'.join(parts[:2])
            if module_key not in modules:
                modules[module_key] = []
            modules[module_key].append(f)

    return {
        "dirs": dirs[:100],  # 限制数量
        "key_files": key_files[:200],
        "tech_stack": list(set(tech_stack)),
        "modules": modules,
        "entry_points": entry_points,
        "ts_file_count": len(all_ts_files),
        "py_file_count": len(all_py_files),
    }


def _detect_architecture(scan_result: dict, project_type: str) -> str:
    """根据扫描结果生成架构描述"""
    tech = scan_result.get("tech_stack", [])
    parts = []

    # Frontend
    frontend = []
    if "vite" in tech:
        frontend.append("Vite")
    if "react" in tech:
        frontend.append("React")
    elif "vue" in tech:
        frontend.append("Vue")
    if "next" in tech:
        frontend = ["Next.js"]
    if "typescript" in tech:
        frontend.append("TypeScript")
    if "tailwind" in tech:
        frontend.append("Tailwind")
    if frontend:
        parts.append(f"Frontend({' + '.join(frontend)})")

    # Desktop
    if "tauri" in tech:
        parts.append("Desktop(Tauri v2)")
    elif "electron" in tech:
        parts.append("Desktop(Electron)")

    # Backend
    backend = []
    if "supabase" in tech:
        backend.append("Supabase Edge Functions")
    if "prisma" in tech:
        backend.append("Prisma ORM")
    if backend:
        parts.append(f"Backend({' + '.join(backend)})")
    elif scan_result.get("py_file_count", 0) > 5:
        parts.append("Backend(Python)")

    # DB
    if "supabase" in tech:
        parts.append("DB(PostgreSQL/Supabase)")

    if not parts:
        return f"{project_type} project"
    return " + ".join(parts)


def _extract_supabase_functions(root: Path) -> list:
    """提取 Supabase Edge Functions 列表"""
    functions = []
    # 检查多个可能的路径
    for base in [root, root / "app"]:
        func_dir = base / "supabase" / "functions"
        if func_dir.exists():
            for f in func_dir.iterdir():
                if f.is_dir() and not f.name.startswith('_') and (f / "index.ts").exists():
                    functions.append(f.name)
    return functions


def _extract_stores(root: Path) -> list:
    """提取 Zustand/Redux store 文件列表"""
    stores = []
    for base in [root, root / "app"]:
        store_dir = base / "src" / "store"
        if store_dir.exists():
            for f in store_dir.iterdir():
                if f.suffix in ('.ts', '.tsx') and f.name.startswith('use'):
                    stores.append(f.name)
    return stores


def _extract_lib_modules(root: Path) -> list:
    """提取 lib/ 下的模块文件"""
    libs = []
    for base in [root, root / "app"]:
        lib_dir = base / "src" / "lib"
        if lib_dir.exists():
            for f in lib_dir.iterdir():
                if f.suffix in ('.ts', '.tsx'):
                    libs.append(f.name)
    return libs


def detect_project(user_input: str, project_path: Path) -> dict:
    """识别项目名称和类型"""
    text = user_input.lower()
    name = "UnknownProject"

    for pname, kws in KNOWN_PROJECTS.items():
        if any(k in text for k in kws):
            name = pname
            break
    if name == "UnknownProject":
        try:
            name = Path(project_path).resolve().name or "UnknownProject"
        except Exception:
            pass

    ptype = _scan_dir_type(Path(project_path))
    return {
        "name": name,
        "type": ptype,
        "path": str(Path(project_path).resolve()),
    }


def deep_scan_project(project_path: Path) -> dict:
    """
    深度扫描项目，返回完整的项目画像数据。
    仅在首次加载项目时调用。
    """
    root = Path(project_path).resolve()
    scan = _deep_scan_structure(root)
    ptype = _scan_dir_type(root)
    arch = _detect_architecture(scan, ptype)

    # 提取具体模块信息
    edge_functions = _extract_supabase_functions(root)
    stores = _extract_stores(root)
    lib_modules = _extract_lib_modules(root)

    return {
        "scan_result": scan,
        "architecture": arch,
        "project_type": ptype,
        "tech_stack": scan["tech_stack"],
        "edge_functions": edge_functions,
        "stores": stores,
        "lib_modules": lib_modules,
        "entry_points": scan["entry_points"],
        "key_files": scan["key_files"][:80],  # 限制存储量
        "modules": {k: v[:10] for k, v in scan["modules"].items()},  # 每模块最多10文件
        "ts_file_count": scan["ts_file_count"],
        "py_file_count": scan["py_file_count"],
    }
