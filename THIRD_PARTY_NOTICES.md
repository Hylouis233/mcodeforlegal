# 第三方声明 / Third-Party Notices

本仓库（mcodeforlegal）的文本与代码均为原创。本项目在**架构理念与设计模式**层面参考了以下开源项目与公开数据资源，特此登记并致谢。除下表所列来源标注外，未复制任何第三方项目的代码、文本或提示词内容。

| 来源 | License / 性质 | 参考内容 | 使用方式 |
| --- | --- | --- | --- |
| [anthropics/claude-for-legal](https://github.com/anthropics/claude-for-legal) | Apache-2.0 | 插件骨架、guardrails、路由器（router）模式 | 仅借鉴架构模式；所有 skill 文本、模板与代码均为原创重写 |
| [vivy-yi/Greater-China-Legal](https://github.com/vivy-yi/Greater-China-Legal) | License 未明确 | 大中华区法域解耦 taxonomy（法域基线文件 + frontmatter 锚定） | 仅参考分类理念；未复制任何文本。若权利人主张权利，将立即移除相关设计并重新实现 |
| [LegalQuants/lq-ai](https://github.com/LegalQuants/lq-ai) | Apache-2.0 | Citation engine 分层理念（标识符优先、多信号核验） | 仅借鉴分层理念；核验引擎实现为原创 |
| [stella/stella](https://github.com/stella/stella) | Apache-2.0 | 法律数据基础设施理念 | 仅参考理念；无代码或文本复制 |
| [jufaai/jufa-mcp-server](https://github.com/jufaai/jufa-mcp-server) | 聚法官方适配器 | 聚法法律数据 MCP 接入 | 作为可选 MCP 服务接入（用户自备账号与 token）；不随本仓库分发其代码 |
| 国家法律法规数据库（[flk.npc.gov.cn](https://flk.npc.gov.cn)） | 政府公开数据 | 法律法规检索与现行有效性信息 | 通过自建轻量 connector 访问公开数据；遵守网站使用条款，不批量抓取 |
| [北大法宝](https://mcp.pkulaw.com) 官方 MCP 平台 | 商业授权 | 法规/案例检索与法条核验 | 可选 HTTP MCP 接入（用户自备 `PKULAW_TOKEN`）；未配置时降级免费层并标注来源缺口 |
| [CourtListener](https://www.courtlistener.com)（Free Law Project） | 开放 API | 美国法对照研究 | 参考接入（见 `plugins/legal-core/references/connectors.yaml`）；不构成中国法依据 |
| 港澳台新官方法律数据库：香港 e-Legislation、澳门印务局、台湾"法务部"全国法规数据库、Singapore Statutes Online | 政府公开 | 对应法域基线文件（LEGAL_FRAMES/hk|mo|tw|sg.md）的核验入口指引 | 仅提供检索路径指引，不内置其数据内容 |

## 重要说明

- **原创性**：本仓库所有 SKILL.md、LEGAL_FRAMES 基线文件、脚本、模板与文档均为原创撰写。上表所列项目仅作为架构与理念层面的参考。
- **License 兼容性**：Apache-2.0 许可的参考项目与本仓库 License 兼容。对 license 未明确的来源，仅停留在理念层面参考，未使用其任何受保护的表达。
- **数据合规**：本仓库不内置任何受版权保护的法律法规数据库内容，不爬取中国裁判文书网；所有数据访问均通过官方渠道或用户自备的商业授权账号进行。
- **商标**：「北大法宝」「聚法」「裁判文书网」等名称权利归各自权利人所有，此处仅为描述性使用。
