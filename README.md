# tech-writing

面向中文技术与工程文档的 Agent Skill，覆盖**设计方案 / RFC、线上故障复盘（Postmortem）、技术调研选型、系统架构说明、文档润色与极简工程配图**。

这个 Skill 试图解决 AI 写技术文档时最常见的三个问题：

1. **公文汇报味重**：动辄套用“背景与价值 / 三大核心抓手 / 预期收益与展望”，把因果推导切碎成满屏 `- **xxx**：...` 清单，顺手编造没有来源的数字和承诺。
2. **纸面方案经不起拷问**：在同一个上下文里写完自己审自己，受“知识的诅咒”影响，漏掉前提交代、极端边界条件和 MVP 范围切分。
3. **技术配图塑料感强**：默认位图生图或海报模板把正文句子塞进框里，充满点阵底纹、徽章装饰和穿线叠字，不适合直接放进正式评审文档。

---

## 工作流

![tech-writing 工作流](assets/workflow.png)

Skill 根据任务类型自动走两条路由：

- **新写 / 重构文档（完整三阶段）**：
  - **Stage 1（起草与配图）**：顺着因果写连贯正文，按场景配极简工程裸图（本地导出 2x PNG 并视觉自检），真实缺失的数据或待拍板项显式标出 `> **[TODO｜...]**`。
  - **Stage 2（零上下文盲读 + 工程拷问）**：默认拉起一个**零对话历史的独立 Subagent**，只看初稿和评审指引，以陌生资深工程师视角同时查盲读理解障碍（未明说前提、歧义、前后矛盾）与工程硬伤（边界漏洞、偷懒 TODO、MVP 过设计），再由主对话做外科手术式补漏。环境不支持 Subagent 时退化为同上下文清单自审。
  - **Stage 3（去 AI 味与事实保真终审）**：完整过一遍内置的 `Humanizer-zh` 终审层，清理 AI 套话与排版问题，并执行事实保真门禁（不编造数据、不改变不确定性口径）。
- **局部修改 / 纯润色（快车道）**：直接进入 Stage 3，严格保留原意与原有结构，不擅自扩写或加图。

---

## 核心设计

- **因果用散文，结构看需要**：主体推导用连贯散文讲透“为什么单一手段不够 → 我们的方案与取舍 → 边界保护与回滚”；不机械禁止列表和表格，并列要点、时间戳分段或文末待拍板清单按表达需要自然使用。
- **工程深度与 MVP 分层兼顾**：靠系统原理能推演清楚的机制（错误分类、防假活、防并发风暴、优雅排空、回滚语义）直接写透；遇到强调 MVP 或控制复杂度的场景，显式切分首期止血底线与后续演进项。
- **极简工程裸图 + 视觉自检闭环**：
  - 正式架构图 / 故障前后对比图：内联 SVG 裸图（白底黑灰、单强调色、框内只写实体名、对称网格零交叉），通过 `scripts/render-diagram.sh` 调用本地无头 Chrome/Chromium 导出 2x PNG，并在交付前强制读取 PNG 肉眼自检；
  - 概念推演 / 白板草图：路由到 `excalidraw-diagram`；纯仓库轻量时序/状态机：路由到 Mermaid；禁用默认位图生图画技术图。
- **诚实留白，事实保真**：缺少监控数据、线上配置或压测阈值时严禁脑补，直接就近标 `TODO`；润色不把“暂估/计划”改写成“确定/已完成”。

---

## 盲测效果

我们在 4 类典型工程文档场景下，对无 Skill 基线（Baseline）与 `tech-writing` 终稿进行了**交叉打乱、去标识化的空上下文双盲评审**（由独立 Staff Engineer 视角评审 Agent 对正文与 PNG 配图打分）：

| 场景 | Baseline | tech-writing | 说明 |
| :--- | :---: | :---: | :--- |
| 设计方案（分布式 KV Cache 故障隔离） | 36.5 / 50 | **43.5 / 50** | +7.0；盲读补齐间歇性丢包穿透、多对端误伤归因与 Fail-Open 退出条件，配 2 张对比裸图 |
| 线上故障复盘（推理网关连接池雪崩） | 37.0 / 50 | **44.5 / 50** | +7.5；第一性原理质疑原始笔记连接数假设，补齐 Go gRPC 引用计数排空与 Canary 禁回推 |
| 技术调研选型（本地元数据索引引擎） | 34.5 / 50 | **44.0 / 50** | +9.5；零编造数字，钉住 `BlockKey` 定长前提、模糊快照 LSN 不变量与回滚脏文件清理 |
| 局部纯润色（10 行短文去 AI 味） | 36.0 / 40 | 34.5 / 40 | 命中快车道未扩写，事实保真 9.5/10，与基线处于同一水平线 |

---

## 适用边界

- **适用**：技术设计方案、RFC、线上故障复盘（Postmortem / RCA）、技术调研选型、系统架构说明、技术文档去 AI 味润色、极简工程架构/状态对比图。
- **不适用**：纯代码注释、PR 简短描述、日常聊天问答、周期性工作周报/月报总结。

---

## 目录结构

```text
.
├── SKILL.md                        # Skill 入口、四条原则与三阶段/快车道工作流
├── rules/
│   ├── narrative-engineering.md    # 因果叙事、MVP 分层与轻量扫读锚点规范
│   └── diagramming.md              # 场景配图路由、极简工程裸图规范与自检门禁
├── reviewers/
│   └── r1-engineering.md           # Stage 2 零上下文盲读 + 工程深度拷问清单
├── references/
│   └── humanizer-zh.md             # Stage 3 去 AI 味与事实保真终审层
├── scripts/
│   └── render-diagram.sh           # 自动读取 SVG viewBox 并导出 2x PNG 的脚本
├── assets/
│   └── workflow.png                # 工作流示意图
└── LICENSE
```

---

## 安装与使用

将本仓库核心文件复制到你使用的 Agent 对应的 Skills 目录即可（需要 `SKILL.md` 及 `rules/`、`reviewers/`、`references/`、`scripts/`）：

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
- **2x PNG 矢量配图导出**：`scripts/render-diagram.sh` 依赖本机已安装 `Google Chrome` 或 `Chromium` 以及 `python3`（用于解析 SVG `viewBox` 宽高）。若环境无 Chrome，仍可直接输出 HTML/SVG 源码或切换 Mermaid / Excalidraw。

---

## 致谢与协议

- Stage 3 去 AI 味与事实保真终审层直接引入自 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（基于 [blader/humanizer](https://github.com/blader/humanizer) 及 [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)），遵循其开源协议。
- 叙事结构与极简工程配图规范参考了 Cloudflare Postmortem、GitHub Post-Incident Analysis、CockroachDB Architecture Design 与 TiKV RFC 等公开工程文档实践。
- 本项目基于 [MIT License](LICENSE) 开源。
