#!/usr/bin/env python3
"""跨平台的中教大研習影片 Skill 安裝 orchestrator。

用法：
  python install/setup.py check       # 環境檢查
  python install/setup.py fonts       # 下載源石黑體
  python install/setup.py playwright  # 裝 Playwright
  python install/setup.py all         # 一次裝完
  python install/setup.py pack <skill-name> <01|02|03> [--target claude|codex|opencode|antigravity]

不依賴 bash，Windows / macOS / Linux 都能跑。
"""
from __future__ import annotations
import os, sys, shutil, subprocess, urllib.request, platform
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(__file__).resolve().parent.parent
PLATFORM = platform.system()  # Windows / Darwin / Linux

FONT_FILES = ["GenSekiGothic2TW-H.otf", "GenSekiGothic2TW-B.otf", "GenSekiGothic2TW-M.otf"]
FONT_UPSTREAM = "https://github.com/ButTaiwan/genseki-font/raw/master/otf/TW"


def font_target_dir() -> Path:
    if PLATFORM == "Windows":
        return Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"
    if PLATFORM == "Darwin":
        return Path.home() / "Library" / "Fonts"
    return Path.home() / ".local" / "share" / "fonts"


def temp_dir() -> Path:
    if PLATFORM == "Windows":
        return Path(os.environ.get("TEMP", "C:/Temp"))
    return Path(os.environ.get("TMPDIR", "/tmp"))


def have(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def have_pkg(pkg: str) -> bool:
    return subprocess.call(
        [sys.executable, "-m", "pip", "show", pkg],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ) == 0


def cmd_check():
    rows = [
        ("python", have("python") or have("python3")),
        ("pip", have("pip") or have("pip3")),
        ("edge-tts", have_pkg("edge-tts")),
        ("node", have("node")),
        ("npm", have("npm")),
        ("ffmpeg", have("ffmpeg")),
        ("ffprobe", have("ffprobe")),
        ("fonts", (font_target_dir() / FONT_FILES[0]).exists()),
        ("playwright", (temp_dir() / "cvs-render" / "node_modules" / "playwright").exists()),
    ]
    print("=== 中教大研習影片 Skill 環境檢查 ===")
    for name, ok in rows:
        print(f"{'OK  ' if ok else 'MISS'} {name}")
    missing = [n for n, ok in rows if not ok]
    if missing:
        print(f"\n缺少 {len(missing)} 個：{', '.join(missing)}")
        print("執行 `python install/setup.py all` 一次補齊（不含 python/node/ffmpeg 本身）")
    else:
        print("\n✅ 全部就緒")


def cmd_fonts():
    target = font_target_dir()
    target.mkdir(parents=True, exist_ok=True)
    repo_fonts = REPO / "assets" / "fonts"
    repo_fonts.mkdir(parents=True, exist_ok=True)
    print(f"→ 安裝目標：{target}")
    for f in FONT_FILES:
        dest = target / f
        if dest.exists():
            print(f"  ✓ 已存在 {f}")
        else:
            print(f"  ↓ 下載 {f}")
            urllib.request.urlretrieve(f"{FONT_UPSTREAM}/{f}", dest)
        # 同步 repo 副本
        repo_dest = repo_fonts / f
        if not repo_dest.exists():
            shutil.copy(dest, repo_dest)
    print(f"✓ 完成。系統字體：{target}，Repo 副本：{repo_fonts}")
    if PLATFORM == "Linux":
        print("  Linux 用戶請執行 fc-cache -fv 重新整理")


def cmd_playwright():
    work = temp_dir() / "cvs-render"
    work.mkdir(parents=True, exist_ok=True)
    if not (work / "package.json").exists():
        subprocess.run(["npm", "init", "-y"], cwd=work, check=True, shell=(PLATFORM == "Windows"))
    if not (work / "node_modules" / "playwright").exists():
        subprocess.run(["npm", "install", "playwright"], cwd=work, check=True, shell=(PLATFORM == "Windows"))
    subprocess.run(["npx", "playwright", "install", "chromium"], cwd=work, check=True, shell=(PLATFORM == "Windows"))
    print(f"✓ Playwright 已安裝於：{work}")


def cmd_install_edge_tts():
    if have_pkg("edge-tts"):
        print("✓ edge-tts 已安裝")
        return
    subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts"], check=True)


def cmd_all():
    print("1/3  安裝 Edge-TTS")
    cmd_install_edge_tts()
    print("\n2/3  下載源石黑體")
    cmd_fonts()
    print("\n3/3  安裝 Playwright")
    cmd_playwright()
    print("\n✅ 全部就緒。可以進入階段 2（試做影片）了")


SKILL_PATHS = {
    "claude":      Path.home() / ".claude" / "skills",
    "codex":       Path.home() / ".codex" / "skills",
    "opencode":    Path.home() / ".config" / "opencode" / "skills",
    "antigravity": Path.home() / ".gemini" / "antigravity" / "skills",
}

TYPE_META = {
    "01": ("研習成果紀錄",       "做一支研習或成果發表紀錄影片"),
    "02": ("研究／測驗概念解說", "做一支研究方法、測驗統計或教學概念影片"),
    "03": ("研究成果短片",       "把論文、研究報告或圖表做成短片"),
}


def cmd_pack(args: list[str]):
    if len(args) < 2:
        print("用法：python install/setup.py pack <skill-name> <01|02|03> [--target claude|codex|opencode|antigravity]")
        sys.exit(1)
    name, vtype = args[0], args[1]
    target = "codex"
    for a in args[2:]:
        if a.startswith("--target="):
            target = a.split("=", 1)[1]
    if vtype not in TYPE_META:
        print(f"Type 必須是 01/02/03，收到 {vtype}"); sys.exit(1)
    if target not in SKILL_PATHS:
        print(f"Target 必須是 {list(SKILL_PATHS)}，收到 {target}"); sys.exit(1)

    title, trigger = TYPE_META[vtype]
    skill_dir = SKILL_PATHS[target] / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    meta = skill_dir / "SKILL.md"
    meta.write_text(f"""---
name: {name}
description: 依中教大研習影片規格第 {vtype} 類流程製作 {title}
target: {target}
---

# {title} 生成技能（{name}）

## 用途
依照中教大研習影片第 {vtype} 類規範製作 {title}。

## 觸發情境
- 「{trigger}」
- 「按照規範做一支 {title}」
- 「跑 {name} 工作流」

## 工作流
1. 確認主題、受眾、片長、素材與資料敏感性
2. 讀需求對焦：`{REPO}/specs/00-研習版對焦.md`
3. 讀規範：`{REPO}/specs/{vtype}-*.md`
4. 先產生 SCRIPT.md 與 DESIGN.md 給使用者確認
5. 複製 `{REPO}/examples/{vtype}-*/` 到工作目錄並改成新主題
6. 先交付 HTML 預覽
7. 選配：Edge-TTS、Playwright 與 ffmpeg 輸出 MP4
8. 驗證數值、引用、個資、字幕與成品播放

## 規範路徑
`{REPO}/specs/{vtype}-*.md`

## 範本路徑
`{REPO}/examples/{vtype}-*/`

## 注意
- Playwright node_modules 必須在 `{temp_dir() / 'cvs-render'}`，不能放 GDrive
- Edge-TTS 並行會被斷線，序列 + retry 3 次
""", encoding="utf-8")
    print(f"✓ Skill 已建立")
    print(f"  目標 agent : {target}")
    print(f"  路徑      : {skill_dir}")
    print(f"  觸發詞    : 「{trigger}」")


COMMANDS = {
    "check": cmd_check,
    "fonts": cmd_fonts,
    "playwright": cmd_playwright,
    "edge-tts": cmd_install_edge_tts,
    "all": cmd_all,
}


def main(argv: list[str]):
    if len(argv) < 2:
        print(__doc__); sys.exit(0)
    sub = argv[1]
    if sub == "pack":
        cmd_pack(argv[2:])
    elif sub in COMMANDS:
        COMMANDS[sub]()
    else:
        print(f"未知子指令：{sub}\n"); print(__doc__); sys.exit(1)


if __name__ == "__main__":
    main(sys.argv)
