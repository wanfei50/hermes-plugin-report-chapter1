# report-chapter1 安装后指引

插件已安装到 `~/.hermes/plugins/report-chapter1`。请按顺序完成以下步骤。

## 1. 运行 setup

```bash
hermes report-chapter1 setup
```

将 Skill Bundle 安装到 `~/.hermes/skill-bundles/chapter1-企业概览.yaml`。

## 2. 合并配置

编辑 `~/.hermes/config.yaml`，合并插件目录中的 `config.snippet.yaml`：

- `plugins.enabled` → 加入 `report-chapter1`
- `skills.external_dirs` → 加入 `${HERMES_HOME}/plugins/report-chapter1/skills`
- `mcp_servers` → 加入 5 个 QCC MCP server（`qcc-history` 可选）

```bash
hermes config edit
```

## 3. 环境变量

确认 `~/.hermes/.env` 已设置：

- `QCC_API_KEY` — 企查查 API Key
- `TAVILY_API_KEY` — Tavily 搜索 Key（web_search 兜底）

## 4. 验证

```bash
hermes report-chapter1 doctor
hermes mcp test qcc-company
hermes bundles show chapter1-企业概览
```

## 5. 使用

```text
/chapter1 公司名称
```

完整说明见仓库 [README.md](./README.md)。
