# 发布指南：mcodeforlegal marketplace

本文面向维护者与贡献者，说明本仓库作为 Claude Code / Kimi Code 插件 marketplace 的发布、版本管理、贡献流程，以及法律内容维护的特殊纪律。使用者安装说明见 [README.md](../README.md) 与下文第 1 节；架构与护栏体系见 [docs/architecture.md](architecture.md)。

## 1. 用户如何安装

仓库推送到 GitHub 后，用户有两种方式添加 marketplace：

```text
# 方式一：GitHub owner/repo 简写
/plugin marketplace add <owner>/mcodeforlegal

# 方式二：完整 git URL（等价，适用于自托管 Git 服务）
/plugin marketplace add https://github.com/<owner>/mcodeforlegal.git
```

添加后按需安装插件：

```text
/plugin install legal-core@mcodeforlegal
/plugin install contract-review-cn@mcodeforlegal
/plugin install litigation-cn@mcodeforlegal
```

要点：

- `legal-core` 是共享骨架（执业画像、guardrails、事项工作台、法条/案例/引用核验、数据源 connector），其余场景插件依赖它的契约，应建议用户**先装 legal-core**。
- marketplace 名 `mcodeforlegal` 来自 `.claude-plugin/marketplace.json` 的 `name` 字段，改名会破坏既有用户的 `@mcodeforlegal` 引用，视为破坏性变更。
- Kimi Code 支持同一套目录规范（`.claude-plugin/plugin.json`、`skills/*/SKILL.md`、`.mcp.json`），同一仓库无需额外适配。

## 2. 版本管理

仓库里有两层版本号，各司其职：

| 版本号 | 位置 | 含义 | 何时提升 |
| --- | --- | --- | --- |
| 插件版本 | `plugins/<name>/.claude-plugin/plugin.json` 的 `version` | 单个插件自身的版本 | 该插件内容有任何变更时 |
| marketplace 版本 | `.claude-plugin/marketplace.json` 的 `metadata.version` | 整个 marketplace 的发布版本 | 每次对外发布（含任何插件变更） |

同步规则：

1. **只改哪个插件，就升哪个插件的 `plugin.json` version**；未变更的插件版本号不动。
2. **每次发布必升 `metadata.version`**，提升幅度（major/minor/patch）取本次所有插件变更中最高的一档。
3. 对外打 tag 时使用 `v<metadata.version>`（如 `v0.2.0`），保证 tag、marketplace 版本一一对应，用户可按 tag 锁定版本。
4. 两层版本号独立演进，不要求相等。

语义化版本（semver）口径：

- **MAJOR**：破坏契约的变更——guardrails（G1–G12）语义变更、reviewer note 五行块契约变更、事项登记簿 `_log.yaml` schema 变更、插件或 skill 改名/删除、法域基线文件结构变更。
- **MINOR**：向后兼容的新增——新场景插件、新 skill、新数据源 connector、LEGAL_FRAMES 新增法域基线。
- **PATCH**：不改变行为的修正——文案、描述、风险条款库条目增补、示例修订。

**法律内容特例**：法规修订导致的基线文件更新（如 LEGAL_FRAMES 条文号变更、skill frontmatter 中 `legal_sources.effective_date` 更新）按 PATCH 处理，但必须在发布说明中单独列明，因为它改变下游审查结论的依据。

## 3. 发布检查清单

每次发布前逐项确认：

- [ ] `python scripts/validate-skills.py` 本地全绿（skill frontmatter 契约 + JSON manifest + marketplace 源目录完整性）。
- [ ] GitHub Actions `validate` workflow（`.github/workflows/validate.yml`）在 main 分支为绿：除上述校验外，还对仓库内所有 Python 脚本做语法检查。
- [ ] 变更插件的 `plugin.json` version 已按上节口径提升；`marketplace.json` 的 `metadata.version` 已提升。
- [ ] 插件清单同步：`marketplace.json` 的 `plugins` 列表与 README/安装说明中的插件清单一致，新增插件两边都已登记。
- [ ] 新增第三方参考、代码片段或数据已在 [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) 登记，且许可证与 Apache-2.0 兼容。
- [ ] 新增/变更 skill 的 `metadata.last_reviewed` 已刷新为发布当天（`YYYY-MM-DD`）。
- [ ] 涉及法规引用的变更已按第 6 节完成 statute-verify 复核与 currency-watch 刷新。
- [ ] 相关 `docs/` 文档已同步更新。

## 4. 本地开发循环

开发 skill 时不需要走 GitHub 发布流程，两种本地方式：

```text
# 方式一：单插件直接加载（改完即测，最快）
claude --plugin-dir ./plugins/legal-core

# 方式二：本地路径添加 marketplace（测试完整安装链路）
/plugin marketplace add /path/to/mcodeforlegal
/plugin install contract-review-cn@mcodeforlegal
```

注意事项：

- 方式二安装的是添加时刻的副本，**修改仓库文件后需要重新 install（或重启会话）才会生效**；调试单个插件时优先用方式一。
- 提交前必跑 `python scripts/validate-skills.py`，与 CI 完全同源，本地不过则 CI 一定不过。
- 商业数据源（北大法宝）为 opt-in：未运行 `enable_pkulaw.py` 启用时自动降级到免费层——这正是测试降级行为的方式，不需要额外 mock。

## 5. 贡献指南要点

### 新 skill 的 frontmatter 规范

校验脚本（`scripts/validate-skills.py`）强制以下契约，CI 不通过即不可合并：

```yaml
---
name: my-new-skill            # 必填，kebab-case，必须与 skill 目录名完全一致
description: >-               # 必填，至少 50 字符；写清"什么时候该用我"
  当用户……时使用。……（触发场景是 skill 被路由命中的唯一依据，
  务必包含同义说法与典型用户话术。）
user-invocable: false         # 仅库 skill（由路由器加载、不直接面向用户）设置
metadata:
  legal_frame: cn-mainland    # 必填之一，须在合法值清单内（cn-mainland 等法域标识）
  legal_sources: [{name: 中华人民共和国民法典, effective_date: '2021-01-01'}]
  last_reviewed: '2026-08-19' # 可选；若写必须 YYYY-MM-DD
---
```

- `metadata.legal_frame` 必须在校验脚本认可的法域标识清单内；skill 不写法域分支，法域差异收敛到 `LEGAL_FRAMES/` 基线文件。
- `metadata.legal_sources` 声明该 skill 依赖的法规及其施行日期，须真实有效（见第 6 节）。
- 所有 JSON manifest（`marketplace.json`、`plugin.json`、`.mcp.json`、`hooks.json`）必须能解析，marketplace 中登记的每个插件源目录必须存在且含 `.claude-plugin/plugin.json`——这些同样由校验脚本覆盖。

### 原创性要求

- skill 文本（SKILL.md、references、风险条款库、模板）必须是**原创写作**。不接受从其他插件仓库、prompt 集合、书籍或付费律所模板中整段搬运的内容，无论是否标注来源。
- 借鉴了第三方项目（如 anthropics/claude-for-legal 的骨架设计）时，在 `THIRD_PARTY_NOTICES.md` 登记来源与许可证。
- 示例当事人、示例条款一律虚构并显式标注（参见 `examples/` 下的演示事项）。

### License 兼容红线

- 本仓库以 [Apache-2.0](../LICENSE) 发布。**不接收 AGPL（以及 GPL 等 copyleft 许可证）代码的搬运或改写**——这会污染整个仓库的分发条款。
- 可接受的第三方素材许可证：MIT、BSD、Apache-2.0、CC-BY 及同等宽松条款，且必须登记。
- **不爬取中国裁判文书网**，也不接收以此方式获取的数据或衍生内容；案例信息一律来自官方或商业授权渠道（见 README「数据源」红线）。

## 6. 法律内容维护纪律

法律内容的准确性是本插件集的生命线，以下纪律不可妥协：

1. **法规更新联动**：法规修订、废止或新法施行时，必须同步更新三处——`LEGAL_FRAMES/` 对应法域基线文件、依赖该法规的 skill frontmatter（`legal_sources.effective_date`）、以及 `plugins/legal-core/references/currency-watch.md` 中对应条目的 **Last verified** 日期（核验通过的当天日期）。
2. **currency-watch 复核周期**：清单内法规引用前先检查 Last verified 距今是否超过清单建议复核周期（默认 90 天），超期必须经 statute-verify 重新核验并刷新日期；高频变动法规被实际引用核验后，同样刷新其 Last verified。
3. **条文号必须复核**：任何写入 skill、基线文件或示例的条文号、条文原文，合并前必须经 `statute-verify` 流程核验（标识符优先、多信号打分、三级置信输出），不接受"凭记忆写的条文"。
4. **编造条文零容忍**：包含虚构、拼凑或无法溯源条文的 PR 一律拒收，并在 review 中明确指出——这与 `[CITE:__]` 占位符禁止编造、citation-audit 清零的运行时纪律是同一原则在贡献流程上的延伸。
5. **last_reviewed 诚实刷新**：只有真正复核过内容（而非机械改日期）时才能刷新 `metadata.last_reviewed`；法规环境有变但未及复核的，保持旧日期并开 issue 跟踪。

## 7. 数据源凭证说明

- **仓库零凭证原则**：任何 token、账号、密钥、cookie 一律不得提交到仓库（包括文档示例与历史提交）。`.mcp.json` 一律以环境变量引用凭证，如北大法宝的 `"Authorization": "Bearer ${PKULAW_TOKEN}"`。
- **PKULAW_SERVICE_ID / PKULAW_TOKEN**：北大法宝官方 HTTP MCP 的服务标识与访问凭证，由使用者自行申请并在自己的环境中设置；随后运行 `python plugins/legal-core/scripts/enable_pkulaw.py`（握手验证通过才把 connector 写入 `.mcp.json`，且只写 `${PKULAW_TOKEN}` 变量引用）；凭证失效时 `enable_pkulaw.py --disable` 移除。未启用时所有功能降级到免费层（flk 国家法律法规数据库等），输出中标注来源缺口。
- **flk（国家法律法规数据库）**：内置 stdio connector，免费、无需凭证，是降级链路的底座。
- **聚法**：可选 MCP，用户自备账号与授权，仓库不内置任何接入凭证。
- **CI 不依赖凭证**：`validate-skills.py` 只做静态结构与契约校验，不触达任何数据源；任何需要真实凭证才能通过的检查都不允许进入 CI。
