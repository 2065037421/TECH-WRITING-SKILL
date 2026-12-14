# 可选：Google Docs 排版美化规范

仅在文档最终交付到 **Google Docs**，且当前环境已安装 `gwscli` 时按需触发。写本地 Markdown、GitHub、Confluence 或纯文本时不触发。

---

## 一、视觉风格（克制、护眼、信息分层）

对齐成熟工程文档的 Google Docs 排版习惯，不引入花哨装饰：

| 元素 | 样式规范 |
| :--- | :--- |
| **页面模式** | 默认切换为无分页模式（`PAGELESS`），消除灰边和分页截断，宽表格更舒展（如需保留分页可加 `--keep-pages`） |
| **TITLE** | 深靛灰 `#0F172A`，20pt 加粗，130% 行距，段后 10pt |
| **H1** | 深海蓝 `#1E3A8A`，15pt 加粗，135% 行距，段前 20pt / 段后 8pt |
| **H2** | 钴蓝 `#1E40AF`，12.5pt 加粗，140% 行距，段前 14pt / 段后 6pt |
| **H3** | 钴蓝 `#1E40AF`，11pt 加粗，140% 行距，段前 10pt / 段后 4pt |
| **正文与列表** | 柔和深炭灰 `#1F2937`，10.5pt，**155% 宽松行距**；正文段后 7pt，列表项段前 2pt / 段后 8pt |
| **表格表头（首行）** | 深海蓝底 `#1E3A8A` + 白色加粗文字 `#FFFFFF`，上下内边距 6pt、左右 8pt |
| **表格数据行** | 极浅灰蓝斑马纹（`#FFFFFF` / `#F8FAFC`）+ 浅灰细边框 `#CBD5E1`，140% 行距 |
| **风险 / 优先级语义高亮** | 单元格含独立 `P0` / `极高` / `阻断` 时标浅红底 `#FEF2F2` + 深红字 `#B91C1C`；含 `P1` / `高` 时标浅琥珀底 `#FFFBEB` + 深橙字 `#B45309` |
| **TODO 留白段落** | 浅灰蓝底色 `#F8FAFC` + 左侧深海蓝细边框，统一左缩进 8pt（清除悬挂缩进），段前 8pt / 段后 10pt |

---

## 二、执行方式（优先走脚本，勿手拼 batchUpdate JSON）

直接调用确定性脚本 `scripts/style-gdoc.py`（零第三方依赖，自动读取文档并分批提交 `gwscli docs update_doc`）：

```bash
# 美化指定 Tab（推荐，避免误动其他 Tab）
python3 scripts/style-gdoc.py --doc-id "<DOCUMENT_ID>" --tab-id "<TAB_ID>"

# 仅预演检查将生成的更新请求数，不写入
python3 scripts/style-gdoc.py --doc-id "<DOCUMENT_ID>" --tab-id "<TAB_ID>" --dry-run
```

> 若用户未指定 `tab-id` 且文档包含多个 Tab，默认只美化第一个 Tab 或先询问确认，避免误改其他 Tab。
