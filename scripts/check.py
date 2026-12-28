#!/usr/bin/env python3
"""检查这个 TVBox 仓库里的 JSON、站点和直播文件是否明显有效。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_FILES = ("tvbox.json", "demo.json", "index.json", "storehouse.json")
JSON_PLACEHOLDERS = ("YOUR_GITHUB_USER", "YOUR_REPO", "YOUR_BRANCH")

errors: list[str] = []
warnings: list[str] = []
notes: list[str] = []


def err(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def note(message: str) -> None:
    notes.append(message)


def is_remote(value: str) -> bool:
    return bool(re.match(r"^https?://", value, re.I))


def resolve_local(config_file: str, reference: str) -> Path:
    """把配置里的相对路径解析成仓库内的文件路径。"""
    base = (ROOT / config_file).parent
    return (base / reference).resolve()


def check_local_ref(config_file: str, field: str, reference: object, required: bool = True) -> None:
    if not isinstance(reference, str) or not reference.strip():
        if required:
            err(f"{config_file}: {field} 不能为空")
        return
    reference = reference.strip()
    if is_remote(reference):
        return
    if reference.startswith("csp_"):
        return
    if reference.startswith(("rtp://", "rtsp://", "udp://", "rtmp://", "rtm://")):
        return
    path = resolve_local(config_file, reference)
    try:
        exists = path.is_file() or path.is_dir()
    except OSError:
        exists = False
    if not exists:
        err(f"{config_file}: {field} 指向的本地文件不存在 -> {reference}")


def load_json(name: str) -> object | None:
    path = ROOT / name
    if not path.is_file():
        err(f"{name}: 文件不存在")
        return None
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        err(f"{name}: 读取失败 -> {exc}")
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        err(f"{name}: JSON 格式错误 -> 第 {exc.lineno} 行第 {exc.colno} 列：{exc.msg}")
        return None


def check_sites(config_file: str, data: dict) -> None:
    sites = data.get("sites")
    if sites is None:
        warn(f"{config_file}: 没有 sites 字段")
        return
    if not isinstance(sites, list):
        err(f"{config_file}: sites 必须是数组")
        return
    if not sites:
        note(f"{config_file}: sites 为空；把自己站点加进去后，TVBox 里才会出现点播内容")
        return

    seen: set[str] = set()
    for index, site in enumerate(sites):
        prefix = f"{config_file}: sites[{index}]"
        if not isinstance(site, dict):
            err(f"{prefix} 必须是对象")
            continue
        for field in ("key", "name", "api"):
            if not isinstance(site.get(field), str) or not site.get(field, "").strip():
                err(f"{prefix}.{field} 不能为空")
        key = site.get("key")
        if isinstance(key, str):
            if key in seen:
                err(f"{prefix}.key 重复 -> {key}")
            seen.add(key)

        site_type = site.get("type", 0)
        if not isinstance(site_type, int) or site_type not in (0, 1, 3, 4):
            warn(f"{prefix}.type 不是常见值（0/1/3/4）-> {site_type!r}")

        api = site.get("api")
        if isinstance(api, str) and api.strip():
            if site_type == 3 and (api.startswith(("./", "../")) or api.lower().endswith((".js", ".py", ".jar"))):
                check_local_ref(config_file, f"sites[{index}].api", api)
            elif site_type in (0, 1, 4):
                if not is_remote(api):
                    warn(f"{prefix}.api 不是 http(s) 地址 -> {api}")
                if site_type == 1 and not re.search(r"(/api\.php|/provide/vod|/vod|maccms|/api)", api, re.I):
                    note(f"{prefix}.api 看起来不像常见的 CMS JSON 接口，请确认 -> {api}")

        ext = site.get("ext")
        if isinstance(ext, str) and ext.startswith(("./", "../")):
            check_local_ref(config_file, f"sites[{index}].ext", ext, required=False)

        jar = site.get("jar")
        if isinstance(jar, str) and jar.startswith(("./", "../")):
            check_local_ref(config_file, f"sites[{index}].jar", jar)


def check_lives(config_file: str, data: dict) -> None:
    lives = data.get("lives")
    if lives is None:
        return
    if not isinstance(lives, list):
        err(f"{config_file}: lives 必须是数组")
        return
    if not lives:
        warn(f"{config_file}: lives 为空")
        return
    for index, live in enumerate(lives):
        prefix = f"{config_file}: lives[{index}]"
        if not isinstance(live, dict):
            err(f"{prefix} 必须是对象")
            continue
        if not isinstance(live.get("name"), str) or not live.get("name", "").strip():
            err(f"{prefix}.name 不能为空")
        if "url" in live and live["url"]:
            check_local_ref(config_file, f"lives[{index}].url", live["url"])
        elif "groups" in live:
            if not isinstance(live["groups"], list) or not live["groups"]:
                err(f"{prefix}.groups 必须是非空数组")
        else:
            err(f"{prefix} 需要 url 或 groups")


def check_vod_config(name: str) -> None:
    data = load_json(name)
    if not isinstance(data, dict):
        if data is not None:
            err(f"{name}: 顶层必须是 JSON 对象")
        return

    check_sites(name, data)
    check_lives(name, data)

    spider = data.get("spider")
    if isinstance(spider, str) and spider.strip() and not is_remote(spider):
        check_local_ref(name, "spider", spider)

    parsers = data.get("parses")
    if parsers is not None and not isinstance(parsers, list):
        err(f"{name}: parses 必须是数组")


def check_depot(name: str, key: str, name_field: str, url_field: str) -> None:
    data = load_json(name)
    if not isinstance(data, dict):
        if data is not None:
            err(f"{name}: 顶层必须是 JSON 对象")
        return
    entries = data.get(key)
    if not isinstance(entries, list):
        err(f"{name}: {key} 必须是数组")
        return
    if not entries:
        err(f"{name}: {key} 不能为空")
        return
    for index, entry in enumerate(entries):
        prefix = f"{name}: {key}[{index}]"
        if isinstance(entry, str):
            entry = {name_field: entry, url_field: entry}
            warn(f"{prefix} 是字符串；部分客户端只接受对象写法")
        if not isinstance(entry, dict):
            err(f"{prefix} 必须是对象")
            continue
        if not isinstance(entry.get(name_field), str) or not entry.get(name_field, "").strip():
            err(f"{prefix}.{name_field} 不能为空")
        url = entry.get(url_field)
        if not isinstance(url, str) or not url.strip():
            err(f"{prefix}.{url_field} 不能为空")
            continue
        if is_remote(url):
            pass
        elif str(url).startswith(("./", "../")):
            check_local_ref(name, f"{key}[{index}].{url_field}", url)
        else:
            err(f"{prefix}.{url_field} 不是 http(s) 地址或相对路径 -> {url}")


def check_placeholders() -> None:
    for name in JSON_FILES:
        path = ROOT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8-sig")
        found = [token for token in JSON_PLACEHOLDERS if token in text]
        if found:
            warn(
                f"{name}: 仍有占位符 {', '.join(found)}；"
                "运行 python3 scripts/setup.py --user 你的GitHub用户名 后多仓地址才能用"
            )


def check_live_txt() -> None:
    path = ROOT / "live" / "live.txt"
    if not path.is_file():
        err("live/live.txt: 文件不存在")
        return
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as exc:
        err(f"live/live.txt: 读取失败 -> {exc}")
        return

    group_count = 0
    channel_count = 0
    url_pattern = re.compile(r"^(https?|rtmp|rtsp|rtp|udp|rtm)://", re.I)
    settings_prefixes = ("ua=", "referer=", "origin=", "parse=", "click=", "header=", "format=", "forceKey=")

    for line_no, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        if line.endswith("#genre#"):
            group_count += 1
            if not line[: -len("#genre#")].strip():
                err(f"live/live.txt 第 {line_no} 行：分组名不能为空")
            continue
        if line.startswith("#"):
            continue
        if line.lower().startswith(settings_prefixes):
            continue
        if "," not in line:
            err(f"live/live.txt 第 {line_no} 行：频道行应为“名称,地址”")
            continue
        channel_name, channel_url = line.split(",", 1)
        if not channel_name.strip():
            err(f"live/live.txt 第 {line_no} 行：频道名不能为空")
        channel_url = channel_url.strip()
        if not channel_url:
            err(f"live/live.txt 第 {line_no} 行：频道地址不能为空")
        elif not url_pattern.match(channel_url):
            warn(f"live/live.txt 第 {line_no} 行：地址看起来不是流媒体地址 -> {channel_url}")
        channel_count += 1

    if group_count == 0:
        warn("live/live.txt: 没有找到 #genre# 分组")
    if channel_count == 0:
        err("live/live.txt: 没有找到任何频道")
    else:
        note(f"live/live.txt: {group_count} 个分组，{channel_count} 个频道")


def main() -> int:
    for filename in ("tvbox.json", "demo.json"):
        check_vod_config(filename)
    check_depot("index.json", "urls", "name", "url")
    check_depot("storehouse.json", "storeHouse", "sourceName", "sourceUrl")
    check_placeholders()
    check_live_txt()

    print("TVBox 仓库检查")
    print("=" * 40)
    for line in notes:
        print(f"[INFO] {line}")
    for line in warnings:
        print(f"[WARN] {line}")
    for line in errors:
        print(f"[ERROR] {line}")
    if errors:
        print(f"\n结果：发现 {len(errors)} 个错误。")
        return 1
    print(f"\n结果：通过。{len(warnings)} 条提醒。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
