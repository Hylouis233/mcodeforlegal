# mcodeforlegal 示例

本目录提供可照抄的示例，演示 mcodeforlegal 插件集的事项工作台约定在真实使用中的样子。**所有示例内容均为虚构的教学演示：当事人、条款、审查结论均为编造，不构成、也不应被当作法律意见。**

## demo-matter/：标准事项工作区骨架

`demo-matter/` 演示 `matter-workspace` skill（legal-core）定义的「目录即台账」约定：

```text
demo-matter/
└── matters/
    ├── _log.yaml                      # 事项登记簿（总账）：id/slug/title/type/parties/status/opened/updated/notes
    └── 2026-001-nda-review/           # 每个事项一个目录，slug 与登记簿一致
        ├── intake.md                  # 立案记录（创建后只追加勘误，不覆盖）
        └── drafts/                    # 过程稿与外发版本，<文档名>-vN.md 递增
            └── review-memo-v1.md
```

真实使用中还会有 `notes.md`（追加制跟进笔记）与 `evidence/`（原始材料，只进不出），本骨架从简。

包含三份演示文件：

- `_log.yaml` —— 两条示例登记（一个 open 的 NDA 审查事项、一个 closed 的咨询事项），演示登记簿 schema 与状态流转。
- `intake.md` —— 示例立案记录，当事人为虚构的「甲科技（示例）有限公司」，演示时效提醒、当事人、事项背景、管辖与法域、待办、勘误记录各节。
- `drafts/review-memo-v1.md` —— 示例 NDA 审查 memo 骨架，演示 `nda-review` skill 的输出契约：G4 保密标头、reviewer note 五行块（来源/已读/标记/时效/使用前注意）、三色分桶标记项表（法律风险轴 × 商业摩擦轴）、`[CITE:__]` 引用占位符，以及按后果门展开的下一步决策树。

## 完整走查路径：从执业画像到审查产物

以下是一次标准使用链路（对应 README「快速开始」的展开）：

1. **安装插件**：`/plugin marketplace add` 本仓库后安装 `legal-core`，按需加 `contract-review-cn`、`litigation-cn`（见 [docs/publishing.md](../docs/publishing.md) 第 1 节）。
2. **执业画像（只做一次）**：运行 `/legal-core:cold-start-interview`，结构化访谈生成散文体画像写入工作区 `CLAUDE.md`。画像有 `[填空]` 残留时，多数 skill 会拒绝推进——这是护栏，不是故障。
3. **立案建档**：对 Claude 说「登记这个合同审查事项」（或运行 matter-workspace intake）：确认事项名、类型、当事人、关键日期后，生成 `matters/_log.yaml` 条目与 `matters/<slug>/intake.md`，格式同本示例。时效类日期必须登记；无法确定起算点的标 `[需复核]`。
4. **合同审查**：运行 `/contract-review-cn:review path/to/contract.docx`：路由器识别合同类型为 NDA 后加载 `nda-review`，依次走过场——matter 上下文检查（把产物挂到该事项 drafts/ 下）、产物去向检查（内部版/外发 Quiet mode 双版本）、立场判定（披露方/接收方/双方互负）、playbook 加载（立场未经律师审定时单份合同最高 🟡）、Scope check（藏条款必现形）、六类清单逐项比对、三色分桶。
5. **审查产物落盘**：memo 按 `drafts/review-memo-v1.md` 的模板生成，版本号 `-v1`、`-v2` 递增；已外发的版本永不覆盖。
6. **引用核验清零**：memo 外发前必须过 `citation-audit`（G10）——所有 `[CITE:__]` 占位符要么经 `statute-verify` 核验通过并以 `[已确认—日期]` 填入，要么删除；FAIL 状态不得外发。条文原文需要核验的走 `statute-verify`（标识符优先、多信号打分、三级置信）。
7. **跟进与结项**：每轮谈判/修改用 matter-workspace update 追加 `notes.md` 并刷新登记簿 `updated`；事项了结后 close 生成结项小结，状态改 `closed`，目录保留原位供检索。

日常纪律（与示例文件中的批注一致）：

- 登记簿 id 递增不复用，`status` 只能是 open/pending/closed，历史条目不删除；
- intake.md 与 notes.md 只追加不修改，更正走勘误区/新条目；
- memo 含本方 playbook 立场与底线，去向不明时按仅内部版处理，并注明「未经确认不得外发」。
