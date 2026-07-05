"""CLI helpers for report-chapter1 plugin setup and health checks."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import yaml

PLUGIN_DIR = Path(__file__).parent
BUNDLE_NAME = "chapter1-企业概览.yaml"


def _hermes_home() -> Path:
    return Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))


def _config_path() -> Path:
    return _hermes_home() / "config.yaml"


def _copy_skill_bundle() -> Path:
    src = PLUGIN_DIR / "skill-bundles" / BUNDLE_NAME
    if not src.exists():
        raise FileNotFoundError(f"缺少内置 Skill Bundle：{src}")
    dst_dir = _hermes_home() / "skill-bundles"
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / BUNDLE_NAME
    shutil.copy2(src, dst)
    return dst


def _load_config() -> dict:
    path = _config_path()
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _check_config(cfg: dict) -> list[str]:
    issues: list[str] = []
    mcp = cfg.get("mcp_servers") or {}
    required_mcp = [
        "qcc-company",
        "qcc-risk",
        "qcc-operation",
        "qcc-ipr",
        "qcc-executive",
    ]
    for name in required_mcp:
        if name not in mcp:
            issues.append(f"config.yaml 缺少 mcp_servers.{name}")
        elif mcp[name].get("enabled") is False:
            issues.append(f"mcp_servers.{name} 被禁用")

    ext_dirs = (cfg.get("skills") or {}).get("external_dirs") or []
    plugin_skills = "${HERMES_HOME}/plugins/report-chapter1/skills"
    if plugin_skills not in ext_dirs:
        issues.append(
            "config.yaml 的 skills.external_dirs 未包含 "
            f'"{plugin_skills}"'
        )

    enabled = (cfg.get("plugins") or {}).get("enabled") or []
    if "report-chapter1" not in enabled:
        issues.append('plugins.enabled 未包含 "report-chapter1"')

    if not os.environ.get("QCC_API_KEY"):
        issues.append("~/.hermes/.env 未设置 QCC_API_KEY")
    if not os.environ.get("TAVILY_API_KEY"):
        issues.append("~/.hermes/.env 未设置 TAVILY_API_KEY（web_search 兜底将不可用）")

    bundle_path = _hermes_home() / "skill-bundles" / BUNDLE_NAME
    if not bundle_path.exists():
        issues.append(f"Skill Bundle 未安装：{bundle_path}")

    return issues


def cmd_setup(_args) -> None:
    """Copy skill bundle and print remaining manual config steps."""
    dst = _copy_skill_bundle()
    print(f"✓ 已安装 Skill Bundle → {dst}")
    print()
    print("请将 config.snippet.yaml 中的片段合并到 ~/.hermes/config.yaml：")
    print(f"  {PLUGIN_DIR / 'config.snippet.yaml'}")
    print()
    print("然后执行：")
    print("  hermes plugins enable report-chapter1 --no-allow-tool-override")
    print("  hermes mcp test qcc-company")
    print("  hermes bundles show chapter1-企业概览")
    print()
    issues = _check_config(_load_config())
    if issues:
        print("当前仍有待完成项：")
        for item in issues:
            print(f"  - {item}")
    else:
        print("✓ 配置检查通过，可直接运行：")
        print("  hermes chat")
        print("  /chapter1 宁德时代新能源科技股份有限公司")


def cmd_doctor(_args) -> None:
    """Validate plugin install and configuration."""
    issues = _check_config(_load_config())
    if issues:
        print("发现问题：")
        for item in issues:
            print(f"  ✗ {item}")
        print()
        print("运行 `hermes report-chapter1 setup` 可安装 Skill Bundle 并查看修复指引。")
        sys.exit(1)
    print("✓ report-chapter1 插件配置正常")


def register_cli(subparser) -> None:
    subs = subparser.add_subparsers(dest="report_chapter1_command")
    subs.add_parser("setup", help="安装 Skill Bundle 并输出配置指引")
    subs.add_parser("doctor", help="检查插件与依赖配置是否就绪")
    subparser.set_defaults(func=_dispatch)


def _dispatch(args) -> None:
    cmd = getattr(args, "report_chapter1_command", None)
    if cmd == "setup":
        cmd_setup(args)
    elif cmd == "doctor":
        cmd_doctor(args)
    else:
        subparser = args.subparser  # type: ignore[attr-defined]
        subparser.print_help()
