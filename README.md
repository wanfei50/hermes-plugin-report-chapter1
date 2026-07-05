# report-chapter1

Hermes Agent 插件：生成立项报告 **第一章《企业概览》**（1.1 企业基本情况一览 + 1.2 企业历史沿革及大事件）。

基于 [Hermes 官方插件机制](https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins) 与 [Skill Bundle](https://hermes-agent.nousresearch.com/docs/guides/build-a-hermes-plugin) 实现，不修改 Hermes 核心代码。结构化取数优先走 [企查查 QCC MCP](https://agent.qcc.com/guide)，QCC 无覆盖字段用 `web_search`（Tavily）兜底。

## 功能

| 组件 | 说明 |
|------|------|
| 2 个 Skill | `企业基本情况一览`、`企业历史沿革及重大事件`（通过 `skills.external_dirs` 扫描） |
| 1 个 Skill Bundle | `/chapter1` 斜杠命令，单轮连贯执行 |
| QCC MCP | company / risk / operation / ipr / executive 五类服务 |
| 输出 | `./output/Chapter1_企业概览_{公司名}_{日期}.md` |

本次范围 **不含 1.3 优劣势整体分析**（依赖其他章节数据）。

## 前置条件

- [Hermes Agent](https://hermes-agent.nousresearch.com/) 已安装（建议 v0.18+）
- Git（用于 `hermes plugins install`）
- 企查查 API Key：[agent.qcc.com/guide](https://agent.qcc.com/guide)
- Tavily API Key：[tavily.com](https://tavily.com)（web_search 兜底）
- 可用的 LLM 提供商（如 MiniMax、OpenRouter 等）

## 安装（其他用户）

### 方式一：从 GitHub 安装（推荐）

将本仓库推到 GitHub 后，其他用户执行：

```bash
# 仓库根目录即插件目录（含 plugin.yaml）
hermes plugins install <你的GitHub用户名>/hermes-plugin-report-chapter1 --enable
```

若插件在仓库子目录，使用子路径语法：

```bash
hermes plugins install <owner>/<repo>/hermes-plugin-report-chapter1 --enable
```

安装时会提示填写 `QCC_API_KEY`、`TAVILY_API_KEY`（写入 `~/.hermes/.env`）。

### 方式二：手动复制

```bash
# Windows
xcopy /E /I hermes-plugin-report-chapter1 %USERPROFILE%\.hermes\plugins\report-chapter1

# macOS / Linux
cp -r hermes-plugin-report-chapter1 ~/.hermes/plugins/report-chapter1
```

然后执行：

```bash
hermes plugins enable report-chapter1 --no-allow-tool-override
```

## 安装后配置（必做）

插件安装后还需 **3 步配置**，才能让 `/chapter1` 正常工作。

### 步骤 1：运行插件 setup

```bash
hermes report-chapter1 setup
```

该命令会把 `skill-bundles/chapter1-企业概览.yaml` 复制到 `~/.hermes/skill-bundles/`，并检查当前配置缺项。

### 步骤 2：合并 config.yaml

把本仓库中的 [`config.snippet.yaml`](./config.snippet.yaml) 合并进 `~/.hermes/config.yaml`。

需要新增或确认的配置项：

| 配置路径 | 作用 |
|----------|------|
| `plugins.enabled` | 包含 `report-chapter1`（第三方插件默认不加载） |
| `skills.external_dirs` | 包含 `${HERMES_HOME}/plugins/report-chapter1/skills`，供 Skill Bundle 发现技能 |
| `mcp_servers.qcc-company` 等 5 项 | 企查查 MCP HTTP 端点（见 snippet） |
| `mcp_servers.qcc-history` | 可选；需单独授权，默认 `enabled: false` |

也可直接编辑：

```bash
hermes config edit
```

### 步骤 3：设置环境变量

在 `~/.hermes/.env` 中添加：

```env
QCC_API_KEY=你的企查查API密钥
TAVILY_API_KEY=你的Tavily密钥
```

## 验证

```bash
hermes report-chapter1 doctor          # 检查插件 + 配置
hermes mcp test qcc-company            # 验证 QCC 连通
hermes bundles show chapter1-企业概览  # 确认 Skill Bundle 已注册
hermes plugins list                    # 确认 report-chapter1 为 enabled
```

## 使用

在 Hermes CLI 或 Web UI 中：

```text
/chapter1 宁德时代新能源科技股份有限公司
```

报告将写入当前工作目录下的 `output/` 文件夹。

一次性命令示例（MiniMax 中国端点）：

```bash
hermes chat --provider minimax-cn --model MiniMax-M2.7 -q "/chapter1 宁德时代新能源科技股份有限公司"
```

## 更新与卸载

```bash
hermes plugins update report-chapter1   # 从 Git 拉取最新版
hermes plugins disable report-chapter1  # 禁用
hermes plugins remove report-chapter1   # 卸载插件目录
```

卸载后请手动删除（如不再需要）：

- `~/.hermes/skill-bundles/chapter1-企业概览.yaml`
- `config.yaml` 中本插件相关的 `mcp_servers`、`skills.external_dirs`、`plugins.enabled` 条目

## 仓库结构

```
hermes-plugin-report-chapter1/     # 仓库根 = 插件根（hermes plugins install 要求）
├── plugin.yaml                    # 插件清单（含 requires_env）
├── __init__.py                    # register(ctx)：注册 CLI（skills 由 external_dirs 扫描）
├── cli.py                         # hermes report-chapter1 setup|doctor
├── config.snippet.yaml            # 需合并到 ~/.hermes/config.yaml 的配置片段
├── after-install.md               # 安装后 Hermes 自动展示的指引
├── skill-bundles/
│   └── chapter1-企业概览.yaml      # setup 时复制到 ~/.hermes/skill-bundles/
└── skills/
    ├── 企业基本情况一览/SKILL.md
    └── 企业历史沿革及重大事件/SKILL.md
```

## 发布到 GitHub 供他人下载

1. 在本目录初始化 Git 仓库并推送：

   ```bash
   cd hermes-plugin-report-chapter1
   git init
   git add .
   git commit -m "feat: initial report-chapter1 plugin release"
   git remote add origin https://github.com/<你的用户名>/hermes-plugin-report-chapter1.git
   git push -u origin main
   ```

2. 告知用户安装命令：

   ```bash
   hermes plugins install <你的用户名>/hermes-plugin-report-chapter1 --enable
   hermes report-chapter1 setup
   ```

3. （可选）在 [Nous Research Discord #plugins-skills-and-skins](https://discord.gg/nousresearch) 频道宣传你的插件（见[官方插件开发指南](https://hermes-agent.nousresearch.com/docs/guides/build-a-hermes-plugin)）。

## 字段覆盖说明

| 字段 | 主要来源 | 兜底 |
|------|----------|------|
| 企业照面/属性/上市/财务 | QCC `mcp_qcc_company_*` | — |
| 近 5 年市值涨幅 | — | `web_search` |
| 主体信用评级 | — | `web_search` |
| 上市/增发/并购事件 | QCC + `web_search` 公告叙事 | — |
| 国央企持股变动 | QCC `get_shareholder_info` | `web_search` |

## 参考文档

- [Build a Hermes Plugin](https://hermes-agent.nousresearch.com/docs/guides/build-a-hermes-plugin)
- [Plugins 用户指南](https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins)
- [MCP 配置](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)
- [企查查 MCP 接入指南](https://agent.qcc.com/guide)

## 许可证

按项目需要自行添加 LICENSE 文件。
