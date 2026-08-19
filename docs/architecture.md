# mcodeforlegal 架构设计

本文档描述 mcodeforlegal 插件集的设计原则、核心机制与核验引擎。阅读对象：插件维护者与贡献者。

> 本工具不构成法律意见；所有产物需执业律师复核后方可使用。

---

## 1. 设计原则

### 1.1 SKILL.md 唯一知识载体

每个能力的全部领域知识（流程、检查清单、模板、红线）都写在该 skill 的 `SKILL.md` 里。不在代码里埋领域逻辑，不在多个文件间复制同一段知识——改知识 = 改一个 SKILL.md。脚本只做确定性机械操作（解析、扫描、格式化），不做法律判断。

### 1.2 Playbook 驱动

skill 是 **playbook（操作手册）**，不是法律意见的化身：

- skill 本身**零实体法律立场**——不预设「这条款该接受还是该拒绝」。
- 立场来自用户的**执业画像**（cold-start interview 生成的散文体 `CLAUDE.md`）：代表甲方还是乙方、风险偏好、可接受条款边界。
- 模板中的 `[填空]` 占位未填写时，**拒绝服务**并提示用户补全，绝不由模型猜测补全。

### 1.3 Guardrails canonical 单点

全部护栏（不构成法律意见声明、复核义务、红线行为清单）集中维护在 `legal-core/CLAUDE.md` 的 guardrails 一节。其他插件引用而非复制该节；**任何冲突以该节为准（canonical）**。改护栏只改一处，避免多副本漂移。

### 1.4 来源标注 = provenance，不是 confidence

所有引用标注只回答「这条信息从哪来」（来源、检索时间、时效状态），**不输出「模型对此有多大把握」式的置信度话术**。理由：语言模型的自评置信度不可信，而 provenance 可核查、可追责。需要表达不确定性时，用结构化状态（现行有效/已修订/未检出）而非百分比。

### 1.5 Human gate 多层

在三个层级设置人工门控，而非只在最后笼统提示「请律师复核」：

1. **路由确认门**：路由器分发任务类型后，先向用户确认分类再执行（分错类 = 用错检查清单）。
2. **后果动作门**：凡产生法律后果的动作（发函、定稿意见、对外提交）执行前显式确认。
3. **发出前引用核验门**：任何产物对外发出前，citation-audit 必须清零（无未核验的 `[CITE:__]` 占位）。

### 1.6 护栏在 prompt 层

`hooks.json` 为**空壳**（仅保留结构占位），不在 hooks 里写强制拦截逻辑。原因：确定性拦截一旦误伤无法被专业判断覆盖，而法律场景恰恰需要专业判断覆盖规则。护栏通过 prompt（CLAUDE.md + SKILL.md）实现，配合 human gate 保证执行。

---

## 2. 核心机制

### 2.1 Cold-start interview → 散文体画像

首次使用运行 `cold-start-interview`：结构化访谈（执业领域、客户类型、常代表哪一方、风险偏好、输出格式偏好）→ 生成**散文体**执业画像写入项目 `CLAUDE.md`。散文体而非字段表，是因为立场有语境，「代表乙方但对数据条款从紧」这类复合立场只有散文能装下。画像可随时重访谈更新。

### 2.2 路由器 skill + 库 skill

- **路由器 skill**（如 `contract-review-cn:review`）：识别任务类型，经路由确认门后分发到对应库 skill。
- **库 skill**（如 NDA 审查、买卖合同审查）：`user-invocable: false`，不可被用户直接调用，只能由路由器分发。保证入口唯一、检查清单与合同类型不错配。

### 2.3 三色风险分桶

审查发现按 🟢🟡🔴 三桶归类：

- 🔴 **红线**：触及执业画像中的不可接受立场（如无限责任、排他性不可撤销授权），必须改。
- 🟡 **需关注**：有风险但可谈判/可管理，给出修改建议与谈判要点。
- 🟢 **可接受**：**必须基于律师审定立场**（画像中明确可接受，或本次经用户确认）方可放行；模型不得自行将条款归绿桶。

### 2.4 双轴严重度

每个发现按两个轴评估：**法律风险**（无效/可撤销/责任敞口）× **商业摩擦**（谈判成本、对方接受概率、交易节奏影响）。两轴正交：某些法律风险低但商业摩擦高的条款（如过度严格的保密期限）同样值得标记，避免「合法但谈不成」。

### 2.5 Reviewer note 五行块

每个发现附五行结构化块，供复核律师快速判断：

```
来源：条款位置 / 法条 / 案例（provenance）
已读：模型实际读到的原文片段
标记：发现的问题与归类（🟢🟡🔴 + 双轴）
时效：引用法条的核验状态（现行有效/已修订/未核验）
使用前注意：复核要点与待确认事项
```

### 2.6 [CITE:__] 占位与 citation-audit

- 模型**禁止编造**引用。需要引用而未核验时，只能写 `[CITE:__]` 占位符。
- `citation-audit` 在产物发出前扫描全文：存在任何 `[CITE:__]` 即阻断发出流程，逐条核验后清零。
- 编造引用（看似真实的假条号/假案号）按最高严重度处理，写入 verification-log。

### 2.7 verification-log.md 机构记忆

每个事项目录维护 `verification-log.md`：每次核验的来源、时间、结果、操作者。同一法条在同一事项中已核验且在有效期内的，可直接引用日志而不重复检索——核验结果沉淀为机构记忆，而非每次会话从零开始。

### 2.8 三段式红线

发现的问题按处置方式分三段：

- **blocks**：命中即停止流程（如：非律师用户试图绕过 UPL 门控发函、合同含明确无效条款仍要求出具「有效」意见）。不可补救，只能停止并报告。
- **work-but-ships**：可继续工作但产物带标注发出（如：免费层数据源未覆盖某地方性法规），必须注明来源缺口与**补救时限**（如在复核前补查北大法宝）。
- **FYI**：仅记录（如：画像信息与本次任务类型不完全匹配），不阻断。

### 2.9 法域五步识别

1. 用户声明或画像默认法域；
2. 文件内容线索（准据法条款、管辖条款、当事人主体类型）；
3. LEGAL_FRAMES 基线匹配；
4. **向用户确认**（法域判断错误代价极高，必须确认）；
5. 锁定 `legal_frame` 并加载对应基线，写入事项记录。

### 2.10 UPL 门控

UPL（Unauthorized Practice of Law，非律师执业）门控：

- 识别用户身份：执业律师 / 企业法务 / 其他（非律师）。
- 非律师用户在触发**法律后果动作**（对外发函、签署意见、提交文件）前，须显式确认「我理解本产物不构成法律意见，且需律师复核」。
- 系统同时生成**律师 brief**（事项摘要、待复核清单、风险提示），并建议转介执业律师。
- 律师/法务用户记录身份后经后果动作门正常放行。

---

## 3. 核验引擎

statute-verify / case-verify / citation-audit 共用同一套引擎骨架（与 openscience 的 bibverify 体系同构）：

1. **标识符优先**：先按最强标识符精确检索（法条：法规名+条文号；案例：案号），不用模糊语义搜索碰运气。
2. **多信号打分**：标识符命中后，用辅助信号交叉验证（标题匹配、施行日期、时效状态字段、发文机关），多信号一致才采信。
3. **三级置信输出**：
   - `verified` — 权威来源命中且信号一致；
   - `uncertain` — 部分命中或信号冲突，必须人工复核；
   - `not_found` — 未检出，按「不可引用」处理（宁可缺引，不可错引）。
4. **失败结构化**：核验失败输出结构化原因（来源不可达 / 标识符未命中 / 信号冲突 / 数据缺口），不写自由文本借口，便于下游分流处理。
5. **非破坏性**：核验失败只标注、不删除原文内容；产物由人与律师决定如何处置。

时效核验输出四态：**现行有效 / 已修订 / 已废止 / 尚未生效**，全部写入 verification-log。

---

## 4. 数据源三层策略

| 层 | 内容 | 接入 | 降级行为 |
| --- | --- | --- | --- |
| **免费层**（默认） | 国家法律法规数据库 flk.npc.gov.cn | 内置 stdio connector，开箱即用 | 不可用时显式报 `source_unavailable`，不得当作阴性结论 |
| **商业层**（增强，opt-in） | 北大法宝官方 MCP、聚法 MCP | `enable_pkulaw.py` 握手验证通过后写入 `.mcp.json`（`${PKULAW_TOKEN}` 变量引用）；用户自备授权 | 未启用或凭证失效即不启用，降级到免费层，输出**标注来源缺口**（work-but-ships） |
| **不做层** | 中国裁判文书网直爬 | 不实现 | 合规红线：不爬取、不协助、不绕过其访问控制 |

原则：任何数据访问走官方或授权渠道；商业层是增强而非依赖；来源缺口必须显式标注，不得静默降级。

---

## 5. 目录结构与路线图

```
mcodeforlegal/
├── .claude-plugin/marketplace.json     # marketplace 清单（7 个插件）
├── plugins/
│   ├── legal-core/                     # 共享骨架 + 核验层
│   │   ├── .claude-plugin/plugin.json
│   │   ├── .mcp.json                   # flk（内置）+ pkulaw（可选）
│   │   ├── CLAUDE.md                   # 执业画像模板 + guardrails canonical（G1-G12）
│   │   ├── skills/                     # cold-start-interview / customize / matter-workspace /
│   │   │                               # legal-research / statute-verify / case-verify /
│   │   │                               # citation-audit / tabular-review（表格审查）
│   │   ├── references/                 # attribution-vocabulary / currency-watch / connectors.yaml
│   │   ├── agents/reg-change-monitor.md
│   │   └── mcp/flk_server.py           # flk connector（已对新版接口实测）
│   ├── contract-review-cn/             # 合同审查旗舰场景
│   │   ├── .claude-plugin/plugin.json
│   │   ├── CLAUDE.md                   # 场景双层（Part A 特化 + A8.1 三段式红线 + Part B）
│   │   ├── skills/                     # review（路由器）/ nda-review / sales-contract-review /
│   │   │                               # loan-contract-review / lease-review /
│   │   │                               # technology-contract-review / service-contract-review /
│   │   │                               # risk-clause-database / contract-summary / renewal-tracker
│   │   └── agents/renewal-watcher.md
│   ├── litigation-cn/                  # 诉讼支持
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                     # matter-intake / demand-draft-cn / complaint-outline / evidence-list
│   ├── data-compliance-cn/             # 数据合规（PIPL/DSL/CSL）
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                     # pipl-assessment / data-export-assessment /
│   │                                   # privacy-policy-review / data-incident-response
│   ├── corporate-cn/                   # 公司治理（2023 公司法）
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                     # company-charter-review / shareholder-agreement-review /
│   │                                   # board-resolution / capital-contribution
│   ├── labor-cn/                       # 劳动用工
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                     # labor-contract-review / termination-assessment /
│   │                                   # labor-arbitration-prep / employee-handbook-review
│   └── ip-cn/                          # 知识产权
│       ├── .claude-plugin/plugin.json
│       └── skills/                     # trademark-search-prep / patent-disclosure-review /
│                                       # ip-assignment-review / software-copyright
├── LEGAL_FRAMES/                       # 法域基线（法域解耦核心）
│   ├── cn-mainland.md                  # ✅ 完整基线
│   └── hk/mo/tw/sg.md                  # ✅ 框架性基线（条文须经 statute-verify 核验）
├── evals/trigger-cases.json            # skill 触发评测集
├── examples/demo-matter/               # 示例事项工作区
├── docs/architecture.md                # 本文档
├── docs/publishing.md                  # marketplace 发布指南
├── scripts/validate-skills.py          # 结构校验
├── .github/workflows/validate.yml      # CI
└── LICENSE / THIRD_PARTY_NOTICES.md
```

**当前版本（0.2.0）**：全部 7 个插件可用；五法域基线齐备（hk/mo/tw/sg 为框架性基线，具体条文使用前必须经 statute-verify 与当地官方源核验）。

**迭代记录（0.2.x）**：合同专项扩展——借款/租赁/技术/服务四专项 skill 已落地并接入 review 路由（通用规程仅兜底非典型合同）；尽调场景——legal-core 新增 due-diligence 编排器与 70 问分域清单，经 tabular-review 网格执行；评测自动化——`evals/run_trigger_evals.py`（离线结构校验可入 CI，`--llm` 接 OpenAI 兼容端点跑命中率）；数据源 opt-in——北大法宝改为 `enable_pkulaw.py` 握手验证通过后写入 `.mcp.json`（不配置或凭证失效即不启用，`check_connectors.py` 三态检测，步骤见 `references/connectors.yaml`）。

**后续方向**：商业案例库覆盖度提升（聚法 token 联调）、港澳台新法域的场景级深化、LLM 评测纳入定时任务并追踪命中率趋势、tabular-review 与更多场景（劳动/知产批量审查）的复用。
