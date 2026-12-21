# Skills 使用指南

> **对齐目标 → 大胆要求 → 实证验收**：把 14 个已安装的全局技能按「需求设计 → 计划实施 → 复盘改进」组织起来。技能只是拐杖，真正要掌握的是背后驾驭 AI 的思想。

- **文档初稿**：2026-12-17
- **文档更新时间**：2026-12-18
- **覆盖平台**：GitHub Copilot（VS Code）、Claude Code、ZCode、Codex、DeepSeek Harness（DSH）、WorkBuddy
- **全局技能目录**：GitHub Copilot `~/.copilot/skills`；Claude Code `~/.claude/skills`；ZCode `~/.zcode/skills`；Codex `~/.codex/skills`；DeepSeek Harness `~/.dsh/skills`；WorkBuddy `~/.workbuddy/skills`（`~` 为用户主目录；各平台还兼容 `~/.agents/skills` 等目录，详见 3.5 节）
- **覆盖范围**：`in-your-own-words`、`reframe`、`grilling`、`sharpen`、`to-spec`、`to-tickets`、`create-verification-skill`、`tdd`、`retro`、`correct`、`no-prose`、`improve-codebase-architecture`、`bro`、`handoff`

**使用 AI 时的人机分工**：技能把 AI 能独立完成的部分标准化，把必须由人承担的部分留给人。

| 谁 | 负责什么 | 不做什么 |
|---|---|---|
| 人 | ① 定目标：给目标与验收标准，敢定高目标；② 拍板：范围、方案、偏好与取舍由人定，过程中只在登录、密钥等环节配合；③ 验收：不认口头「已修复」，看截图、录屏、性能数据、测试结果 | 不手把手教每一步实现；不凭口头汇报放行 |
| AI | 查代码与事实、复述目标、按决策树反问；起草规格、票据、方案与代码；写测试并把应用跑起来取证；复盘并提改进建议 | 不替你拍板产品与偏好选择；不自行宣布验收通过 |

一句话：**事实由 AI 查、决策由人拍；证据由 AI 取、验收由人签。**

## 1. 先记 6 条心法

1. **先对齐目标**：动手前先让 AI 用自己的话复述你的目标和问题（`in-your-own-words`）；如果你自己都说不清，就让它按决策树一轮轮反问你（`grilling`）。多问这一轮，能省掉大量返工。
2. **敢定高目标**：Poteto（土豆姐）的「妄想式提示词」——给 AI 的目标可以稍微离谱，比如「把这段代码提速 100 倍」「不破坏功能的前提下删掉一半代码」「把网站流量做到 100 万」。只要求 80 分，AI 往往只交 70 分；敢要求 120 分，反而可能拿到 99 分。修 bug 也别让它少改点凑合：AI 会模仿仓库里已有的写法，今天的补丁会被后面的 AI 当成标准，宁可要求根因级的彻底重构。只给目标和验收标准，不手把手教每一步；过程中只在登录、密钥等环节配合，最后盯紧审核和验收。
   - 配套技能：任务虚/目标低用 `sharpen` 重写提示词并抬高目标；范围与取舍用 `grilling`；结构级重构/删代码用 `improve-codebase-architecture`；结果必须用 `tdd` 或 `create-verification-skill` 的客观证据验收。
3. **借专业术语**：想不出想要的到底是什么时，让 AI 先教你专业词汇，再用这些词重写需求（`reframe`）——你只能问出你想象得到的东西。例如「打击感不行」说不清，但说出「顿帧」（击中瞬间停顿几十毫秒）AI 立刻知道怎么改。
4. **让 AI 说人话**：上下文很长或同时开很多窗口时，用 `bro` 让 AI 丢掉黑话，像正常人一样把最新进展同步给你。
5. **用实证验收**：不接受「我已经修复好了」这种口头完工；要求把程序真正跑起来，用截图、录屏、性能对比数据或测试结果证明。拿不准的方案，让 AI 做几个原型并录屏对比。这就是 Poteto 说的 `empirical`（基于实证）。
6. **倒金字塔纠错，文字是负债**：同一个错误反复出现时，别只往 `AGENTS.md`（给 Agent 看的仓库常驻指令文件，详见 3.5 节）里加规则；按 **架构 > 类型 > lint/CI > 测试 > 文档** 的顺序从顶层让它变得不可能（`correct`）。写给 Agent 看的纯文字规则越长越拖累模型，还可能互相冲突、过时；能用代码/检查约束的就删掉文字，其余用消融实验验证是否值得保留（`no-prose`）。

## 2. 什么时候用哪个 Skill（按困境速查）

| 当前困境 / 时机 | 首选技能 | 后续自然衔接 |
|---|---|---|
| 不确定 Agent 理解得对不对 | `in-your-own-words` | `reframe` / `grilling` |
| 只有模糊想法，需求说不清 | `grilling` | `sharpen` → `to-spec` |
| 概念模糊、表达不专业，不知道有什么可优化 | `reframe` | `sharpen` / `grilling` |
| 任务空泛、提示词只规定了表面动作 | `sharpen` | `grilling` → `to-spec` |
| 想设高目标（性能×100、代码减半、流量百万） | `sharpen` + 明确目标 | `improve-codebase-architecture` / `tdd` + 验证技能验收 |
| 讨论已成熟，需要正式、可执行的规格 | `to-spec` | `to-tickets` |
| 需求太大，需要拆分和排序 | `to-tickets` | `tdd` |
| 开始写功能或修 bug | `tdd` | `create-verification-skill` → `retro` |
| 修 bug 总在打补丁、越修越烂 | 高目标 + `tdd`（先复现） | 根因重构 → 回归验证 → `correct` |
| 缺少可靠的端到端验收手段 | `create-verification-skill` | `tdd` / 验收测试 |
| 同一个错误被反复纠正 | `correct` | `retro` |
| Agent 规则、提示词、文档太多或写了没用 | `no-prose` | `retro` / `correct` |
| 想总结一次会话，让以后跑得更顺 | `retro` | `correct` / `no-prose` |
| 代码难懂、难测试、越改越容易牵连 | `improve-codebase-architecture` | `grilling` / `sharpen` |
| 解释太技术听不懂，或长会话后要同步进展 | `bro` | 继续当前阶段 |
| 会话要结束、换模型/Agent 或上下文快满 | `handoff` | 新会话继续执行 |

### 按动手程度分类：先判断会产出什么

| 类型 | 技能 | 用途 | 主要输出 |
|---|---|---|---|
| 只建议/复述（不改代码） | `in-your-own-words` | 复述确认理解 | 目标、问题、范围与非目标的重述 |
|  | `bro` | 把上一条技术说明说成人话 | 无术语的口语化重述 |
|  | `reframe` | 借专业术语重新定义问题 | 8–12 个术语、跨领域类比、用新术语重写的需求 |
|  | `grilling` | 按决策树逐轮追问压测方案 | 每轮编号问题 + 推荐答案，最终共识结论 |
|  | `sharpen` | 把任务做深并抬高目标 | 四维分析 + 重写后的提示词与验收指标 |
|  | `retro` | 复盘一次会话 | 按严重程度排列的环境改进建议 |
| 详细文档/报告（不改业务代码） | `to-spec` | 把已有讨论固化成规格 | 结构化规格并发布到 issue tracker（`ready-for-agent`） |
|  | `to-tickets` | 拆成可独立交付的纵切任务 | 带阻塞关系与验收标准的 ticket（tracker 或 `.scratch/<feature-slug>/issues/`） |
|  | `improve-codebase-architecture` | 从代码热点找架构改进机会 | 临时目录 HTML 报告（候选卡片、前后对比图、推荐等级） |
|  | `handoff` | 写给下一个 Agent 的交接文档 | 临时目录交接文档（引用已有产物并脱敏） |
| 执行动作/真实改代码 | `tdd` | 红—绿循环实现功能或修 bug | 失败测试 + 最小实现 + 回归测试，进仓库 |
|  | `correct` | 把反复错误固化成防错机制 | 架构/类型/lint/测试/文档改动 + `AGENTS.md` 规则对照表 |
|  | `no-prose` | 清理给 Agent 看的文字负债 | 精简后的指令/文档 + 改写成的代码/类型/lint/测试 + 消融报告 |
| 验收基建（写文件、跑应用，不改业务代码） | `create-verification-skill` | 生成项目专属验证技能并跑通一条路径 | `.cursor/skills/verify-<app>/` 技能与 `features/` 功能地图 + 验证证据 |

> 速记：想清楚用第一类；留档、拆活、交接用第二类；落地改动与防复发用第三类；`create-verification-skill` 在开发前补验收能力。

## 3. 14 个技能详解

### 3.1 需求设计：先把问题问对

| 技能 | 核心作用 | 具体做什么 / 何时用 |
|---|---|---|
| [`in-your-own-words`](https://github.com/cursor/plugins/tree/main/pstack/skills/in-your-own-words) | **复述确认理解** | 让 AI 用自己的话复述它理解的目标和问题（你觉得我的目标是什么？我正在解决什么问题？）。适合任务开始时、语音倒完想法后，或需求跑偏后重新校准。 |
| [`reframe`](https://github.com/cursor/plugins/tree/main/pstack/skills/reframe) | **用专家词汇重定义问题** | 从你的文件和描述出发，给出 8–12 个按影响力排序的领域术语（释义 + 真实案例 + 能让你向 Agent 提什么要求）；借相邻领域类比，指出你未提到但该关心的问题，最后用新术语重写描述。适合概念模糊、说不清哪里不对时。 |
| [`grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) | **按决策树逐轮追问** | 把计划/决策拆成设计树，每轮只问当前前置条件已满足的问题（编号 + 推荐答案）。事实由 Agent 自己查，决定由你拍板；所有分支确认完并得到你认可后才实施。适合压力测试方案、消除隐含假设。 |
| [`sharpen`](https://github.com/cursor/plugins/tree/main/pstack/skills/sharpen) | **把任务做深，不是做大** | 先按 4 个维度审视：顶尖专家会多做哪些关键动作、从什么最原始的材料入手、用什么方法和工具、什么独立证据能证明结果正确；能用实验回答的先做原型并给推荐；最后重写提示词。适合任务空泛或只指定表面做法时，也可用来落地 Poteto 的「妄想式」高目标。 |

### 3.2 计划实施：把共识变成可交付成果

| 技能 | 核心作用 | 具体做什么 / 何时用 |
|---|---|---|
| [`to-spec`](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-spec) | **把已有讨论整理成规格说明** | 不重新访谈，结合当前对话和代码库现状，产出问题陈述、解决方案、用户故事、实现决策、测试决策、范围外事项和补充说明；确认测试 seam（接缝：测试切入的公共接口边界）后发布到 issue tracker（GitHub Issues、Linear 这类问题跟踪器）并标记 `ready-for-agent`。适合讨论成熟后正式定稿。 |
| [`to-tickets`](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets) | **拆成可独立交付的纵切任务** | 每个 ticket 贯穿必要的数据层、接口层、界面和测试，是一个能独立演示/验证的 tracer-bullet（先用最小纵切打通全链路，再逐步扩展）纵切，并标明阻塞关系。优先做 prefactor（先做让后续改动变容易的预重构）；宽重构采用 expand–contract（先扩展新旧并存，再分批迁移，最后收缩删旧）。先确认粒度和依赖，再按顺序发布到 tracker，或写到本地 `.scratch/<feature-slug>/issues/`（仓库根下的草稿票据目录）。 |
| [`create-verification-skill`](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill) | **建立可重复的真实验收能力** | 调研项目的用户界面、启动方式、驱动方式、可观察证据和实例隔离方式，生成项目专属验证技能（含启动、Doctor 自检、驱动、证据、清理）及功能地图；并实际跑通一条用户路径证明有效。适合缺端到端验收手段的项目，推荐在写功能前先建好（验证先行）。 |
| [`tdd`](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) | **让红—绿循环产出值得保留的测试** | 红—绿循环即先写失败测试（红）、再最小实现让它通过（绿）；只在事先确认的公共接口 seam 上测外部行为；每次一个失败测试加最小实现，避免测试耦合内部实现、同义反复、mock 失真和横切（先写完所有测试再写实现）。重构不放在红—绿循环里，留给评审阶段（`code-review`）。修 bug 先写能稳定复现的失败测试，再改到通过。 |

### 3.3 复盘改进：把一次结果变成长期能力

| 技能 | 核心作用 | 具体做什么 / 何时用 |
|---|---|---|
| [`retro`](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro) | **对一次编码会话做复盘** | 读取会话原始记录，从导航、自动化检查、编码规范、全局 `AGENTS.md`、工具成本、无效指令、信息获取等方面找环境改进点并按严重程度呈现。目标是改善下一次 Agent 运行的环境，而不只是总结做了什么。 |
| [`correct`](https://github.com/mattpocock/skills/tree/main/skills/engineering/correct) | **把反复纠正固化成防错机制** | 从提交、回退、评审意见、agent 指令文件和记录「绕过办法」的注释中找出重复错误（同一类出现两次才算），按「架构 → 类型 → lint/CI → 测试 → 文档」从根因修复，并证明新检查能在真实历史错误上失败；维护规则与执行手段的对照表。每次你纠正 Agent 或发现同错反复时使用。 |
| [`no-prose`](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) | **审计给 Agent 看的说明文字** | 检查 `AGENTS.md`、`CLAUDE.md`、规则/技能、架构与规格文档；把可机械执行的规则改成代码、类型、lint 或测试并删除对应文字；剩下的文字用 A/B/C 盲测消融实验（A 完整指令 / B 仅领域指令 / C 仅最小根指令，盲评对比）决定去留。适合规则和文档膨胀或经常失效时。 |
| [`improve-codebase-architecture`](https://github.com/mattpocock/skills/tree/main/skills/engineering/improve-codebase-architecture) | **从代码热点找架构改进机会** | 优先关注近期频繁改动的区域，找浅模块和耦合摩擦，用删除测试（删掉它会把复杂度集中起来，还是只是搬个家）判断重构价值，输出带候选卡片、前后对比图和推荐等级的 HTML 报告。选定候选后，再用 `grilling` 和 `domain-modeling` 设计接口。适合老项目摸底或想系统性重构时。 |

### 3.4 辅助工具：随时可用

| 技能 | 核心作用 | 具体做什么 / 何时用 |
|---|---|---|
| [`bro`](https://github.com/cursor/plugins/tree/main/pstack/skills/bro) | **把上一段话翻译成人话** | 去掉术语，更简单、直接地重述最后一条消息。任何阶段觉得解释太技术、听不懂，或长会话后想快速同步进度时使用。 |
| [`handoff`](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) | **写给下一个 Agent 的交接文档** | 把当前会话压缩成交接说明，写入操作系统临时目录。包含写入时间、时效提醒、建议使用的技能、对已有规格/计划/ADR（架构决策记录）/issue/提交的引用，并做敏感信息脱敏。适合会话结束、切换 Agent/模型或上下文将满时。 |

### 3.5 技能运行时会维护哪些文件、放在哪里

技能分两类：一类只在当前对话里帮你思考（`in-your-own-words`、`reframe`、`grilling`、`sharpen`、`bro`），不产生需要长期维护的文件（`tdd` 的产物则是仓库里的代码与测试本身）；另一类会把结果写进文件或外部系统，供后续会话继续使用。能否在「下一次对话」里自动用上，取决于文件放在哪里。

**会被后续会话自动引用的位置**

**指令文件**：放在项目根目录（部分平台也支持用户级全局文件），后续每个会话都会自动加载，类似常驻系统提示；适合放「必须遵守的约定」和指向其他文档的导航指针，保持简短。跨平台通用的是 `AGENTS.md`；`CLAUDE.md` 只有 VS Code Local harness、Claude Code、DSH 等少数平台读取（其中 Claude Code 把它当原生指令文件），其余平台不读（或只在迁移时识别）：

| 平台 | 读取的指令文件 |
|---|---|
| GitHub Copilot（VS Code） | `.github/copilot-instructions.md` 或 `AGENTS.md`（用户级 `~/.copilot/copilot-instructions.md`）；切到 Local harness 并开启 `chat.useClaudeMdFile` 后还会读 `CLAUDE.md`、`.claude/CLAUDE.md`、`~/.claude/CLAUDE.md`、`CLAUDE.local.md` |
| Claude Code | `CLAUDE.md`、`.claude/CLAUDE.md`、`CLAUDE.local.md`（从工作目录向上逐级加载，用户级 `~/.claude/CLAUDE.md`），`.claude/rules/` 可按路径生效；默认只在工作目录及上级目录没有这三类文件时读取 `AGENTS.md`（v2.1.277+；用户级 `CLAUDE.md` 与 `.claude/rules/` 不影响读取；可在 `/config` 的 Project instructions 设为同时读取两者） |
| ZCode | `AGENTS.md`（项目级与用户级 `~/.zcode/AGENTS.md`）；`~/.claude/CLAUDE.md` 只在迁移时复制到 `~/.zcode/AGENTS.md` |
| Codex | `AGENTS.md`（从项目根到工作目录逐级合并，用户级 `~/.codex/AGENTS.md`）；不读 `CLAUDE.md` |
| DeepSeek Harness（DSH） | `AGENTS.md` 与 `CLAUDE.md`（用户全局与项目逐级都读，内容重复只加载一次），另支持 `AGENTS.local.md`、`CLAUDE.local.md` |
| WorkBuddy | `CODEBUDDY.md`、`.codebuddy/CODEBUDDY.md`、`AGENTS.md`；`CLAUDE.md` 只在导入 Claude Code 记忆时识别 |

多平台共用一个项目时，以 `AGENTS.md` 为主文件。Claude Code 默认有 `CLAUDE.md` 就只读 `CLAUDE.md`，所以要兼容 Claude Code 有两种做法：项目里只留 `AGENTS.md`（v2.1.277+ 自动读取），或在 `CLAUDE.md` 里写一行 `@AGENTS.md` 导入（还可追加 Claude 专属说明）。不要维护两份内容不同的文件。

**技能目录**：每个技能一个目录，目录内是 `SKILL.md`。后续会话启动时会扫描目录并登记技能的 `name`/`description`（设置了 `disable-model-invocation: true` 的技能只能由用户 `/技能名` 手动调用，见第 7 章）；`SKILL.md` 正文在调用或模型按需选择时才加载，不调用就不占上下文（与 `AGENTS.md` 的「每轮常驻」不同）。

- 用户级（全局）：GitHub Copilot `~/.copilot/skills/`；Claude Code `~/.claude/skills/`；ZCode `~/.zcode/skills/`、`~/.agents/skills/`；Codex `~/.codex/skills/`、`~/.agents/skills/`；DeepSeek Harness `~/.dsh/skills/`、`~/.agents/skills/`；WorkBuddy `~/.workbuddy/skills/`、`~/.codebuddy/skills/`、`~/.agents/skills/`。
- 项目级：GitHub Copilot `.github/skills/`（Local harness 还读 `.claude/skills/`、`.agents/skills/`）；Claude Code `.claude/skills/`（子目录下的 `.claude/skills/` 也会被发现）；ZCode `.zcode/skills/`、`.agents/skills/`；Codex `.agents/skills/`（VS Code 内置的 Codex 集成还读 `.github/skills/`）；DeepSeek Harness `.dsh/skills/`、`.agents/skills/`（另可在 `Config.customSkillDirs` 添加自定义目录）；WorkBuddy `.workbuddy/skills/`、`.workbuddy-ai/skills/`、`.codebuddy/skills/`。

**其他长期文档**（`GLOSSARY.md`、`docs/adr/`、`CODING_STANDARDS.md`、规格/issue）：不会自动加载，但技能运行时会按需去读；放在仓库固定位置即可被后续会话按路径或搜索找到。想让它「被自动想起」，在 `AGENTS.md` 里加一行导航指针即可。

**各技能运行时读写的文件**

| 技能 | 运行时读/写的文件 | 放在哪里，后续会话如何使用 |
|---|---|---|
| `correct` | 重复错误的清单；最后才改 agent 规则文件，并维护「规则 ↔ 执行手段」对照表 | 放 `AGENTS.md` 等指令文件（多平台共用时以 `AGENTS.md` 为主；`CLAUDE.md` 只被 VS Code Local harness、Claude Code、DSH 等读取，见上表）；优先改成架构、类型、lint/CI、测试约束，写进指令文件或测试/检查的规则自动生效，对照表跟着指令文件走 |
| `retro` | 不改文件，只输出环境改进建议（导航、自动检查、编码规范、AGENTS.md、无效指令等） | 由你决定是否落到 `AGENTS.md`、`CODING_STANDARDS.md`、docs 或技能；落盘并提交后才会影响后续会话 |
| `no-prose` | 审计并精简 `AGENTS.md`、`CLAUDE.md`、`.cursor/rules/**`、`.cursor/skills/**`、架构/规格文档；能机械检查的改成代码/类型/lint/测试 | 仓库根目录及上述规则、技能、文档目录（`.cursor/*` 是技能默认审计范围）；精简后的指令文件在会读取它的平台上每轮自动加载，规则、技能按各自机制加载 |
| `to-spec` | 规格说明（问题陈述、方案、用户故事、实现决策、测试决策、范围外事项、补充说明） | 发布到配置的 issue tracker 并打 `ready-for-agent` 标签；不自动加载，后续会话用 issue 编号或 URL 引用 |
| `to-tickets` | 每个 ticket 一个文件 / 一条 issue，含阻塞关系 | 本地模式 `.scratch/<feature-slug>/issues/<NN>-<slug>.md`，或发布到 issue tracker；不自动加载，后续会话用路径/编号引用（做某张票时把它的路径或 issue 编号交给 Agent） |
| `create-verification-skill` | 项目专属验证技能：`SKILL.md` + `features/README.md` + 每个功能一个文件（功能地图）；后续由 `/maintain-verification-skill` 维护功能地图 | 默认生成到 `.cursor/skills/verify-<app>/`，六个平台默认都不扫描这个目录；复制到所在平台的项目级或全局技能目录（见上）后，后续会话才自动发现；DSH 等支持自定义目录的平台也可直接把 `.cursor/skills` 加入配置（`Config.customSkillDirs`），否则只是普通文件 |
| `improve-codebase-architecture` | 改进候选的 HTML 报告（`architecture-review-*.html`）；选定候选后在讨论中按需更新 `GLOSSARY.md`、提议写 `docs/adr/` | 报告写入操作系统临时目录（`%TEMP%` / `/tmp`），不进仓库；不自动加载，需手动把路径/内容交给后续会话，或复制进仓库 docs 并在 `AGENTS.md` 加导航指针；`GLOSSARY.md` 与 ADR 提交进仓库后长期有效 |
| `handoff` | 会话交接文档（引用已有 spec/plan/ADR/issue/提交，并做脱敏） | 写入操作系统临时目录（`%TEMP%` / `/tmp`）；不自动加载，新会话需读取该临时文件或由你粘贴内容 |
| 跨技能长期文件（`improve-codebase-architecture`、`tdd`、`to-spec`、`to-tickets`、`retro` 等都会读取） | `GLOSSARY.md`（领域术语）、`docs/adr/`（架构决策记录）、`CODING_STANDARDS.md` 等 | 项目根目录或 `docs/`；技能运行时按需读取（不是每轮自动注入），提交进仓库即可长期复用 |

表中没有列出的 `in-your-own-words`、`reframe`、`grilling`、`sharpen`、`bro` 不写文件；`tdd` 的产物就是代码和测试，提交进仓库即可。

**怎么用：让后续会话找得到**

1. 长期规则放进项目根的 `AGENTS.md` 并提交仓库（Claude Code 若同时有 `CLAUDE.md` 会优先读它：只留 `AGENTS.md` 即可，或在 `CLAUDE.md` 写 `@AGENTS.md` 导入；也可放进所在平台的用户级指令文件）；保持简短，只写约束和导航指针。
2. 技能目录放到所在平台的全局或项目级扫描目录（见上）；项目级目录可随仓库提交共享。`create-verification-skill` 生成的 `.cursor/skills/verify-<app>/` 需要复制到其中一个平台技能目录（项目级如 `.github/skills/`、`.claude/skills/`、`.zcode/skills/`、`.agents/skills/`、`.dsh/skills/`、`.workbuddy/skills/`，或对应全局目录），或在支持自定义目录的平台（如 DSH 的 `Config.customSkillDirs`）里加上 `.cursor/skills`。
3. 规格、ticket、ADR、术语表放在固定位置（issue tracker、`.scratch/<feature-slug>/issues/`、`docs/adr/`、`GLOSSARY.md`），并在 `AGENTS.md` 里加指针；后续会话用 `/技能名` 调用技能，或直接把路径/编号告诉 Agent。
4. 临时目录里的 `handoff` 文档和架构报告不会自己出现在后续会话，需要手动粘贴或给出路径；要长期保留就复制到仓库文档目录并加导航指针。
5. 技能正文按需加载：不调用 `/技能名` 时不占上下文；调用哪个技能，才读取哪个 `SKILL.md`。

## 4. 新项目怎么用（从 0 到 1）

以一个贯穿全章的样例说明：**给一个 FastAPI + React 博客增加全文搜索**（`GET /api/search?q=` + 导航栏搜索框）。把样例里的需求、命令、路径换成自己的即可；每个技能都标出「产出与去向」，与 3.5 节的文件位置对应。

**本章心法地图**：4.1 是心法 1（先对齐目标）、心法 2（敢定高目标）、心法 3（借专业术语）的使用时机；4.2–4.3 延续心法 1 并把验收口径写进规格（心法 5 的前置）；4.4–4.5 是心法 5（用实证验收）的主场；4.6 在收尾时用心法 5 收口、心法 6 复盘环境、心法 4 说人话同步进展。

### 4.1 对齐需求（按情况选 1–4 个）

- **`/in-your-own-words`**：需求已经想清楚，先让 AI 复述确认。
  - 样例：`/in-your-own-words 给博客加全文搜索：输入关键词能搜标题和正文，按相关度排序，导航栏加搜索框。`
  - 看它复述的目标、范围、非目标是否一致；有偏差当场纠正。
  - 产出与去向：只更新对话共识，不产生文件。
- **`/grilling`**：需求虚、隐含决策多，让它逐轮追问。
  - 样例：`/grilling 给这个博客加全文搜索`
  - AI 每轮只问前置条件已满足的问题并给推荐答案（数据量多大？用 SQLite FTS5（SQLite 内置全文检索）还是外部搜索？中文分词怎么处理？只搜已发布文章？分页几条？权限怎么过滤？），问题措辞让回答「是」就代表接受推荐答案；事实由它自己查，决策由你拍板。
  - 产出与去向：结论留在对话里，`/to-spec` 直接引用；要长期保留就写进 `docs/adr/` 并在 `AGENTS.md` 加导航指针。
- **`/reframe`**：说不出专业术语时，先学词再用词重写需求。
  - 样例：`/reframe 搜索框敲字很卡，点开才看到内容`
  - 输出 8–12 个术语（自动补全、防抖 debounce、search-as-you-type、倒排索引等）并用新术语重写需求：输入停顿 200ms 后请求 `/api/search`，下拉展示 top 5 建议词。
  - 产出与去向：术语记入 `GLOSSARY.md`，后续 `to-spec` / `tdd` 的命名沿用。
- **`/sharpen`**：任务空泛或想定高目标。
  - 样例：`/sharpen 给博客加全文搜索，目标 10 万篇文章 P95 < 100ms`（P95：95% 的请求耗时低于该值）
  - AI 按 4 个维度（顶尖专家会多做哪些关键动作 / 从什么最原始材料入手 / 用什么方法和工具 / 什么独立证据能证明结果正确）深挖，能用实验回答的让它先做原型再推荐，不能用实验决定的产品/偏好选择留给你拍板，最后重写提示词并约定可验证的指标。
  - 产出与去向：重写后的提示词作为 `/to-spec` 的输入；验收指标对接到 `create-verification-skill` 与 `tdd`。

**心法对照**：`in-your-own-words` 与 `grilling` 对应**心法 1（先对齐目标）**——前者用于「以为已经说清」，后者用于「自己也说不清」；`reframe` 对应**心法 3（借专业术语）**——描述卡在感觉上、缺专业词时；`sharpen` 对应**心法 2（敢定高目标）**——任务空泛、只写了表面动作或目标定低了时。

### 4.2 把共识写成规格：to-spec

- 样例：`/to-spec 按刚才 grilling 确认的方案生成规格`
- 产出：问题陈述、解决方案、用户故事、实现决策、测试决策、范围外事项、补充说明；确认测试 seam 后发布到 issue tracker 并打 `ready-for-agent` 标签（例：issue #123）。
- 去向与复用：spec 存于 issue tracker；在 `AGENTS.md` 加一行导航指针（如 `搜索功能规格见 issue #123`），后续会话用 `/to-tickets #123` 或把 issue 链接交给 AI 即可读取。未配置 tracker 时先按提示运行 `/setup-matt-pocock-skills`。

**心法对照**：延续**心法 1（先对齐目标）**——把对话共识固化成书面规格，避免后续实现跑偏；规格里的「测试决策」是**心法 5（用实证验收）**的前置：在动手前就约定好怎么证明做对了。

### 4.3 拆成可独立交付的票：to-tickets

- 样例：`/to-tickets #123`
- 产出：纵切 tickets（每张票贯穿数据层、接口、界面、测试，能独立演示），例如：01 基础搜索打通（FTS5 索引与文章同步、`GET /api/search?q=` 按标题返回、导航栏搜索框显示结果、测试）；02 正文搜索与相关度排序（索引正文、按相关度排序、结果高亮、测试，Blocked by 01）；03 输入体验与分页（防抖、下拉建议、分页参数、测试，Blocked by 02）；04 仅搜已发布文章与权限过滤（过滤贯穿索引、接口、界面、测试，Blocked by 01）。每张票写明阻塞关系（Blocked by）。
- 去向与复用：有 tracker 就发布 issue；本地模式写到 `.scratch/search/issues/01-basic-search.md` 等（每票一个文件，按依赖顺序编号）。后续做哪张票，就把路径或 issue 编号交给 AI：`读 .scratch/search/issues/02-body-ranking.md 并实现`。

**心法对照**：延续**心法 1（先对齐目标）**——按已对齐的规格拆分范围；每张票都纵切到「可独立演示」，为**心法 5（用实证验收）**的逐票验收铺路，避免一张票只做一半、无法验收。

### 4.4 验证先行：create-verification-skill

- 样例：`/create-verification-skill 博客应用：前端 React（npm run dev），后端 FastAPI（uvicorn app:app --port 8000），核心路径是搜索`
- 产出：默认在 `.cursor/skills/verify-blog/` 生成 `SKILL.md`（启动、Doctor 自检、驱动、证据、清理）、`features/README.md` 和每个功能一个文件（功能地图，如 `features/search.md`，先覆盖 3–5 个核心功能）。
- 去向与复用：放进所在平台会扫描的技能目录，后续才能当技能调用——复制到项目级技能目录（GitHub Copilot `.github/skills/verify-blog/`；Claude Code `.claude/skills/verify-blog/`；ZCode `.zcode/skills/` 或 `.agents/skills/verify-blog/`；Codex `.agents/skills/verify-blog/`；DSH `.dsh/skills/` 或 `.agents/skills/verify-blog/`；WorkBuddy `.workbuddy/skills/verify-blog/`）或对应全局目录，DSH 等也可把 `.cursor/skills` 加进 `Config.customSkillDirs`；提交仓库后团队共享。之后每次改动调用 `/verify-blog` 驱动真实应用、截图/录屏取证。功能地图用 `/maintain-verification-skill` 维护。

**心法对照**：**心法 5（用实证验收）**的基础设施——先把「怎么把应用跑起来并留证据」写成技能，后续每次改动都有客观证据；`sharpen` 定下的指标（如 P95 < 100ms）也在这里落成验收项，这是**心法 2（敢定高目标）**之后必须跟上的验收。

### 4.5 逐个实现：tdd

- 样例（做 ticket 02）：`/tdd 实现 ticket 02：索引正文、按相关度排序返回结果，并高亮命中词`
- 流程：先确认测试 seam（如 HTTP 接口 `/api/search` 或服务函数 `search_articles(q, limit)`）→ 写一个失败测试（`test_search_returns_ranked_results`）→ 最小实现跑绿，一次只做一个纵切；重构不在红—绿循环里，留给评审阶段（`code-review`）。修 bug 先写能稳定复现的失败测试。命名沿用 `GLOSSARY.md` 与 `docs/adr/`。
- 去向与复用：代码和测试进仓库长期保留，后续会话与 `/verify-blog` 直接回归；每张票完成后勾选验收项并更新状态。

**心法对照**：**心法 5（用实证验收）**在编码阶段落地——先写失败测试证明问题存在，再用最小实现跑绿，不接受「看起来改好了」；只做票内的事，对应**心法 1（先对齐目标）**，重构留给评审阶段另起流程。

### 4.6 收尾：验收、复盘、交接

- **验收**：运行 `/verify-blog` 或测试套件，留下证据（截图、基准数据：10 万篇 P95 87ms）。
- **`/retro`**：样例 `/retro` → 回顾本轮会话，从导航、自动检查、编码规范、`AGENTS.md`、无效指令等方面给出改进建议；值得落地的改到 `AGENTS.md` / `CODING_STANDARDS.md` / 测试并提交（见 3.5 节）。
- **`/handoff`**：样例 `/handoff 搜索功能 issue #123 与票据 #124–#126 已完成并通过 verify-blog，#127 仅搜已发布文章与权限过滤待做，下一会话接手` → 交接文档写到 `%TEMP%`（引用已有 issue/提交，做脱敏）；新会话把内容贴给 AI 或让 AI 读取该路径。
- **`/bro`**：样例 `/bro` → 把上一段技术说明翻译成人话，用于同步进展或向非技术同事解释；不产生文件。

**心法对照**：验收环节收口**心法 5（用实证验收）**（截图、P95 基准数据）；`retro` 是**心法 6（倒金字塔纠错，文字是负债）**的复盘入口——优先把教训变成自动检查或结构约束，删掉无用规则；`bro` 对应**心法 4（让 AI 说人话）**——上下文很长或要同步进展时，让 AI 丢掉黑话讲人话；`handoff` 把对齐结果与进度压缩给下一会话，是**心法 1** 的跨会话延续。

```text
对齐（in-your-own-words / grilling / reframe / sharpen）
→ to-spec → to-tickets → create-verification-skill → tdd → 验收 → retro → handoff
```

## 5. 已有项目怎么用（按场景速查）

以接手一个已有项目为例贯穿本章：**一个 Django 商城，订单模块（Django 应用目录 `orders/`）近两个月改得最勤，`AGENTS.md` 越写越长，只有零散单元测试，没有端到端验收**。第 4 章是「新项目从 0 到 1」的固定路线；已有项目按手头要办的事查表进入对应小节，每节给出适用时机、技能链、样例命令与产出，不用按顺序全部走一遍。第一次接手这个项目先从 5.1 做；其余场景只在真正遇到时查。

| 你要做的事（工作场景） | 小节 | 技能主线 | 主要心法 |
|---|---|---|---|
| 第一次接手旧项目、把项目看懂并补上底账 | 5.1 | 建档 → 摸底 → 清障 → 补验收 | 1 / 3 / 5 / 6 |
| 继续迭代：加新功能、做小需求 | 5.2 | 对齐 → to-spec → to-tickets → tdd → 验收 | 1 / 2 / 3 / 5 |
| 修 bug、修回归、紧急故障后补根因 | 5.3 | tdd 复现 → sharpen 根因修复 → 回归验收 → correct 防复发 | 5 / 2 / 6 |
| 架构重构、拆模块、大范围迁移 | 5.4 | improve-codebase-architecture → grilling → sharpen → to-tickets → tdd / 回归 | 2 / 1 / 5 |
| 性能优化、把某条链路提速 | 5.5 | sharpen 定指标 → 定位瓶颈 / 找结构机会 → 基准与回归 → 前后对比验收 | 2 / 5 |
| 精简代码、删重复与死代码 | 5.6 | sharpen 定减法目标 → 删除测试 → 回归与行为等价验收 | 2 / 5 |
| 同一个错误反复被纠正 | 5.7 | correct → retro | 6 / 5 |
| Agent 规则、提示词、文档膨胀或失效 | 5.8 | no-prose → retro / correct | 6 |
| 缺端到端验收、需要维护验证技能 | 5.9 | create-verification-skill / maintain-verification-skill | 5 |
| 方案设计、技术选型、架构评审拍板 | 5.10 | grilling / reframe / sharpen → 写 ADR 与术语表 | 1 / 2 / 3 / 5 |
| 会话收尾、复盘、交接或同步进展 | 5.11 | retro / handoff / bro | 5 / 6 / 4 / 1 |

> **通用前置**：任何场景开始时如果自己或 Agent 对目标没把握，先回到 4.1 节的四个对齐技能（`in-your-own-words`、`grilling`、`reframe`、`sharpen`）；先复述确认再动手。

**本章心法地图**：5.1 建档用心法 1 / 3 / 6、摸底用心法 2 / 1、清障用心法 6、补验收用心法 5；5.2 重复心法 1 / 2 / 3 / 5；5.3 是心法 5（先复现取证）+ 心法 2（根因别打补丁）+ 心法 6（防复发）；5.4–5.6 都是心法 2 定高目标 + 心法 5 对比验收（5.4 叠加心法 1 对齐边界、3 借术语）；5.7–5.8 是心法 6 的主场；5.9 是心法 5；5.10 是心法 1 / 3 / 2 / 5；5.11 用心法 5 收口、心法 6 复盘、心法 4 说人话、心法 1 做跨会话交接。

### 5.1 接手已有项目：建档 → 摸底 → 清障 → 补验收

**适用**：第一次接手一个旧项目，或要给长期缺说明、缺验收的项目建立底账。**只接手不加功能**也走这一节，做到补验收后接 5.11 的 `/retro` 即可。

```text
建档（补齐 AGENTS.md / GLOSSARY.md / docs）→ 摸底（improve-codebase-architecture）
→ 清障（no-prose / correct / retro）→ 补验收（create-verification-skill）
```

#### 第一步：建档：旧项目没有说明，先补最小文件

旧项目最缺的不是长篇文档，而是 3.5 节列出的长期文件：导航、领域词、决策记录和可运行的验收。先补齐最小版本，再谈改动。

**把项目跑起来并画出地图**

1. 让 Agent 从 `package.json`、`Makefile`、`README`、CI 配置里找出启动、测试、检查命令，用空数据或种子数据在本机跑通。
2. 让它输出项目地图：目录结构 → 模块职责 → 入口（路由/命令）→ 一条真实用户路径上的数据流 → 外部依赖，整理成 `docs/architecture/overview.md`。
3. 用 `git log --oneline` 看最近半年高频改动的文件，先知道项目重心在哪；系统性架构摸底放在本节第二步。

**按 3.5 节补齐管理内容（最小版）**

| 长期文件（见 3.5 节） | 旧项目没有时怎么补 | 用什么 |
|---|---|---|
| `AGENTS.md`（兼容 Claude Code 时只留它，或加一份写 `@AGENTS.md` 导入的 `CLAUDE.md`） | 只写三样：目录导航指针、启动/测试/检查命令、不能触碰的硬约束；不写教程。多平台以 `AGENTS.md` 为主，`CLAUDE.md` 只有 VS Code Local harness、Claude Code、DSH 等读取（见 3.5） | 让 Agent 起草 → `/no-prose` 精简 → `/correct` 日后维护「规则 ↔ 执行手段」对照表 |
| `GLOSSARY.md` | 从模型、路由、数据库表和领域用语里提取 10–20 个核心术语，每个一句白话解释 | `/reframe` 帮找专业词；或让 Agent 归纳后逐条向你确认 |
| `docs/architecture/overview.md` | 模块地图与关键数据流（上面地图的产出） | 直接让 Agent 整理，随后由本节第二步的架构报告补充 |
| `docs/adr/` | 从提交历史、README、评审意见反推关键决策（为什么选这个库、为什么不采用某方案），只记判断类内容 | 让 Agent 提议、你确认后写入，文件按编号命名 |
| `CODING_STANDARDS.md` | 只留评审时的判断类规范；机械规则交给 lint 与测试 | `/retro` 给建议，`/no-prose` 删掉无用文字 |
| 验证技能 `verify-shop/` | 启动、驱动、证据、清理四件事 + 功能地图 | `/create-verification-skill` 生成后按 3.5 节放入所在平台的项目级或全局技能目录（见 5.9） |
| issue tracker 或 `.scratch/` | 没配 tracker 就先用本地 `.scratch/<feature-slug>/issues/` | `/setup-matt-pocock-skills`，或直接 `/to-spec`、`/to-tickets` |

不要一次写全：只建上面这几样，其余交给技能按需产出；能用代码、类型、lint、测试挡住的规则不要写成文字，`/no-prose` 会按消融实验删掉没用的段落。

**让人或新会话快速理解项目**

1. 读 `AGENTS.md`（约 3 分钟）：先拿到仓库地图和可用命令。
2. 读 `docs/architecture/overview.md` 与 `GLOSSARY.md`（约 10 分钟）：知道模块边界和术语。
3. 跟着一条真实路径走一遍（约 15 分钟）：例如「下单 → 支付回调 → 取消订单」，用 `/verify-shop` 或验证技能里的 `features/` 功能地图驱动应用并看证据（截图、响应体、数据库状态）。
4. 看热点与取舍：近期高频改动的文件、`improve-codebase-architecture` 报告、`docs/adr/`，知道哪里最容易出问题、为什么这么设计。
5. 让 AI 复述校验：让它用大白话复述模块边界、数据流、主要风险和未确认问题（`/in-your-own-words` 或直接提问）；说不清的地方回代码求证，补进 `docs/` 或 `GLOSSARY.md`。

**心法对照**：把项目真正跑起来、跟着真实路径看截图/数据，是**心法 5（用实证验收）**的前置演练；能用代码/类型/lint/测试挡住的规则不写成文字、用 `/no-prose` 删无用段落，是**心法 6（倒金字塔纠错，文字是负债）**；`GLOSSARY.md` 与 `/reframe` 对应**心法 3（借专业术语）**；让 AI 复述校验对应**心法 1（先对齐目标）**——先确认它真懂了这个项目，再让它改。

#### 第二步：摸底：先找热点，再定方案

- **`/improve-codebase-architecture`**：样例 `/improve-codebase-architecture` → 读取 `GLOSSARY.md`、`docs/adr/`，按提交热点发现 `orders/`（订单模块）与支付回调耦合严重，输出含候选卡片、前后对比和推荐等级的 HTML 报告（写到 `%TEMP%\architecture-review-<时间戳>.html`，不进仓库）。选一个候选，例如「拆出订单状态机」。
  - 去向：报告在临时目录，后续会话不会自动读到；要立项就复制整理到仓库的 `docs/architecture/2026-12-orders.md`，并在 `AGENTS.md` 加一行导航指针。
- **`/grilling`**：样例 `/grilling 把订单状态机和支付回调拆开` → 逐轮问清接口、状态迁移、事务边界、迁移步骤与回滚方案；讨论中命名的领域概念会同步写进 `GLOSSARY.md`，你拒绝候选且有长期理由时可记一条 ADR。（该技能选定候选后本会调用 `grilling` 与未安装的 `domain-modeling`，所以这里手动 `/grilling` 补齐。）
- **`/sharpen`**：样例 `/sharpen 重构订单状态机，要求回归测试全绿且下单链路 P95 不劣化` → 把范围做深并定出客观验收标准。
  - 去向：关键决策（状态机选型、迁移策略）写入 `docs/adr/0007-order-state-machine.md`（ADR 文件按编号命名）。

> 选定候选并要落地实施时，接着走 5.4 的拆票、expand–contract 与逐票回归；本节只负责找机会与对齐方案。

**心法对照**：`improve-codebase-architecture` 找结构机会、`sharpen` 把目标抬高（P95 不劣化），对应**心法 2（敢定高目标）**——接手老项目同样别只打补丁；`grilling` 对齐接口、事务边界与回滚方案，对应**心法 1（先对齐目标）**；讨论中命名的领域词写进 `GLOSSARY.md`，对应**心法 3（借专业术语）**；`sharpen` 要求的可验证指标则是**心法 5（用实证验收）**的验收口径；架构报告太长或要讲给非技术同事时，用 `/bro` 用人话讲重点，对应**心法 4（让 AI 说人话）**。

#### 第三步：清障：打理 Agent 的工作环境

- **`/no-prose`**：样例 `/no-prose` → 精简 `AGENTS.md`、规则、技能与架构/规格文档，能机械检查的改成代码/类型/lint/测试，剩下的用 A/B/C 盲测消融决定去留（完整流程见 5.8）。
- **`/correct`**：样例 `/correct 最近 3 次回退都是因为改订单状态时忘了回补库存` → 把历史重复错误按「架构 > 类型 > lint/CI > 测试 > 文档」固化防错（完整流程见 5.7）。
- **`/retro`**：样例 `/retro 复盘上一轮修订单 bug 的会话` → 找出导航、检查、指令文件等环境改进点，是否落地由你决定（见 5.11）。

**心法对照**：这一步是**心法 6（倒金字塔纠错，文字是负债）**的主场；`correct` 要求每个新检查先在真实历史错误上失败，又用了**心法 5** 的实证思路。

#### 第四步：补验收：create-verification-skill

- 样例：`/create-verification-skill Django 商城：启动 python manage.py runserver，核心路径为下单、支付回调、取消订单`
- 产出与去向：生成 `verify-shop` 技能与功能地图，复制到所在平台的项目级或全局技能目录并提交仓库（完整路径与维护方式见 5.9）；之后每次改动调用 `/verify-shop` 驱动真实应用取证。

**心法对照**：**心法 5（用实证验收）**——旧项目原来只有零散单元测试、没有端到端验收，这一步补上「跑真实应用 + 截图/录屏取证」的能力，后续每次迭代都用同一套证据验收。

### 5.2 继续迭代：加新功能、做小需求

**适用**：项目已经接起来，需要持续加功能或改需求；与第 4 章新项目走同一套流程。

- **先对齐**：`/in-your-own-words 订单列表增加按状态筛选，并显示各状态数量`；不清楚就 `/grilling`（接口、权限、分页等隐含决策）、缺词就 `/reframe`、想设更高目标就 `/sharpen`（如 P95 < 100ms）。用法与样例见 4.1。
- **再定稿与拆票**：`/to-spec 订单列表增加按状态筛选` → 发布 issue #128（未配置 tracker 时先按提示运行 `/setup-matt-pocock-skills`）；`/to-tickets #128` → 拆成纵切票，本地模式写到 `.scratch/order-filter/issues/`，标明 Blocked by，宽改动用 expand–contract。
- **实现与验收**：每张票 `/tdd 实现 #129 ...`，命名沿用 `GLOSSARY.md` 与 `docs/adr/`；完成后用 `/verify-shop` 与测试套件验收，留截图/响应证据；实现中发现结构或性能问题分别转 5.4 / 5.5 / 5.6。
- **收尾**：按 5.11 做 `/retro`、`/handoff`、`/bro`。

**产出与去向**：spec 在 issue tracker（`AGENTS.md` 可加一行 `订单筛选规格见 issue #128`）；票据在 tracker 或 `.scratch/order-filter/issues/`；代码与测试进仓库；验证证据由 `/verify-shop` 产生。

**心法对照**：对齐阶段按需取用**心法 1（先对齐目标）**、**心法 3（借专业术语）**、**心法 2（敢定高目标）**；规格与票据延续心法 1 的共识；`tdd` 与 `/verify-shop` 是**心法 5（用实证验收）**。老项目迭代和新项目走的是同一套心法。

### 5.3 修 bug：复现 → 根因修复 → 回归验收 → 防复发

**适用**：修缺陷、修回归；线上紧急故障也走这套——先止血缩小影响，事后仍要补复现测试与根因修复。原则：别让 AI「少改点凑合」，补丁会被后面的 AI 当成标准。

```text
/tdd 写失败复现测试 → /sharpen 定目标做根因修复 → /tdd 最小实现跑绿
→ 回归测试 + /verify-shop → 同错再发时 /correct → /retro
```

- **先复现（心法 5）**：`/tdd 修复：取消订单后库存未回补` → 先在公共接口 seam 写能稳定复现的失败测试（如 `test_cancel_order_restocks_inventory`），确认它真实失败，证明 bug 存在；现象说不清先 `/in-your-own-words` 或 `/grilling` 对齐复现步骤与预期。
- **根因修复（心法 2）**：`/sharpen 根因修复：取消订单不回补库存，要求回归测试全绿且不改公共接口` → 让它查清根因、给出彻底改法，而不是加特判补丁；拿不准的方案先让 AI 做原型或列候选再拍板。
- **回归验收（心法 5）**：逐个跑失败测试变绿；跑全量测试与 `/verify-shop`，用截图/响应体/数据库状态证明真实路径恢复（如取消订单后库存记录与页面一致）。
- **防复发（心法 6）**：若同类错误出现两次以上，`/correct 最近 3 次回退都是因为改订单状态时忘了回补库存`，把防错固化到架构、类型、lint 与测试（新检查先在真实历史错误上失败，见 5.7）；需要复盘流程问题用 `/retro`（5.11）。

**产出与去向**：回归测试与修复代码提交进仓库；`/verify-shop` 证据附在提交/PR 说明；防复发检查进测试/lint，规则对照表进 `AGENTS.md`（见 3.5 节）。

**心法对照**：先写复现失败测试、前后证据对比是**心法 5（用实证验收）**；拒绝打补丁、要求根因级彻底修是**心法 2（敢定高目标）**；`correct` 把防错变成不可能犯错的机制是**心法 6（倒金字塔纠错，文字是负债）**。

### 5.4 架构重构、拆模块与大范围迁移

**适用**：模块耦合深、越改越容易牵连、需要拆模块、换核心实现，或做跨多处的宽范围迁移（换框架、换存储、批量改接口）。

```text
/improve-codebase-architecture 找候选 → /grilling 对齐边界与回滚
→ /sharpen 定验收 → 写 ADR → /to-spec → /to-tickets（expand–contract）
→ 逐票 /tdd 或回归 → /verify-shop 验收
```

1. **找结构机会**：`/improve-codebase-architecture` → 读取 `GLOSSARY.md`、`docs/adr/`，按提交热点找出 `orders/`（订单模块）与支付回调耦合严重，输出 HTML 报告（写到 `%TEMP%\architecture-review-<时间戳>.html`，不进仓库）；选定候选，例如「拆出订单状态机」。要立项就把报告整理到 `docs/architecture/2026-12-orders.md`，并在 `AGENTS.md` 加导航指针。
2. **对齐边界（心法 1）**：`/grilling 把订单状态机和支付回调拆开` → 逐轮问清接口、状态迁移、事务边界、迁移步骤与回滚方案；命名的领域词同步写进 `GLOSSARY.md`，拒绝候选且有长期理由时记一条 ADR。（该技能选定候选后本会调用 `grilling` 与未安装的 `domain-modeling`，所以手动 `/grilling` 补齐。）
3. **定目标和验收（心法 2 / 5）**：`/sharpen 重构订单状态机，要求回归测试全绿且下单链路 P95 不劣化` → 把范围做深并定出可验证的验收标准；关键决策（状态机选型、迁移策略）写入 `docs/adr/0007-order-state-machine.md`。
4. **拆票实施**：`/to-spec` 定稿规格 → `/to-tickets` 拆成纵切票；宽重构/迁移采用 expand–contract（先扩展新旧并存，再分批迁移，最后收缩删旧），先做 prefactor（让后续改动变容易的预重构）。
5. **逐票回归与验收**：每张票用 `/tdd` 小步改或补测试，跑回归测试 + `/verify-shop`，用前后对比（结构图、测试结果、P95 数据）验收。

**产出与去向**：架构报告整理进 `docs/architecture/`，ADR 进 `docs/adr/`，术语进 `GLOSSARY.md`，票据在 tracker 或 `.scratch/`，测试与代码进仓库；报告太长或要讲给非技术同事时用 `/bro` 说人话（心法 4）。

**心法对照**：找结构机会、`sharpen` 把目标抬高（P95 不劣化）是**心法 2（敢定高目标）**——接手老项目同样别只打补丁；`grilling` 对齐接口、事务边界与回滚方案是**心法 1（先对齐目标）**；领域词进 `GLOSSARY.md` 是**心法 3（借专业术语）**；可验证指标与回归/前后对比是**心法 5（用实证验收）**。

### 5.5 性能优化：把速度提到可验证的目标

**适用**：接口慢、页面卡、资源占用高，或想挑战数量级提速。

- **定指标（心法 2）**：`/sharpen 订单列表 P95 从 800ms 降到 150ms`（P95：95% 的请求耗时低于该值）→ 让 AI 先定清口径、数据规模与测量方法，能用实验回答的先做原型对比。
- **定位瓶颈**：先测量再改——让 AI 用 profiling 或基准脚本找热点；瓶颈来自结构问题时用 `/improve-codebase-architecture` 找结构机会；方案有取舍时用 `/grilling` 对齐。
- **先补基准与回归（心法 5）**：`/tdd` 先写性能基准或回归测试并确认现状基线，功能回归同步跑，避免优化破坏行为。
- **实施与对比验收（心法 5）**：小步优化、每步复测，用前后数据对比（如 P95 800ms → 150ms）和 `/verify-shop` 证据验收，不认「感觉快了」。

**产出与去向**：基准/回归测试与代码进仓库；前后对比数据写进提交/PR 或 `docs/`；架构取舍记 `docs/adr/`。

**心法对照**：`sharpen` 把 150ms 这种高目标定成可测指标对应**心法 2（敢定高目标）**；先建基线、优化后用前后数据说话对应**心法 5（用实证验收）**。

### 5.6 精简代码：不破坏功能的减法

**适用**：代码重复、模块过厚、遗留死代码，或想「不破坏功能的前提下删掉一半代码」。

- **定减法目标（心法 2）**：`/sharpen 不破坏功能的前提下把订单模块代码量减半` → 明确删除范围、必须保留的行为和客观口径（删除行数、重复率、测试全绿）。
- **用删除测试找目标**：`/improve-codebase-architecture` → 看删除测试（删掉它会把复杂度集中起来，还是只是搬个家）判断哪些模块可删、可合并；`/grilling` 确认保留行为与兼容边界。
- **行为等价验收（心法 5）**：先用 `/tdd` 补齐关键行为回归测试（或复用 `/verify-shop`），删完跑全量测试 + `/verify-shop`，证明行为不变、无遗漏调用方；宽范围删除用 expand–contract 分步收缩。

**产出与去向**：删减后的代码与回归测试进仓库；删除前后代码量/复杂度对比数据附在提交说明；需要长期解释的决定写 `docs/adr/`。

**心法对照**：敢定「删一半」的减法目标对应**心法 2（敢定高目标）**；删除测试与前后对比、行为等价证明对应**心法 5（用实证验收）**。

### 5.7 同一个错误反复出现：correct

**适用**：你再次纠正 Agent 同一类错误，或同一类回退/评审意见出现两次以上。

- 样例：`/correct 最近 3 次回退都是因为改订单状态时忘了回补库存`
- 动作：从提交、回退、评审意见中归类重复错误（同一类出现两次才算）；按 **架构 > 类型 > lint/CI > 测试 > 文档** 的顺序从根因让它变得不可能（能改架构/类型/数据库约束/lint/测试挡住的先上手段），最后才在 `AGENTS.md` 补规则；每个新检查都要证明能在真实历史错误上失败；维护「规则 ↔ 执行手段」对照表。
- 去向：测试与检查进仓库，对照表写进 `AGENTS.md`（见 3.5 节）；配套复盘用 `/retro`（5.11），规则文字膨胀用 `/no-prose`（5.8）。

**心法对照**：这是**心法 6（倒金字塔纠错，文字是负债）**的主场；「新检查先在真实历史错误上失败」又用**心法 5（用实证验收）**。

### 5.8 规则 / 提示词 / 文档膨胀或失效：no-prose

**适用**：`AGENTS.md`、`CLAUDE.md`、规则/技能、架构/规格文档越写越长、互相冲突或写了没用。

- 样例：`/no-prose`
- 动作：审计 `AGENTS.md`、`CLAUDE.md`、`.cursor/rules/**`、`.cursor/skills/**`、架构/规格文档，列出每个文件的体积与处理方案：如把「禁止直接改库存表」改成 SQL 检查或测试，把根 `AGENTS.md` 精简成约束 + 导航指针；剩下的文字用 A/B/C 盲测消融决定去留（见 3.3）。
- 去向：改后的指令文件在会读取它的平台上每轮自动加载，规则、技能按各自机制加载；提交进仓库。残留的重复错误交 `/correct`（5.7），会话改进建议交 `/retro`（5.11）。

**心法对照**：**心法 6（倒金字塔纠错，文字是负债）**——能用代码、类型、lint、测试挡住的规则不写成文字，其余用消融验证是否值得保留。

### 5.9 缺端到端验收 / 维护验证技能：create-verification-skill

**适用**：项目只有零散单元测试、没有端到端验收，或核心功能变化后要更新功能地图。

- 样例：`/create-verification-skill Django 商城：启动 python manage.py runserver，核心路径为下单、支付回调、取消订单`
- 产出与去向：生成 `verify-shop` 技能与功能地图（同 4.4），按 4.4 的位置复制到所在平台的技能目录（如 `.github/skills/`、`.claude/skills/`、`.zcode/skills/`、`.agents/skills/`、`.dsh/skills/`、`.workbuddy/skills/` 下的 `verify-shop/`，或对应全局目录；DSH 也可把 `.cursor/skills` 加进 `Config.customSkillDirs`）并提交仓库；之后每次改动调用 `/verify-shop` 驱动真实应用取证。功能地图用 `/maintain-verification-skill` 维护。
- 缺单元测试时：同一阶段用 `/tdd` 在公共接口 seam 上补关键行为测试；只有真的跑起应用并留下截图/响应/数据库状态，才算端到端证据。

**心法对照**：**心法 5（用实证验收）**——旧项目原来只有零散单元测试、没有端到端验收，这一步补上「跑真实应用 + 截图/录屏取证」的能力，后续每次迭代都用同一套证据验收。

### 5.10 方案设计、技术选型与评审拍板

**适用**：还没动手，需要定接口、数据模型、技术选型或迁移策略，或方案拿不准、需要评审。

```text
对齐问题（in-your-own-words / grilling）→ 缺词 reframe / 拉高目标 sharpen
→ 实验或原型对比 → 写 ADR / GLOSSARY → 落地接 to-spec / to-tickets
```

- **对齐问题（心法 1）**：`/in-your-own-words 订单状态机方案` 先确认理解；决策多时 `/grilling 订单状态机选型：自建枚举还是引入状态机库` → 逐轮问清前置条件，事实由 AI 查，决定你拍板。
- **借术语与拉高目标（心法 3 / 2）**：概念说不清用 `/reframe`；想多看几种方案或定高目标用 `/sharpen`，能用实验回答的先让 AI 做原型/录屏对比（心法 5）。
- **沉淀决策**：定下来的领域词写 `GLOSSARY.md`；关键取舍写 `docs/adr/<编号>-<slug>.md`（选了什么及理由、否定了什么及原因），在 `AGENTS.md` 加导航指针；需要落地时接 `/to-spec`、`/to-tickets`。

**心法对照**：`in-your-own-words` / `grilling` 是**心法 1（先对齐目标）**；`reframe` 是**心法 3（借专业术语）**；`sharpen` 与原型对比是**心法 2（敢定高目标）**与**心法 5（用实证验收）**。

### 5.11 收尾：复盘、交接与同步进展

**适用**：一轮任务做完、会话要结束、要换模型/Agent，或上下文很长需要同步进展。

- **`/retro`**：样例 `/retro 复盘上一轮修订单 bug 的会话` → 只给环境改进建议（如「找文件花了 20 分钟，应在 `AGENTS.md` 加目录导航指针」），是否落地由你决定；值得落地的改到 `AGENTS.md` / `CODING_STANDARDS.md` / 测试并提交（见 3.5 节）。
- **`/handoff`**：样例 `/handoff 订单筛选已完成，剩 #131 前端联调，新会话继续` → 交接文档写到 `%TEMP%`（引用已有 issue/提交，做脱敏）；新会话把内容贴给 AI 或让 AI 读取该路径。
- **`/bro`**：样例 `/bro` → 把上一段技术说明翻译成人话，用于同步进展或向非技术同事解释；不产生文件。架构报告或方案太长时也用它讲重点。

**心法对照**：验收收口是**心法 5（用实证验收）**；`retro` 是**心法 6（倒金字塔纠错，文字是负债）**的复盘入口——优先把教训变成自动检查或结构约束，删掉无用规则；`handoff` 把对齐结果与进度压缩给下一会话，是**心法 1** 的跨会话延续；`bro` 对应**心法 4（让 AI 说人话）**。

**常见场景组合**

- **只接手不加功能**：5.1 建档 → 摸底 → 清障 → 补验收 → `/retro`（5.11）。
- **接手后迭代新需求**：5.1 → 5.2（对齐 → to-spec → to-tickets → tdd → 验收）→ 5.11。
- **重构 / 性能 / 精简专项**：5.10 拍板 → 5.4 / 5.5 / 5.6 → 回归验收（`/verify-shop`）→ 5.11。
- **持续改进**：5.7 `/correct` + 5.8 `/no-prose` + 5.11 `/retro`，把一次教训变成长期能力。

## 6. 一页记忆口令

```text
新项目：对齐 → 写规格 → 拆票 → 建验收 → TDD → 复盘
接手老项目：建档 → 摸底架构 → 清规则/纠错 → 补验收 → 复盘
迭代新需求：对齐 → to-spec → to-tickets → tdd → 验收 → 收尾
修 bug：先复现测试 → 高目标做根因修复 → 回归验证 → correct 防复发
重构 / 性能 / 精简：sharpen 定高目标 → 找结构机会 → 基准或回归 → 前后对比验收
日常治理：correct 防复发 → no-prose 清文字负债 → retro 复盘
```

## 7. 调用方式与注意事项

### 调用方式

- 14 个技能里有 12 个设置了 `disable-model-invocation: true`（见各技能 `SKILL.md` 文件头部的 YAML 元数据），不会出现在模型的自动技能列表里，只能由用户通过 `/技能名` 手动调用；不调用就不占上下文。
- 只有 `grilling` 和 `tdd` 没有该限制，模型可以按需自动调用，也可以手动触发。
- 不是每个任务都要走完全部技能。`bro`、`handoff` 可按需穿插，其余按「当前困境」、第 4 章新项目路线和 5 章场景速查选用。

### 相关配套依赖

以下技能/命令被上述技能的正文引用，但当前全局目录没有安装它们；对应步骤可能需要补齐配套技能，或手动调整执行方式：

- `to-spec`、`to-tickets`：假定 tracker 和 triage（问题分类）标签词汇已经提供，否则会要求运行 `/setup-matt-pocock-skills`。
- `tdd`：引用了 `codebase-design` 和 `code-review`。
- `improve-codebase-architecture`：引用了 `codebase-design` 和 `domain-modeling`（选定候选后还会调用已安装的 `grilling`）；它输出的 HTML 报告用 CDN 加载 Tailwind 与 Mermaid，离线打开会缺样式和图表。
- `retro`：要求调用 `writing-for-agents`。
- `no-prose`：引用了 `principle-encode-lessons-in-structure` 和 `poteto-mode` 的评估手册。
- `create-verification-skill`：提到后续可用 `/maintain-verification-skill` 维护功能地图；它生成的技能默认在 `.cursor/skills/verify-<app>/`，六个平台默认都不扫描该目录，需按 3.5 节复制到所在平台的技能目录。

## 8. 如何安装

安装插件：首先打开 GitHub Copilot、Claude Code、ZCode、Codex、DeepSeek Harness（DSH）、WorkBuddy，然后在聊天对话框中粘贴以下内容，回车等待安装完成。

把下面的 skills 都安装到全局 skill 目录：

- https://github.com/cursor/plugins/tree/main/pstack/skills/in-your-own-words
- https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling
- https://github.com/cursor/plugins/tree/main/pstack/skills/reframe
- https://github.com/cursor/plugins/tree/main/pstack/skills/sharpen
- https://github.com/mattpocock/skills/tree/main/skills/engineering/to-spec
- https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets
- https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill
- https://github.com/cursor/plugins/tree/main/pstack/skills/bro
- https://github.com/cursor/plugins/tree/main/pstack/skills/correct
- https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose
- https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd
- https://github.com/mattpocock/skills/tree/main/skills/engineering/retro
- https://github.com/mattpocock/skills/tree/main/skills/engineering/improve-codebase-architecture
- https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff
