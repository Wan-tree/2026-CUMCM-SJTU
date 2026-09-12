# AI 稿专用材料

本目录只供 `main_ai.tex` 编译与回溯使用，不属于人工稿 `main.tex` 的支撑材料目录，也不会被人工稿的提交检查或暂存脚本读取。

2026-09-12补充问题二、三：

- `sections/question2.tex`：条件半径下的精确保证接收域（四圆交集）、无信号分支解析界与两圆扩展域、最坏后验直径选点及二圆覆盖拓展；
- `sections/question3.tex`：用户指定v6的模型、控制流程和有限完成性；
- `sections/q23_validation.tex`：离线验证、参数讨论和待取得的官方测试表；
- `question2.py`、`question2_results.json`、`question2_grid.json`：新增最坏直径离线研究；
- `make_q23_figures.py`、`figures/`：解析几何和保存结果生成的科学图表；
- `manuscript_state.json`、`AI使用补充说明.md`：写作来源、锁定决策和提交前缺项。

编译AI稿：`latexmk -xelatex main_ai.tex`。复算第二问：`python3 ai_version/question2.py`。绘图需要Matplotlib与NumPy，本机用`/opt/anaconda3/bin/python3 ai_version/make_q23_figures.py`运行；脚本记录图表来源，输出矢量PDF与300 dpi PNG。第二问的所有上界为外包几何的双精度数值结果，不是连续选点的全局最优证明；两圆域内的候选点不保证第二次收到信号，其无信号后验由解析界控制。

当前官方三次测试数据与加密日志尚未提供，正文已明确标注；不得将离线结果填入正式成绩表。原`second-point-heatmap/`评价二圆半径，其目标与新增最坏直径程序不同。

- `question1.py`：问题一的半平面求交、区域直径和圆域覆盖验证程序；
- `question1.json`：程序生成的自建算例结果，不是模拟器测试日志。

运行：`python3 ai_version/question1.py`。它会更新同目录的 `question1.json`。
