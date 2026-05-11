# -*- coding: utf-8 -*-
"""注册到 OpenClaw skills/registry.json"""
import json, sys
from pathlib import Path

if __name__ == "__main__":
    target = Path(sys.argv[1])
    reg = Path(sys.argv[2])
    data = json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else {"skills": []}
    name = "openclaw_multiagent_prompt"
    data["skills"] = [s for s in data.get("skills", []) if s.get("name") != name]
    data["skills"].append({
        "name": name,
        "version": "2.0.0",
        "path": str(target),
        "entry": str(target / "main.py"),
    })
    reg.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[√] 已注册 {name} -> {reg}")
