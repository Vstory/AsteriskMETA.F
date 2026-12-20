#!/usr/bin/env python3
"""CI 专用：把工作区改成 fork 的显示身份。

上游 main 与本仓库逐字一致 ⇒ 桌面名、关于页、VPN 会话名只在构建期改写工作区，一行都不落库。
User-Agent 与产物名（EXPECT_LABEL）保持上游口径，不在这里动。

    python3 .github/fork_edits/scripts/ci-fork-identity.py
    python3 .github/fork_edits/scripts/ci-fork-identity.py --dry-run
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]

LABEL = "AsteriskMETA.F"
FORK_REPO_URL = "https://github.com/Vstory/AsteriskMETA.F"

STRINGS_EN = "app/src/main/res/values/strings.xml"
STRINGS_ZH = "app/src/main/res/values-zh-rCN/strings.xml"
ABOUT = "app/src/main/kotlin/features/about/AboutComponents.kt"
VPN_CONFIG = "app/src/main/kotlin/engine/vpn/VpnMihomoConfig.kt"


def build_edits(label: str) -> list[tuple[str, str, str, int]]:
    return [
        # 桌面图标名，以及系统里所有引用 app_name 的显示（AndroidManifest 三处 android:label）
        (
            STRINGS_EN,
            '<string name="app_name">AsteriskMETA</string>',
            f'<string name="app_name">{label}</string>',
            1,
        ),
        (
            STRINGS_ZH,
            '<string name="app_name">AsteriskMETA</string>',
            f'<string name="app_name">{label}</string>',
            1,
        ),
        # 关于页入口文案。同一 section 内键按字母序排，about_fork_repository 排在 about_join_telegram 前
        (
            STRINGS_EN,
            '    <string name="about_join_telegram">Join our Telegram channel</string>',
            '    <string name="about_fork_repository">View fork repository on GitHub</string>\n'
            '    <string name="about_join_telegram">Join our Telegram channel</string>',
            1,
        ),
        (
            STRINGS_ZH,
            '    <string name="about_join_telegram">加入我们的 Telegram 频道</string>',
            '    <string name="about_fork_repository">在 GitHub 查看 Fork 仓库</string>\n'
            '    <string name="about_join_telegram">加入我们的 Telegram 频道</string>',
            1,
        ),
        (
            ABOUT,
            'private const val ProjectSourceUri = "https://github.com/Asterisk4Magisk/AsteriskMETA"',
            f'private const val ForkProjectName = "{label}"\n'
            f'private const val ForkRepositoryUri = "{FORK_REPO_URL}"\n'
            'private const val ProjectSourceUri = "https://github.com/Asterisk4Magisk/AsteriskMETA"',
            1,
        ),
        # 关于页顶部大字（ProjectInfo.PROJECT_NAME 同时喂 User-Agent，所以只换这里的引用）
        (
            ABOUT,
            "        projectName = ProjectInfo.PROJECT_NAME,",
            "        projectName = ForkProjectName,",
            1,
        ),
        (
            ABOUT,
            "                contentDescription = ProjectInfo.PROJECT_NAME,",
            "                contentDescription = ForkProjectName,",
            1,
        ),
        # 插在上游源码入口上面（关于页「其他」分组的第一行）
        (
            ABOUT,
            "        AboutLinkRow(\n"
            "            title = stringResource(R.string.about_view_source),",
            "        AboutLinkRow(\n"
            "            title = stringResource(R.string.about_fork_repository),\n"
            "            icon = Icons.Rounded.AccountTree,\n"
            "            onClick = { uriHandler.openUri(ForkRepositoryUri) },\n"
            "        )\n"
            "        AboutLinkRow(\n"
            "            title = stringResource(R.string.about_view_source),",
            1,
        ),
        # 系统 VPN 弹窗 / 网络详情里的会话名
        (VPN_CONFIG, '            sessionName = "AsteriskMETA",', f'            sessionName = "{label}",', 1),
    ]


# 改写完成后必须一处不剩的上游字面量 —— 锚点漂移会让脚本「成功」却没改到，门禁再报就晚了。
FORBIDDEN = {
    STRINGS_EN: ['<string name="app_name">AsteriskMETA</string>'],
    STRINGS_ZH: ['<string name="app_name">AsteriskMETA</string>'],
    ABOUT: [
        "projectName = ProjectInfo.PROJECT_NAME",
        "contentDescription = ProjectInfo.PROJECT_NAME",
    ],
    VPN_CONFIG: ['sessionName = "AsteriskMETA"'],
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    edits = build_edits(LABEL)
    misses: list[str] = []
    for rel, old, new, count in edits:
        path = REPO_ROOT / rel
        text = path.read_text(encoding="utf-8")
        hits = text.count(old)
        if hits != count:
            misses.append(f"{rel}: 锚点命中 {hits} 处，期望 {count} 处 → {old.splitlines()[0].strip()}")
            continue
        if not args.dry_run:
            path.write_text(text.replace(old, new, count), encoding="utf-8")

    if misses:
        print("::error::fork 显示身份注入锚点不匹配：", *misses, sep="\n  ", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"dry-run：{len(edits)} 个锚点全部命中（未改写）")
        return 0

    leftovers = [
        f"{rel}: {needle}"
        for rel, needles in FORBIDDEN.items()
        for needle in needles
        if needle in (REPO_ROOT / rel).read_text(encoding="utf-8")
    ]
    if leftovers:
        print("::error::注入后仍有上游字面量残留：", *leftovers, sep="\n  ", file=sys.stderr)
        return 1

    print(f"已改写为 fork 显示身份：{LABEL}（{len(edits)} 处）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
