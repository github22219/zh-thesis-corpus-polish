# zh-thesis-corpus-polish

一个面向中文学位论文／科研报告章节的 Agent Skill：使用《中文句型搭配与术语统计库》统一术语、提升搭配与句型匹配率，并为每一节补节首导语、为每一段补段首承接与段尾收束，最后用脚本校验数字、引用和结构不变。

## 适用场景

- 中文学位论文、科研报告、章节草稿的统计库驱动润色；
- 优先处理 `.tex`，也支持 `.md`／`.txt`；
- 术语统一、搭配优化、句型模板、节首导语、段首承接、段尾收束；
- 用脚本量化润色前后的句型覆盖变化；
- 用脚本检查数字、引用编号、LaTeX 环境和花括号是否保持不变。

不适用于英文论文润色、从零生成章节、补造实验数据或纯语法校对。

## 仓库内容

```text
.
├─ SKILL.md                         # 技能入口与工作流程
├─ assets/
│  ├─ 中文句型搭配与术语统计库.xlsx     # 19 个工作表，公开版已匿名化
│  ├─ library_patterns.json          # 201 条搭配／句型（供脚本评分）
│  └─ library_terms.json             # 144 条术语及变体
├─ references/
│  ├─ 中文句型搭配与术语统计库_说明报告.md
│  ├─ polish-playbook.md             # 两轮润色规则与示例框架
│  └─ library-readme.md              # 统计库文件夹说明
├─ scripts/
│  ├─ library_usage.py               # 统计库命中率评分
│  ├─ library_export.py              # 按工作表导出 TSV
│  └─ check_preservation.py          # 数字／引用／环境／花括号不变性检查
├─ README.md
├─ NOTICE.md                         # 数据来源与版权提示
├─ LICENSE
└─ requirements.txt
```

## 安装

### DSH / Agent Skills 兼容环境

将仓库放到用户级 skills 目录：

```bash
git clone https://github.com/<github-username>/zh-thesis-corpus-polish.git \
  "$HOME/.agents/skills/zh-thesis-corpus-polish"
```

Windows PowerShell：

```powershell
git clone https://github.com/<github-username>/zh-thesis-corpus-polish.git "$env:USERPROFILE\.agents\skills\zh-thesis-corpus-polish"
```

也可以直接把整个文件夹复制到 `~/.agents/skills/` 下。安装后，在支持的 Agent 中直接说：

- “用统计库润色第四章”
- “按 zh-thesis-corpus-polish 润色这一节”
- “用《中文句型搭配与术语统计库》处理这个 tex 文件”

### Python 依赖

```bash
pip install -r requirements.txt
```

`library_usage.py` 和 `check_preservation.py` 只依赖 Python 标准库；`library_export.py` 读取 `.xlsx` 时需要 `openpyxl`。

## 快速使用

在论文根目录：

```bash
# 1. 记录润色前基线
python scripts/library_usage.py --text draft/chap04.tex --json baseline.json

# 2. 按 SKILL.md 完成术语、搭配、节首导语、段首承接、段尾收束修改后
python scripts/check_preservation.py --original draft/chap04.tex --revised revised/chap04.tex

# 3. 对比润色前后覆盖率
python scripts/library_usage.py --text revised/chap04.tex --compare baseline.json

# 4. 按需导出统计库工作表
python scripts/library_export.py --out .tmp_library --sheets 02_术语库,05_搭配库,06_句型模板
```

## 统计库口径

- 语料为 17 篇中文学位论文（去重后），16 篇纳入统计；作者姓名已去除，统一用 `D01`–`D17` 编号。
- 参考论文写法 `D06`、`D08`、`D09` 为优先层；统计库中“优先=★”、参考频次列和例句都优先这 3 篇。
- 统计库为 19 个工作表，包含术语、关键词、搭配、句型、句式、用词、章节标题、图表题注、例句索引、词频、n-gram、摘要原文等。
- “作者编号”列保留原表结构，但值已替换为匿名 `Dxx` 编号；公开副本不含作者姓名、本地路径或个人信息。
- 统计与示例来自原始论文文本，详见 `NOTICE.md`。原论文的权利仍归原作者及出版机构所有。

## 许可

代码与文档以 MIT License 发布；统计库中的原始论文文本片段受原作者权利约束，见 `NOTICE.md`。
