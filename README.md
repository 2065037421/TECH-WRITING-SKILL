# tech-writing

一个用于写中文技术文档的 Agent Skill，覆盖**设计方案 / RFC、线上故障复盘（Postmortem）、技术调研选型、系统架构说明、文档润色与简单架构配图**。

这个 Skill 主要用来改善 AI 写技术文档时常见的几个毛病：

1. **汇报腔和套话多**：容易套用“背景与价值 / 三大核心抓手 / 预期收益与展望”，把连贯推导切碎成满屏 `- **xxx**：...` 清单，偶尔还会顺手补上没有来源的数字或承诺。
2. **自审容易漏掉盲区**：在同一个上下文里写完自己检查，脑子里带着未写进正文的背景，容易漏掉前提条件、异常边界和 MVP 范围切分。
3. **配图不实用**：默认位图生图或海报风模板经常把正文句子塞进框里，装饰元素多、偶有穿线叠字，不太适合直接放进正式评审文档。

---

## 工作流

![tech-writing 工作流](assets/workflow.png)

根据任务类型走两条路径：

- **新写 / 重构文档（三阶段）**：
  - **Stage 1（起草与配图）**：按因果逻辑写出连贯正文；涉及拓扑或状态变化时生成简洁的 SVG 架构图（通过本地脚本导出 2x PNG 并检查排版）；缺少的数据或待拍板项显式标出 `> **[TODO｜...]**`。
  - **Stage 2（零上下文盲读 + 工程核查）**：默认拉起一个**无历史上下文的独立 Subagent**，只看初稿和检查清单，以陌生读者视角指出理解障碍（未明说前提、歧义、前后矛盾）和工程落差（边界漏洞、偷懒 TODO、MVP 范围过宽），再由主对话局部补漏。环境不支持 Subagent 时退化为同上下文清单自审。
  - **Stage 3（去 AI 味与事实保真终审）**：过一遍内置的 `Humanizer-zh` 终审层，清理模板化表达和排版问题，同时核对不编造数据、不改变不确定性口径。
- **局部修改 / 纯润色（快车道）**：直接进入 Stage 3，尽量保留原意与原有结构，不擅自扩写或加图。

---

## 主要约定

- **因果用散文，结构看需要**：主体推导用连贯段落讲清“为什么单一手段不够 → 方案与取舍 → 边界与回滚”；不机械禁用列表和表格，并列要点、时间戳分段或文末待拍板清单按表达需要自然使用。
- **兼顾边界细节与 MVP 分层**：靠系统原理能推演清楚的机制（错误分类、防假活、并发风暴、优雅排空、回滚语义等）尽量写清；遇到明确要求 MVP 的场景，显式区分首期底线与后续演进。
- **克制的矢量配图 + 自检**：
  - 正式架构图 / 前后状态对比图：白底黑灰、单强调色、框内只写实体名，通过 `scripts/render-diagram.sh` 调用本地无头 Chrome/Chromium 导出 2x PNG 并检查是否有遮挡或叠线；
  - 概念草图路由到 `excalidraw-diagram`；纯仓库轻量时序/状态机路由到 Mermaid；不用位图生图工具画技术图。
- **缺事实就留白**：缺少监控数据、线上配置或压测阈值时不脑补，就近标 `TODO`；润色时不把“暂估 / 计划”改成“确定 / 已完成”。

---

## A/B 对比（相同输入下的产出差异）

在 4 个典型场景下，对比**无 Skill 直接生成（A）**与**启用 `tech-writing`（B）**的产出差异：

| 场景 | A：无 Skill 直接生成 | B：启用 `tech-writing` |
| :--- | :--- | :--- |
| **设计方案**<br>（KV Cache 故障隔离） | 偏标准大纲模板，ASCII 静态框图；默认用连续失败计数且未做单批去重，漏掉间歇性丢包穿透与 Fail-Open 退出条件 | 顺因果说明单一手段盲区；经 Stage 2 盲读补齐滑动窗口失败率、多对端误伤归因与 MVP 分层，附改造前后 2 张 SVG/PNG 对比图 |
| **线上故障复盘**<br>（网关连接池雪崩） | 完整套用 SRE 复盘表头与多列 Action 表，直接沿用笔记里“连接翻倍打满 FD”的假设，仅画静态拓扑 | 先算连接数账并质疑原始假设，补齐 Go gRPC 引用计数排空与 Canary 异常禁回推策略，附正常态/雪崩态 2 张对比图 |
| **技术调研选型**<br>（本地元数据索引引擎） | 篇幅均衡、结构规整，无配图；但对未给参数顺手填了若干默认值（如恢复 `< 30s`、内存 `2~4GB`、压测 `1 周`） | 缺失参数全部留白为 `TODO`，提前列出 `BlockKey` 定长前提、模糊快照 LSN 顺序与回滚脏文件清理，附 I/O 路径对比图 |
| **局部纯润色**<br>（10 行短文去 AI 味） | 去除套话效果已较干净，保留清晰列表结构 | 命中快车道未扩写，同样保留列表结构与阈值不确定性；这类短文本润色两者差异不大 |

---

## 适用范围

- **适用**：技术设计方案、RFC、线上故障复盘（Postmortem / RCA）、技术调研选型、系统架构说明、技术文档润色、架构/状态对比图。
- **不适用**：纯代码注释、PR 简短描述、日常聊天问答、周期性工作周报/月报总结。

---

## 目录结构

```text
.
├── SKILL.md                        # Skill 入口、核心原则与工作流
├── rules/
│   ├── narrative-engineering.md    # 因果叙事、MVP 分层与轻量扫读锚点规范
│   └── diagramming.md              # 场景配图路由、SVG 裸图规范与自检步骤
├── reviewers/
│   └── r1-engineering.md           # Stage 2 零上下文盲读 + 工程核查清单
├── references/
│   └── humanizer-zh.md             # Stage 3 去 AI 味与事实保真终审层
├── scripts/
│   └── render-diagram.sh           # 读取 SVG viewBox 并导出 2x PNG 的脚本
├── assets/
│   └── workflow.png                # 工作流示意图
└── LICENSE
```

---

## 安装与使用

将本仓库克隆或复制到对应 Agent 的 Skills 目录即可（需要 `SKILL.md` 及 `rules/`、`reviewers/`、`references/`、`scripts/`）：

```bash
# Claude Code
git clone https://github.com/2065037421/TECH-WRITING-SKILL.git ~/.claude/skills/tech-writing

# Codex
git clone https://github.com/2065037421/TECH-WRITING-SKILL.git ~/.codex/skills/tech-writing

# Gemini / Antigravity
git clone https://github.com/2065037421/TECH-WRITING-SKILL.git ~/.gemini/config/skills/tech-writing

# Cursor（项目级或全局）
git clone https://github.com/2065037421/TECH-WRITING-SKILL.git .cursor/skills/tech-writing
```

### 依赖说明

- **文档写作与润色**：无额外外部依赖。
- **2x PNG 矢量配图导出**：`scripts/render-diagram.sh` 依赖本机已安装 `Google Chrome` 或 `Chromium` 以及 `python3`（用于解析 SVG `viewBox` 宽高）。若环境无 Chrome，仍可直接输出 HTML/SVG 源码或改用 Mermaid / Excalidraw。

---

## 致谢与协议

- Stage 3 去 AI 味与事实保真终审层直接引入自 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（基于 [blader/humanizer](https://github.com/blader/humanizer) 及 [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)），遵循其开源协议。
- 写作结构与配图风格参考了 Cloudflare Postmortem、GitHub Post-Incident Analysis、CockroachDB Architecture Design 与 TiKV RFC 等公开工程文档。
- 本项目基于 [MIT License](LICENSE) 开源。
