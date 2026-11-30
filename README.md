# Bulkify

**批量文件重命名工具** · **Batch File Renaming Tool**

一个轻量、零依赖的桌面批量重命名程序。整个应用只有一个 Python 文件，仅使用标准库，无需安装任何第三方包，也不需要任何外部图片或图标资源。

A lightweight, dependency-free desktop batch renamer. The entire application is a single Python file built only with the standard library — no third-party packages and no external image or icon assets are required.

---

## 功能特性 / Features

| 功能 Feature | 说明 Description |
|---|---|
| 智能规律提取 / Smart pattern detection | 从选中的样本文件中自动识别共同前缀、变化部分与后缀，并用 `{var}` 占位符生成模板 / Detects the common prefix, varying part and suffix from selected sample files, then builds a template with a `{var}` placeholder |
| 手动规则 / Manual rules | 按文件名中的数字提取，或使用自定义正则表达式（需包含捕获组）/ Extracts numbers from filenames or applies a custom regular expression with a capture group |
| 顺序编号 / Sequential numbering | 按选中顺序重命名，支持起始数字、补零位数、前缀与后缀 / Renames in selection order with configurable start number, zero-padding width, prefix and suffix |
| 扩展名过滤 / Extension filter | 按分号分隔的扩展名列表筛选，例如 `.png;.jpg`；留空表示不过滤 / Filters by a semicolon-separated extension list such as `.png;.jpg`; empty means no filter |
| 自然排序 / Natural sorting | 文件名按数字数值排序，`file2` 排在 `file10` 之前 / Sorts filenames by numeric value, so `file2` comes before `file10` |
| 效果预览 / Preview | 重命名前逐行查看新旧名称，并高亮标出目标名称已存在的冲突项 / Reviews old and new names row by row before execution, highlighting conflicts where the target name already exists |
| 撤销操作 / Undo | 一键撤销最近一次重命名所包含的全部操作 / Reverts every rename performed by the last operation in one step |
| 配置持久化 / Persistent settings | 自动保存并恢复路径、过滤条件与规则参数 / Automatically saves and restores paths, filters and rule parameters |
| 操作历史 / Operation history | 记录每次执行与撤销的结果摘要 / Keeps a summary of every execute and undo action |

---

## 运行 / Getting Started

确保已安装 Python 3（需包含 `tkinter` 模块），然后执行：

Make sure Python 3 is installed with the `tkinter` module available, then run:

```bash
python Bulkify.py
```

在 Windows 上也可以直接双击脚本文件，或使用 `pythonw Bulkify.py` 以无控制台窗口方式启动。

On Windows you can also double-click the script, or run `pythonw Bulkify.py` to start it without a console window.

> `tkinter` 是 Python 标准库的一部分，但部分精简版或定制环境可能未包含。若提示 `ModuleNotFoundError: No module named 'tkinter'`，请改用包含该模块的完整 Python 安装。
>
> `tkinter` ships with the standard library, but some minimal or custom builds omit it. If you see `ModuleNotFoundError: No module named 'tkinter'`, switch to a full Python installation that includes it.

---

## 使用指南 / User Guide

界面分为四个页面，通过左侧导航栏切换。顶部按钮用于选择源文件夹，底部状态栏显示当前进度与结果摘要。

The interface has four pages, switched through the left sidebar. The top bar selects the source folder, and the bottom status bar shows progress and result summaries.

### 1. 文件与选择 / Files & Selection

1. 选择目标文件夹，或手动输入路径后点击「加载文件」/ Choose a folder, or type a path and click **Load Files**.
2. 可填写扩展名过滤条件（如 `.png;.jpg`），点击「应用过滤」重新加载 / Optionally enter an extension filter (e.g. `.png;.jpg`) and click **Apply Filter** to reload.
3. 在列表中勾选需要重命名的文件，支持全选、反选、取消选中；双击可切换单个文件的选中状态 / Select files in the list; use Select All, Invert, Clear, or double-click an item to toggle it.
4. 选中至少两个文件时，点击「智能提取规律」分析共同模式 / With at least two files selected, click **Detect Pattern** to analyze their common structure.

### 2. 重命名规则 / Renaming Rules

- **顺序编号 / Sequential numbering**：启用后按选中顺序生成 `前缀 + 编号 + 后缀 + 原扩展名`。位数设为 2 时会补零，如 `图片01.png` / Generates `prefix + number + suffix + original extension` in selection order. A width of 2 pads with zeros, e.g. `picture01.png`.
- **手动规则 / Manual rules**：选择「提取数字」或「正则」，并设置前缀与后缀。新名称格式为 `前缀 + 提取内容 + 后缀 + 原扩展名` / Choose *Extract numbers* or *Regex*, then set prefix and suffix. The new name is `prefix + extracted value + suffix + original extension`.

优先级为：顺序编号模式 > 智能模板 > 手动规则。启用顺序编号或应用智能模板时，其他规则会在预览中被忽略。

Precedence is: sequential numbering > smart template > manual rules. When sequential numbering or a smart template is active, the other rules are ignored during preview.

### 3. 效果预览 / Preview

点击「生成预览」查看每个选中文件的新名称。目标名称已存在时，该行以橙色标记并在执行时自动跳过；名称为「无变化」的文件同样不会执行。确认无误后前往执行页面。

Click **Generate Preview** to see the new name for every selected file. Rows whose target name already exists are highlighted in orange and skipped during execution; entries marked *No change* are also left untouched. When satisfied, move to the execution page.

### 4. 执行与历史 / Execute & History

点击「执行重命名」并确认后开始处理，进度条显示完成数量。如需回退，点击「撤销上次重命名」可恢复最近一次执行的所有文件。历史列表记录每次操作的成败统计。

Click **Execute Rename** and confirm to start processing; the progress bar tracks completion. **Undo Last Rename** restores all files from the most recent execution. The history list records a success/failure summary for each operation.

---

## 智能模板说明 / Smart Templates

智能提取会把文件名拆成「前缀 + 变化部分 + 后缀」，并生成形如 `IMG_{var}` 的模板。其中 `{var}` 是占位符，代表每个文件的变化部分。

Smart detection splits filenames into *prefix + varying part + suffix* and produces a template such as `IMG_{var}`, where `{var}` is a placeholder for each file's varying part.

- 勾选「仅保留变化部分中的数字」后，`abc123` 会变为 `123` / Enable *digits only* to turn `abc123` into `123`.
- 模板中必须包含 `{var}`，否则所有文件会被重命名为同一个名称 / The template must contain `{var}`; otherwise every file would receive the same name.
- 扩展名始终保留，无需写入模板 / The original extension is always preserved and must not be included in the template.

---

## 配置 / Configuration

程序会在运行目录下创建 `bulkify_config.json`，保存文件夹路径、过滤条件以及各类规则参数。关闭窗口时会自动保存，也可通过侧边栏的「保存配置」手动触发。

The program creates `bulkify_config.json` next to itself, storing the folder path, filter and rule parameters. Settings are saved automatically on exit and can also be saved manually from the sidebar.

---

## 技术实现 / Implementation

- **单文件 / Single file**：全部逻辑与界面都在 `Bulkify.py` 中 / All logic and UI code live in `Bulkify.py`.
- **仅标准库 / Standard library only**：依赖 `tkinter`、`os`、`re`、`json`、`math` 和 `tkinter.font` / Depends only on `tkinter`, `os`, `re`, `json`, `math` and `tkinter.font`.
- **自绘图标 / Drawn icons**：图标通过 Canvas 矢量绘制，窗口图标由 `PhotoImage` 生成，不依赖任何外部资源文件 / Icons are drawn as Canvas vectors and the window icon is generated with `PhotoImage`; no external asset files are used.
- **界面组件 / UI components**：侧边栏导航、圆角按钮、卡片式布局与状态栏均由 `tkinter` 原生控件实现 / Sidebar navigation, rounded buttons, card-style layout and status bar are implemented with native `tkinter` widgets.

---

## 注意事项 / Notes

- 重命名会直接修改磁盘上的文件名，操作前建议先备份重要文件 / Renaming changes filenames on disk directly. Back up important files before running a batch operation.
- 目标名称已存在的文件会被自动跳过，不会覆盖原文件 / Files whose target name already exists are skipped automatically and never overwritten.
- 界面字体优先使用 `Microsoft YaHei UI`，其他平台会回退到系统默认无衬线字体 / The UI prefers `Microsoft YaHei UI` and falls back to the system default sans-serif font on other platforms.
