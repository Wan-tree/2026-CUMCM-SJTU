# AI 稿专用材料

本目录只供 `main_ai.tex` 编译与回溯使用，不属于人工稿 `main.tex` 的支撑材料目录，也不会被人工稿的提交检查或暂存脚本读取。

2026-09-12补充问题二、三：

- `../main_ai.tex`：集中保存完整导言、问题一至三正文、检验、流程图、参考文献和附录；
- `tex_fragments_before_merge.zip`：四个原AI专用TeX分文件的可恢复备份，已退出编译依赖；
- `question2.py`、`question2_results.json`、`question2_grid.json`：新增最坏直径离线研究；
- `make_q23_figures.py`、`figures/`：解析几何和保存结果生成的科学图表；
- `manuscript_state.json`、`AI使用补充说明.md`：写作来源、锁定决策和提交前缺项。

编译AI稿：`latexmk -xelatex main_ai.tex`。复算第二问：`python3 ai_version/question2.py`。绘图需要Matplotlib与NumPy，本机用`/opt/anaconda3/bin/python3 ai_version/make_q23_figures.py`运行；脚本记录图表来源，输出矢量PDF与300 dpi PNG。第二问的所有上界为外包几何的双精度数值结果，不是连续选点的全局最优证明；两圆域内的候选点不保证第二次收到信号，其无信号后验由解析界控制。

当前官方三次测试数据与加密日志尚未提供，正文已明确标注；不得将离线结果填入正式成绩表。原`second-point-heatmap/`评价二圆半径，其目标与新增最坏直径程序不同。

- `question1.py`：问题一的半平面求交、区域直径和圆域覆盖验证程序；
- `question1.json`：程序生成的自建算例结果，不是模拟器测试日志。

运行：`python3 ai_version/question1.py`。它会更新同目录的 `question1.json`。

2026-09-12文件整理：问题二、问题三、检验与TikZ流程图已合并进`main_ai.tex`，对应四个分文件移入上述压缩备份。共享`commons/preamble.tex`在AI稿中内联，同时保留原文件供人工稿使用；`support/AI工具使用详情.tex`仍是独立披露文档。图片PDF和程序源码保留为资源文件。人工稿`main.tex`内容未改动。

2026-09-12 TeXPage分支冲突处理：保留TeXPage分支中人工稿的修改；AI稿继续以`main_ai.tex`单文件为准，并保留该分支新增的接收半径条件相容区间。`ai_version/sections/*.tex`与`ai_version/figures/q3_flow.tex`因该分支人工稿仍引用而保留，它们不再属于AI稿编译依赖。根目录的旧分节与图表副本暂保留以避免删除分支文件。三份CSV差异仅为CRLF/LF换行格式，计算数据相同。
