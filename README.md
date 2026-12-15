# tech-writing

一个用于写中文技术文档的 Agent Skill，覆盖**设计方案 / RFC、线上故障复盘（Postmortem）、技术调研选型、系统架构说明、文档润色与简单架构配图**。

这个 Skill 主要用来改善 AI 写技术文档时常见的几个毛病：

1. **汇报腔和套话多**：容易套用“背景与价值 / 三大核心抓手 / 预期收益与展望”，把连贯推导切碎成满屏 `- **xxx**：...` 清单，偶尔还会顺手补上没有来源的数字或承诺。
2. **自审容易漏掉盲区**：在同一个上下文里写完自己检查，脑子里带着未写进正文的背景，容易漏掉前提条件、异常边界和 MVP 范围切分。
3. **补完细节后容易变长变密**：把边界补齐后如果没有专门的瘦身和重排环节，正文容易堆成大段文字墙，在评审会或 Google Docs 里读起来累。
4. **配图不实用**：默认位图生图或海报风模板经常把正文句子塞进框里，装饰元素多、偶有穿线叠字，不太适合直接放进正式评审文档。

---

## 工作流

![tech-writing 工作流](assets/workflow.png)

根据任务类型走两条路径：

- **新写 / 重构文档（四阶段）**：
  - **Stage 1（起草与配图）**：按因果逻辑写出连贯正文；涉及拓扑或状态变化时生成简洁的 SVG 架构图（通过本地脚本导出 2x PNG 并检查排版）；缺少的数据或待拍板项显式标出 `> **[TODO｜...]**`。
  - **Stage 2（零上下文盲读 + 工程核查）**：默认拉起一个**无历史上下文的独立 Subagent**，只看初稿和检查清单，以陌生读者视角指出理解障碍（未明说前提、歧义、前后矛盾）和工程落差（边界漏洞、偷懒 TODO、MVP 范围过宽），再由主对话局部补漏。环境不支持 Subagent 时退化为同上下文清单自审。
  - **Stage 3（结构重构与篇幅瘦身）**：切换到读者扫读视角做减法与排版——删掉跨章节重复解释、拆开超过 150～200 字的大段文字墙，把参数对比、并列规则、分期落地、监控指标与测试用例转成紧凑表格或简洁列表，同时不删减 Stage 2 补齐的核心边界。
  - **Stage 4（去 AI 味与事实保真终审）**：过一遍内置的 `Humanizer-zh` 终审层，清理模板化表达和排版问题，同时核对不编造数据、不改变不确定性口径。
- **局部修改 / 纯润色（快车道）**：直接进入 Stage 4，尽量保留原意与原有结构，不擅自扩写或加图。

---

## 主要约定

- **因果用散文，结构看需要**：主体推导用连贯段落讲清“为什么单一手段不够 → 方案与取舍 → 边界与回滚”；参数对比、并列要点、时间戳分段或文末待拍板清单按表达需要自然使用表格与列表。
- **先做深、再做轻**：Stage 1～2 专心把工程边界（错误分类、防假活、并发风暴、优雅排空、回滚语义、MVP 分层）推演扎实；Stage 3 专心压冗余、调结构，避免边写边纠结格式。
- **克制的矢量配图 + 自检**：
  - 正式架构图 / 前后状态对比图：白底黑灰、单强调色、框内只写实体名，通过 `scripts/render-diagram.sh` 调用本地无头 Chrome/Chromium 导出 2x PNG 并检查是否有遮挡或叠线；
  - 概念草图路由到 `excalidraw-diagram`；纯仓库轻量时序/状态机路由到 Mermaid；不用位图生图工具画技术图。
- **缺事实就留白**：缺少监控数据、线上配置或压测阈值时不脑补，就近标 `TODO`；润色时不把“暂估 / 计划”改成“确定 / 已完成”。

---

## 适用范围

- **适用**：技术设计方案、RFC、线上故障复盘（Postmortem / RCA）、技术调研选型、系统架构说明、技术文档润色、架构/状态对比图。
- **不适用**：纯代码注释、PR 简短描述、日常聊天问答、周期性工作周报/月报总结。

---

## 目录结构

```text
.
├── SKILL.md                        # Skill 入口、核心原则与四阶段/快车道工作流
├── rules/
│   ├── narrative-engineering.md    # 因果叙事、MVP 分层与轻量扫读锚点规范
│   ├── structure-editing.md        # Stage 3 结构重构、去重瘦身与版式选择规范
│   ├── diagramming.md              # 场景配图路由、SVG 裸图规范与自检步骤
│   └── gdocs-styling.md            # 可选：Google Docs 工程配色与表格美化规范
├── reviewers/
│   └── r1-engineering.md           # Stage 2 零上下文盲读 + 工程核查清单
├── references/
│   ├── humanizer-zh.md             # Stage 4 去 AI 味与事实保真终审层
│   ├── voice.example.md            # 可选：个人文风样本模板（本地复制为 voice.md 生效）
│   └── style-samples/              # 按文体拆分的公开工程文档语感参考样本
│       ├── postmortem.md           # 故障复盘样本（节译自 Cloudflare / GitHub）
│       └── design-rfc.md           # 架构设计与 RFC 样本（节译自 CockroachDB / TiKV）
├── scripts/
│   ├── render-diagram.sh           # 读取 SVG viewBox 并导出 2x PNG 的脚本
│   └── style-gdoc.py               # 可选：通过 gwscli 一键美化 Google Docs 排版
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

### 可选：对齐个人文风

如果希望文档更贴近你自己的表达习惯，可以将 `references/voice.example.md` 复制为 `references/voice.md`（已被 `.gitignore` 忽略），贴入 2～3 段自己平时最顺口的技术文字（约 300～600 字）。起草与终审阶段会自动优先参考其中的句长与语气。

### 依赖说明

- **文档写作与润色**：无额外外部依赖。
- **2x PNG 矢量配图导出**：`scripts/render-diagram.sh` 依赖本机已安装 `Google Chrome` 或 `Chromium` 以及 `python3`（用于解析 SVG `viewBox` 宽高）。若环境无 Chrome，仍可直接输出 HTML/SVG 源码或改用 Mermaid / Excalidraw。
- **Google Docs 一键排版美化（可选）**：`scripts/style-gdoc.py` 依赖 `gwscli` 与 `python3`，仅在交付到 Google Docs 时按需使用。

---

## 致谢与协议

- Stage 4 去 AI 味与事实保真终审层直接引入自 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（基于 [blader/humanizer](https://github.com/blader/humanizer) 及 [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)），遵循其开源协议。
- 写作结构与配图风格参考了 Cloudflare Postmortem、GitHub Post-Incident Analysis、CockroachDB Architecture Design 与 TiKV RFC 等公开工程文档。
- 本项目基于 [MIT License](LICENSE) 开源。
