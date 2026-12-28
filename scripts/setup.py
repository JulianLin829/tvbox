#!/usr/bin/env python3
"""把多仓入口里的 GitHub 占位符替换成真实地址，并打印可填进 TVBox 的链接。"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = ("index.json", "storehouse.json")
TOKENS = ("YOUR_GITHUB_USER", "YOUR_REPO", "YOUR_BRANCH")


def detect_remote() -> tuple[str, str] | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    remote = result.stdout.strip()
    patterns = (
        r"^(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)([^/]+)/([^/]+?)(?:\.git)?/?$",
        r"^https?://[^@]+@github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
    )
    for pattern in patterns:
        match = re.match(pattern, remote)
        if match:
            user, repo = match.group(1), match.group(2)
            if repo.endswith(".git"):
                repo = repo[:-4]
            return user, repo
    return None


def detect_branch() -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "branch", "--show-current"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "main"
    branch = result.stdout.strip() if result.returncode == 0 else ""
    return branch or "main"


def main() -> int:
    parser = argparse.ArgumentParser(description="填写 GitHub 用户名/仓库名，生成 TVBox 链接")
    parser.add_argument("--user", help="GitHub 用户名；不填则尝试从 git remote 读取")
    parser.add_argument("--repo", help="仓库名；不填则尝试从 git remote 读取，否则用 tvbox")
    parser.add_argument("--branch", help="分支名；不填则用当前 git 分支，否则用 main")
    args = parser.parse_args()

    detected = detect_remote()
    if args.user:
        user = args.user
    elif detected:
        user = detected[0]
    else:
        parser.error("没有找到 GitHub remote，请加 --user 你的GitHub用户名（并可用 --repo 指定仓库名）")

    if args.repo:
        repo = args.repo
    elif detected:
        repo = detected[1]
    else:
        repo = "tvbox"

    branch = args.branch or detect_branch() or "main"
    user = user.strip().lstrip("@")
    repo = repo.strip().removesuffix(".git")
    branch = branch.strip()

    if not re.fullmatch(r"[A-Za-z0-9-]+", user):
        parser.error("GitHub 用户名格式看起来不对")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", repo):
        parser.error("仓库名格式看起来不对")
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", branch):
        parser.error("分支名格式看起来不对")

    replacements = {
        "YOUR_GITHUB_USER": user,
        "YOUR_REPO": repo,
        "YOUR_BRANCH": branch,
    }

    for filename in TARGETS:
        path = ROOT / filename
        if not path.is_file():
            print(f"[ERROR] 找不到 {filename}", file=sys.stderr)
            return 1
        text = path.read_text(encoding="utf-8")
        for token, value in replacements.items():
            text = text.replace(token, value)
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            print(f"[ERROR] 替换后 {filename} 不是合法 JSON：{exc}", file=sys.stderr)
            return 1
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        leftovers = [token for token in TOKENS if token in path.read_text(encoding="utf-8")]
        if leftovers:
            print(f"[WARN] {filename} 仍有占位符：{', '.join(leftovers)}")

    raw = f"https://raw.githubusercontent.com/{user}/{repo}/{branch}"
    jsdelivr = f"https://cdn.jsdelivr.net/gh/{user}/{repo}@{branch}"
    pages = f"https://{user}.github.io/{repo}"
    print(f"已写入 {user}/{repo}（分支 {branch}）\n")
    print("单仓地址（TVBox / 影视仓直接填第一个即可）：")
    print(f"  主配置 raw      {raw}/tvbox.json")
    print(f"  主配置 jsDelivr {jsdelivr}/tvbox.json")
    print("\n多仓入口：")
    print(f"  FongMi/影视TV   {raw}/index.json")
    print(f"  影视仓          {raw}/storehouse.json")
    print("\n演示线路：")
    print(f"  raw             {raw}/demo.json")
    print("\n如果开启了 GitHub Pages，也可以用：")
    print(f"  {pages}/tvbox.json")
    print(f"  {pages}/index.json")
    print("\n下一步：运行 python3 scripts/check.py，确认没有 ERROR。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
