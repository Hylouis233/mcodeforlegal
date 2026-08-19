![mcodeforlegal poster](docs/assets/poster.png)

# mcodeforlegal

**Open Legal — Greater China: an Anthropic-grade legal harness adapted to CN-mainland with HK/MO/TW/SG jurisdiction frames, native legal data sources, and statute/case currency verification, delivered as Claude Code / Kimi Code plugins.**

[Quick start](#quick-start) · [How it works](#how-it-works) · [Plugins](#plugins) · [中文快速上手](#中文快速上手) · [Data sources](#data-sources) · [Design provenance](THIRD_PARTY_NOTICES.md) · [Architecture](docs/architecture.md)

mcodeforlegal is a plugin marketplace for real legal work with an AI agent — built on
the architecture Anthropic published in
[anthropics/claude-for-legal](https://github.com/anthropics/claude-for-legal), then
re-grounded for Greater China: a prose practice profile instead of hardcoded positions,
canonical guardrails in one place, citation discipline that treats an invented citation
as malpractice exposure, and a verification layer that checks whether a statute is still
in force *today*, not at training time.

> [!IMPORTANT]
> **This tool does not constitute legal advice. All outputs are attorney work-in-progress
> drafts and must be reviewed by a licensed lawyer before any use.** Non-lawyer users are
> gated behind explicit UPL (unauthorized practice of law) confirmations before any
> legally consequential action, and the agent produces a one-page brief for counsel
> instead of a final answer.

## Quick start

Requirements: Python 3.11+ and Claude Code or Kimi Code.

```bash
/plugin marketplace add Hylouis233/mcodeforlegal
/plugin install legal-core@mcodeforlegal
/plugin install contract-review-cn@mcodeforlegal
```

Then, inside the agent:

```text
1. cold-start-interview      # one-time interview → prose practice profile ([填空] blocks service until filled)
2. /contract-review-cn:review contract.docx
                             # router confirms type → NDA / sales / loan / lease / technology / service
3. statute-verify            # is this statute current, amended, repealed, or not yet effective?
4. citation-audit            # pre-send gate: zero unverified [CITE:__] placeholders
```

Scenario plugins: `litigation-cn` (intake / demand letters / complaint outlines /
evidence lists), `data-compliance-cn` (PIPL/DSL/CSL), `corporate-cn` (2023 Company Law),
`labor-cn`, `ip-cn` — each with its own `/…:review` router and scene-specific red lines.

## How it works

```text
 practice profile (cold-start interview, prose CLAUDE.md — skills ship zero legal positions)
   │
   ▼
 router skill (confirm_routing gate) ──► library skills (user-invocable: false)
   │                                      scope check → playbook triage → 🟢🟡🔴 buckets
   ▼                                      (GREEN only from lawyer-reviewed positions)
 review memo
   │  header by role + reviewer note (sources / read / flagged / currency / before relying)
   │  dual-axis severity: legal risk 🔴🟠🟡🟢 × business friction
   ▼
 verification engine (isomorphic to bibverify)
   │  identifier-first → multi-signal scoring → three-tier confidence
   │  verified_current / amended / repealed / not_found ≠ nonexistent / source_unavailable
   ▼
 citation-audit ──► PASS → send    FAIL → fix path printed, never silently shipped
   │
   ▼
 consequence gates: non-lawyer yes-gate + counsel brief + referral path (UPL)
```

Guardrails live in exactly one canonical place (`legal-core/CLAUDE.md`, G1–G12) and every
scene inherits them; conflicts resolve to that file. Source attribution is provenance,
not confidence: `[法律法规数据库]`, `[北大法宝]`, `[监管官网]`, `[用户提供]` only when the
tool actually returned it this session — everything else is `[模型知识—待核实]`.

## Plugins

| Plugin | What it carries | Status |
| --- | --- | --- |
| legal-core | Practice profile, canonical guardrails (G1–G12), matter workspace, legal-research, statute/case/citation verification, tabular-review, due-diligence, flk MCP | ✅ |
| contract-review-cn | review router + 6 specialty reviews (NDA / sales / loan / lease / technology / service), risk clause database, renewal watcher | ✅ |
| litigation-cn | matter-intake, demand-draft-cn (7-item pre-draft gate), complaint-outline, evidence-list | ✅ |
| data-compliance-cn | pipl-assessment, data-export (three-track), privacy-policy review, incident response | ✅ |
| corporate-cn | charter review, shareholder agreements, board resolutions, capital contribution (5-yr rule) | ✅ |
| labor-cn | labor contracts, termination assessment, arbitration prep, handbook democracy procedure | ✅ |
| ip-cn | trademark prep, patent disclosure, IP assignment, software copyright | ✅ |

Jurisdiction frames live in `LEGAL_FRAMES/` — cn-mainland (full) plus hk / mo / tw / sg
(framework baselines, every article marked for verification). Skills never hardcode
jurisdiction branches; switching frames is switching baselines.

## Data sources

| Source | Type | Access | Notes |
| --- | --- | --- | --- |
| 国家法律法规数据库 (flk.npc.gov.cn) | Official, free | Built-in stdio MCP (`flk_server.py`) | Search / detail / currency checks, tested live |
| 北大法宝 (PKULaw) | Commercial | **Opt-in**: `python plugins/legal-core/scripts/enable_pkulaw.py` | Handshake-verified before writing config; invalid credentials → stays disabled |
| 聚法 (Jufa) | Commercial | User-provided token | Documented in `references/connectors.yaml` |
| CourtListener | Open API | Reference connector | US law comparison only |

**Red line: this project never scrapes wenshu.court.gov.cn.** Case-law gaps are covered by
commercial sources or manual retrieval on official sites; every skill states its source
gap explicitly instead of pretending coverage.

## Repository map

```text
plugins/
  legal-core/           profile + guardrails + verification engine + flk MCP + scripts
  contract-review-cn/   flagship scene (router + 6 specialties + clause database)
  litigation-cn/        intake, demand letters, complaint outlines, evidence lists
  data-compliance-cn/   PIPL / DSL / CSL scenes
  corporate-cn/         2023 Company Law scenes
  labor-cn/             employment scenes
  ip-cn/                IP scenes
LEGAL_FRAMES/           five jurisdiction baselines (decoupled from skills)
evals/                  trigger-cases.json + automated runner (offline & LLM modes)
examples/demo-matter/   worked matter workspace (synthetic parties)
docs/                   architecture.md, publishing.md, assets/
scripts/validate-skills.py   contract checker (stdlib, mirrors CI)
.github/workflows/      validate + weekly trigger evals (optional LLM secrets)
```

## 中文快速上手

先跑 `cold-start-interview` 完成执业画像（角色/行业/红线条款/升级矩阵），之后直接说
"帮我审一下这份合同"即可——路由器先确认合同类型再分发到对应专项 skill，输出三色分桶
memo（条款分桶与流程结论两层同构）。引用法条一律先占位、经 `statute-verify` 核验
（现行有效/已修正/已废止/尚未生效）后填入；产物发出前必须过 `citation-audit` 清零。
非律师用户在签字、发函等有法律后果的动作前会遇到显式确认门，并自动获得一份
"带给律师的一页 brief"。北大法宝为 opt-in：拿到 SERVICE_ID 与 Token 后运行
`enable_pkulaw.py`，握手验证通过才会启用；不配置或凭证失效则自动停留在免费层。

## Design provenance

Architecture informed by [anthropics/claude-for-legal](https://github.com/anthropics/claude-for-legal)
(Apache-2.0), with jurisdiction decoupling inspired by Greater-China taxonomies and
verification ideas shared with openscience's bibverify engine. All text and code is
original — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the registry,
including the flk connector (rebuilt against the live 2026 API) and commercial source
integrations.

## Contributing

Start with [docs/publishing.md](docs/publishing.md). Hard rules: no invented statute or
case numbers (verification before citation, always), no scraping of wenshu.court.gov.cn,
no credentials in the repo (env references only), and `python scripts/validate-skills.py`
must stay green. When regulations change, refresh `LEGAL_FRAMES/` and
`references/currency-watch.md` `Last verified` dates honestly.

## License

[Apache-2.0](LICENSE) — Copyright (c) 2026 Hylouis233 and contributors.
