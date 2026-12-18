# DSH Skills 使用指南

> **对齐目标 → 大胆要求 → 实证验收**：把 14 个已安装的全局技能按「需求设计 → 计划实施 → 复盘改进」组织起来。技能只是拐杖，真正要掌握的是背后驾驭 AI 的思想。

- **文档更新时间**：2026-12-18
- **全局技能目录**：`C:\Users\Administrator\.dsh\skills`
- **覆盖范围**：`in-your-own-words`、`reframe`、`grilling`、`sharpen`、`to-spec`、`to-tickets`、`create-verification-skill`、`tdd`、`retro`、`correct`、`no-prose`、`improve-codebase-architecture`、`bro`、`handoff`

## 1. 先记 6 条心法

1. **先对齐目标**：动手前先让 AI 用自己的话复述你的目标和问题（`in-your-own-words`）；如果你自己都说不清，就让它按决策树一轮轮反问你（`grilling`）。多问这一轮，能省掉大量返工。
2. **敢定高目标**：Poteto（土豆姐）的「妄想式提示词」——给 AI 的目标可以稍微离谱，比如「把这段代码提速 100 倍」「不破坏功能的前提下删掉一半代码」「把网站流量做到 100 万」。只要求 80 分，AI 往往只交 70 分；敢要求 120 分，反而可能拿到 99 分。修 bug 也别让它少改点凑合：AI 会模仿仓库里已有的写法，今天的补丁会被后面的 AI 当成标准，宁可要求根因级的彻底重构。只给目标和验收标准，不手把手教每一步；过程中只在登录、密钥等环节配合，最后盯紧审核和验收。
   - 配套技能：任务虚/目标低用 `sharpen` 重写提示词并抬高目标；范围与取舍用 `grilling`；结构级重构/删代码用 `improve-codebase-architecture`；结果必须用 `tdd` 或 `create-verification-skill` 的客观证据验收。
3. **借专业术语**：想不出想要的到底是什么时，让 AI 先教你专业词汇，再用这些词重写需求（`reframe`）——你只能问出你想象得到的东西。例如「打击感不行」说不清，但说出「顿帧」（击中瞬间停顿几十毫秒）AI 立刻知道怎么改。
4. **让 AI 说人话**：上下文很长或同时开很多窗口时，用 `bro` 让 AI 丢掉黑话，像正常人一样把最新进展同步给你。
5. **用实证验收**：不接受「我已经修复好了」这种口头完工；要求把程序真正跑起来，用截图、录屏、性能对比数据或测试结果证明。拿不准的方案，让 AI 做几个原型并录屏对比。这就是 Poteto 说的 `empirical`（基于实证）。
6. **倒金字塔纠错，文字是负债**：同一个错误反复出现时，别只往 `AGENTS.md` 里加规则；按 **架构 > 类型 > lint/CI > 测试 > 文档** 的顺序从顶层让它变得不可能（`correct`）。写给 Agent 看的纯文字规则越长越拖累模型，还可能互相冲突、过时；能用代码/检查约束的就删掉文字，其余用消融实验验证是否值得保留（`no-prose`）。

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
| [`to-spec`](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-spec) | **把已有讨论整理成规格说明** | 不重新访谈，结合当前对话和代码库现状，产出问题陈述、解决方案、用户故事、实现决策、测试决策、范围外事项和补充说明；确认测试 seam 后发布到 issue tracker 并标记 `ready-for-agent`。适合讨论成熟后正式定稿。 |
| [`to-tickets`](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets) | **拆成可独立交付的纵切任务** | 每个 ticket 贯穿必要的数据层、接口层、界面和测试，是一个能独立演示/验证的 tracer-bullet 纵切，并标明阻塞关系。优先做 prefactor；宽重构采用 expand–contract。先确认粒度和依赖，再按顺序发布到 tracker，或写到 `.scratch/<feature-slug>/issues/`。 |
| [`create-verification-skill`](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill) | **建立可重复的真实验收能力** | 调研项目的界面、启动方式、驱动方式、可观察证据和实例隔离方式，生成项目专属验证技能、操作说明及功能地图；并实际跑通一条用户路径证明有效。适合缺端到端验收手段的项目，最好在写代码/第一次验收前完成（验证先行）。 |
| [`tdd`](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) | **约束红—绿—重构循环** | 只在事先确认的公共接口 seam 上测外部行为；每次一个失败测试加最小实现，避免测试耦合内部实现、同义反复和 mock 失真。修 bug 先写能稳定复现的失败测试，再改到通过。适合开发功能和修复缺陷；Poteto 的 TDD 尤其强调 bug 修复先复现。 |

### 3.3 复盘改进：把一次结果变成长期能力

| 技能 | 核心作用 | 具体做什么 / 何时用 |
|---|---|---|
| [`retro`](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro) | **对一次编码会话做复盘** | 读取会话原始记录，从导航、自动化检查、编码规范、全局 `AGENTS.md`、工具成本、无效指令、信息获取等方面找环境改进点并按严重程度呈现。目标是改善下一次 Agent 运行的环境，而不只是总结做了什么。 |
| [`correct`](https://github.com/mattpocock/skills/tree/main/skills/engineering/correct) | **把反复纠正固化成防错机制** | 从提交、回退、评审意见和纠正记录中找出重复错误，按「架构 → 类型 → lint/CI → 测试 → 文档」从根因修复，并证明新检查能在真实历史错误上失败；维护规则与执行手段的对照表。每次你纠正 Agent 或发现同错反复时使用。 |
| [`no-prose`](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) | **审计给 Agent 看的说明文字** | 检查 `AGENTS.md`、`CLAUDE.md`、规则/技能、架构与规格文档；把可机械执行的规则改成代码、类型、lint 或测试并删除对应文字；剩下的文字用 A/B/C 盲测消融实验决定去留。适合规则和文档膨胀或经常失效时。 |
| [`improve-codebase-architecture`](https://github.com/mattpocock/skills/tree/main/skills/engineering/improve-codebase-architecture) | **从代码热点找架构改进机会** | 优先关注近期频繁改动的区域，找浅模块和耦合摩擦，用删除测试判断重构价值，输出带候选卡片、前后对比图和推荐等级的 HTML 报告。选定候选后，再用 `grilling` 和领域建模设计接口。适合老项目摸底或想系统性重构时。 |

### 3.4 辅助工具：随时可用

| 技能 | 核心作用 | 具体做什么 / 何时用 |
|---|---|---|
| [`bro`](https://github.com/cursor/plugins/tree/main/pstack/skills/bro) | **把上一段话翻译成人话** | 去掉术语，更简单、直接地重述最后一条消息。任何阶段觉得解释太技术、听不懂，或长会话后想快速同步进度时使用。 |
| [`handoff`](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) | **写给下一个 Agent 的交接文档** | 把当前会话压缩成交接说明，写入操作系统临时目录。包含写入时间、时效提醒、建议使用的技能、对已有规格/计划/ADR/issue/提交的引用，并做敏感信息脱敏。适合会话结束、切换 Agent/模型或上下文将满时。 |

## 4. 新项目怎么用（从 0 到 1）

1. **对齐需求（按情况选）**
   - 能说清需求 → `/in-your-own-words`，让 AI 复述目标与问题，检查有没有偏差。
   - 说不清需求 → `/grilling`，让它一轮轮反问，把隐性决策和约束问出来。
   - 概念模糊、缺词汇 → `/reframe`，先学专业术语，再用术语重写需求。
   - 任务空泛、想冲高目标 → `/sharpen`，用专家 4 维度把任务做深；可加入高目标（如「性能×100」「删掉一半代码」），并约定用客观证据验收。
2. **定稿**：讨论成熟后 `/to-spec`，把聊天记录提炼成 spec 并发布到 issue tracker。
3. **拆任务**：`/to-tickets` 拆成可独立交付的纵切 ticket，确认粒度与阻塞关系。
4. **验证先行**：`/create-verification-skill` 生成项目专属验收技能（首次或缺少验收时），之后每次改动都能重复验证。
5. **逐个实现**：按依赖顺序做 ticket，调 `/tdd`，一次一个「失败测试 → 最小实现」循环；修 bug 先写复现测试。
6. **收尾**：用验证技能/测试拿证据验收 → `/retro` 复盘改进环境；换 Agent 或上下文满 → `/handoff`；随时可 `/bro`。

```text
对齐（in-your-own-words / grilling / reframe / sharpen）
→ to-spec → to-tickets → create-verification-skill → tdd → 验收 → retro → handoff
```

## 5. 已完成项目怎么用（接手 / 继续迭代）

1. **摸底（先看再改）**
   - `/improve-codebase-architecture`：扫高频改动区域和浅模块，生成 HTML 改进报告；选一个候选。
   - 选定后用 `/grilling` 把接口、范围和取舍问清；方案还虚或想设更高目标 → `/sharpen`。
2. **清障（整理 Agent 工作环境）**
   - `/no-prose`：清掉膨胀/失效的规则文档，能自动检查的改成代码或测试。
   - `/correct`：把反复出现的错误固化为架构、类型、lint 或测试约束。
   - 想了解上一轮哪里低效 → `/retro`。
3. **补验收**：没有可靠验收手段就先 `/create-verification-skill`，否则后面没法证明没改坏。
4. **迭代新需求**：同新项目的 1→5：对齐（`in-your-own-words` / `grilling` / `reframe` / `sharpen`）→ `/to-spec` → `/to-tickets` → `/tdd`。
5. **收尾**：验收 → `/retro`；交接 → `/handoff`；随时可 `/bro`。

> 特殊场景：**只接手不加功能**走 1→3 再 `/retro` 即可；**只修 bug**先用 `/tdd` 写复现失败测试，再定高目标做根因修复（别打补丁），回归验证后用 `/correct` 防止再犯；**性能/精简代码**用 `/sharpen` 定高目标并借助 `/improve-codebase-architecture` 找结构机会，再用测试/验证技能给出客观对比。

## 6. 一页记忆口令

```text
新项目：对齐 → 写规格 → 拆票 → 建验收 → TDD → 复盘
老项目：摸底架构 → 清规则/纠错 → 补验收 → 按新项目迭代 → 复盘
修 bug：先复现测试 → 高目标做根因修复 → 回归验证 → correct 防复发
```

## 7. 调用方式与注意事项

### 调用方式

- 大多数技能设置了 `disable-model-invocation: true`，不会出现在模型的自动技能列表里，适合由用户通过 `/技能名` 手动调用；不调用就不占上下文。
- `grilling` 和 `tdd` 允许模型按需自动调用，也可以手动触发。
- 不是每个任务都要走完全部技能。`bro`、`handoff` 可按需穿插，其余按「当前困境」和两条路线选用。

### 相关配套依赖

以下技能/命令被上述技能的正文引用，但当前全局目录没有安装它们；对应步骤可能需要补齐配套技能，或手动调整执行方式：

- `to-spec`、`to-tickets`：假定 tracker 和 triage 标签词汇已经提供，否则会要求运行 `/setup-matt-pocock-skills`。
- `tdd`：引用了 `codebase-design` 和 `code-review`。
- `improve-codebase-architecture`：引用了 `codebase-design` 和 `domain-modeling`。
- `retro`：要求调用 `writing-for-agents`。
- `no-prose`：引用了 `principle-encode-lessons-in-structure` 和 `poteto-mode` 的评估手册。
- `create-verification-skill`：提到后续可用 `/maintain-verification-skill` 维护功能地图。

### DSH 的项目级路径

`create-verification-skill` 按上游原文会生成到 `.cursor/skills/verify-<app>/`。DSH 默认扫描的项目级技能目录是 `.dsh/skills/` 和 `.agents/skills/`；如果希望 DSH 直接发现生成的验证技能，需要放到这两个目录之一，或在 DSH 中配置对应的自定义技能目录。

### 文件位置与来源

- 全局技能根目录：`C:\Users\Administrator\.dsh\skills`；每个技能目录内均有 `SKILL.md`，上游附带的其他文件（参考文档、`agents/openai.yaml` 等）也一并安装并保持上游内容。
- 技能仓库：`cursor/plugins`（pstack）与 `mattpocock/skills`。

## 8. 如何安装

安装插件：首先打开 GitHub Copilot、Codex、ZCode、DeepSeek Harness、WorkBuddy，然后在聊天对话框中粘贴以下内容，回车等待安装完成。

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
