---
name: zh-thesis-corpus-polish
description: 使用《中文句型搭配与术语统计库》润色中文学位论文或 LaTeX 章节：按术语库统一术语，按搭配库与句型模板提升匹配率，并为每一节补节首导语、为每一段补段首承接与段尾收束，最后用脚本校验数字/引用不变并编译 PDF。Use when the user mentions 统计库、中文句型搭配、术语库、论文润色、章节润色、节首导语、段首段尾衔接，或要求用《中文句型搭配与术语统计库》处理 .tex/.md/.txt 中文学术文本。
---

# 中文论文统计库润色

## Boundary

**用**：中文学位论文／科研报告章节（优先 `.tex`，也支持 `.md`/`.txt`）的统计库驱动润色；具体包括
术语统一、搭配与句型优化、节首导语、段落间的承接与收束、使用率量化对比。

**不用**：英文论文润色（用 `nature-polishing`）；从零生成新章节或补造实验数据；纯语法校对。
不修改技术事实、数值、公式、图表、标签或引用编号。用户说“润色第四章”但未提统计库时，如果工作区
存在统计库，仍按本技能执行。

## Contract source

- `assets/中文句型搭配与术语统计库.xlsx`：19 个工作表的权威原始库。
- `assets/library_patterns.json`：从统计库正则定义提取的 201 条搭配／句型及频次信息，供脚本评分。
- `assets/library_terms.json`：144 条术语及变体。
- `references/中文句型搭配与术语统计库_说明报告.md`：口径、★ 优先层（D06/D08/D09）与术语统一建议。
- `references/polish-playbook.md`：两轮润色的规则、常用框架与示例。
- 脚本：`scripts/library_usage.py`（评分）、`scripts/check_preservation.py`（不变性校验）、
  `scripts/library_export.py`（按需导出 TSV）。

## Procedure

1. **确认对象与边界**
   - 读取目标文件，确认是否 LaTeX、是否原地修改；原地修改前把原文件备份到会话目录，不在论文目录留下临时文件。
   - 确认要处理的章节范围（如 `chap04.tex`），不要顺手改动其他章节。

2. **读取统计库**
   - 先读 `references/中文句型搭配与术语统计库_说明报告.md` 的“一页速览”“术语变体与统一建议”
     “参考论文高频搭配”“句型模板”四节。
   - 需要原始表时运行：
     `python scripts/library_export.py --out <tmp_dir>`，再用 UTF-8 TSV 读取；不要整本 xlsx 全量 dump。

3. **记录基线**
   - 运行 `python scripts/library_usage.py --text <chapter.tex> --json <session_dir>/baseline.json`
   - 记下 `pattern_hits`、`pattern_items_used/201`；从 `zero_hit_templates` 和低命中项中筛选“语义适用”的条目。
   - 选择顺序：`优先=★` 且参考频次高 > 全库高频 > 低频；语义不匹配的条目直接跳过。

4. **第一轮：术语、搭配、句型**
   - 按 `02_术语库` / `03_术语变体与统一` 统一写法；首次定义“中文全称（ABBR）”，后文用简称；
     不在不相关章节硬塞术语（如第 4 章不强加“析锂”“快充”“电池模组”）。
   - 按 `references/polish-playbook.md` §3 的语步表选模板；改写时保留 `\textsuperscript{}`、
     `\textsubscript{}`、单位、引用编号和比较关系。
   - 同一段避免重复同一连接词或连续叠加“基于/通过/对……进行”。

5. **第二轮：节首导语 + 段首承接 + 段尾收束**
   - 每个 `\section` / `\subsection` / `\subsubsection` 开头补导语句或独立导语段：
     `承接上文 + 本节任务 + 可选路线`。常用：
     `在……基础上，本节……`、`本节主要……`、`以下首先分析……`、
     `本节首先……然后……最后……`。
   - 每个正文段首补承接语：`在明确……的基础上，`、`基于上述……，`、`结合上述……，`、
     `由……可知，`、`相比之下，`、`此外，`、`进一步来看，`。
   - 每个正文段尾补收束／引出下文：`上述结果表明，……`、`由此可见，……`、
     `上述分析为后续……提供了依据。`、`为……奠定了基础。`、`……将在……中进一步分析。`
   - 公式变量说明、表注、单句定义可豁免；轮换收束语，不要把同一句复制到每段。

6. **校验并改到通过**
   - 保留性校验：`python scripts/check_preservation.py --original <orig> --revised <new>`
     必须 `RESULT: PASS`（数字与引用不得缺失；新增数字仅允许为新增的结构引用并人工确认）。
   - LaTeX 构建：在论文根目录运行
     `latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex`；
     检查 `main.log` 中 `^!|Undefined control sequence|LaTeX Error|Undefined reference` 为空。
   - 终稿评分：`python scripts/library_usage.py --text <new> --compare <session_dir>/baseline.json`
   - 若校验失败，先回退到最近一个通过的版本，再只重做该段。

7. **写回与交付**
   - 仅在全部校验通过后写回目标文件；清理会话外临时文件。
   - 报告必须包含：章节路径、命中次数与覆盖率前后变化、新增的节首／段尾数量、
     `check_preservation.py` 结果、PDF 页数（若适用）、未验证项。

## Failure branches

- **xlsx 无法读取 / 缺 openpyxl**：`pip install openpyxl`，或直接使用 `assets/*.json` 评分
  （`library_usage.py` 不依赖 openpyxl）。
- **`check_preservation.py` FAIL**：常见原因是把 `[46, 49, 52]`、`0\%`、`\textsuperscript{-1}` 改坏；
  恢复原 token 后重跑，不得忽略失败。
- **重复度过高**：若同一收束句重复或“进一步”等连接词每段都出现，改用 `polish-playbook.md` §2–§4
  中的同义框架；以语义准确为先。
- **LaTeX 编译报错**：优先检查新增句的花括号、`\%`、`\textsubscript{}`、`\textsuperscript{}`；
  回退该段并重做。
- **输入非 LaTeX**：跳过 `latexmk`，仅执行评分与保留性校验。

## Evidence

交付时回报：目标文件链接；`library_usage.py` 前后 `pattern_hits` 与 `items_used/201`；
`check_preservation.py` 的 `PASS/FAIL`（引用数、环境数）；LaTeX 编译页数与错误检查结果；
以及“未改动公式/图表/引用编号”的确认。
