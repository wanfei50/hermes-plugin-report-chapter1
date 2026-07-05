"""report-chapter1 — Hermes 立项报告 Chapter1（企业概览）插件。

技能文件位于 skills/ 子目录，通过 config.yaml 的 skills.external_dirs 被
Skill Bundle 扫描发现（目录名即 skill 名，支持中文）。

注意：ctx.register_skill() 仅接受 [a-zA-Z0-9_-]+ 名称，无法注册中文 skill 名，
因此本插件不调用 register_skill，执行入口完全依赖官方 Skill Bundle（/chapter1）。

安装后运行：hermes report-chapter1 setup
"""

import importlib.util
from pathlib import Path


def _load_cli_module():
    cli_path = Path(__file__).parent / "cli.py"
    spec = importlib.util.spec_from_file_location("report_chapter1_cli", cli_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"无法加载 {cli_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def register(ctx):
    cli = _load_cli_module()
    ctx.register_cli_command(
        name="report-chapter1",
        help="立项报告 Chapter1 插件：安装 Skill Bundle、检查配置",
        setup_fn=cli.register_cli,
        handler_fn=cli._dispatch,
    )
