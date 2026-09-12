# 论文与复算材料

`main_ai.tex` 是本文四问正文、费用计算、检验、参考文献和附录的集中来源。本目录保存本文采用的计算程序、紧凑结果、图表和 AI 使用披露；`main.tex` 及其材料单独维护。

论文参照 `main.tex` 的章节框架，将四问统一放在“模型建立与求解”中，依次说明约束、推导、求解和结果。正文保留关键证明与计算，函数调用、调试检查、完整枚举等细节放在附录和支撑材料。用户提供的六篇 PDF 仅用于参考章节组织和图文安排，未借用其中的数值结论作为本题结果。

## 主要文件

| 内容 | 文件 |
| --- | --- |
| 问题一：半平面交、直径和覆盖反例 | `question1.py`、`question1.json` |
| 问题二：保证接收域与后验直径上界 | `question2.py`、`question2_results.json`、`question2_grid.json` |
| 全向源策略的本地运行与结果 | `q3_evaluate.py`、`q3_results.json` |
| 任务间加权平均距离算例 | `q3_results.json` 中的 `geometry_example` |
| 定向源连续覆盖、探测与收缩几何 | `q4_geometry_calculations.py`、`q4_geometry_results.json` |
| 混合源策略的本地运行与结果 | `q4_evaluate.py`、`q4_results.json` |
| 论文数值和费用分解复算 | `recalculate_paper.py`、`paper_computations.json` |
| 四问几何图与图形来源 | `make_paper_figures.py`、`figures/q1_geometry.pdf` 至 `q4_geometry.pdf`、同名 PNG、`figures/paper_figures.json` |
| AI 使用披露与材料状态 | `AI工具使用详情.tex`、`AI使用补充说明.md`、`manuscript_state.json` |

`validation/` 保存复演所需的最小本地模拟环境与审计模块。全向源程序从项目根目录的 `第三问程序/` 读取，混合源程序从 `B题/第四问程序/` 读取，因此复演时应保留项目相对目录。上述逐例结果仅包含本文采用的策略。

## 复算命令

以下命令在项目根目录执行，`python` 指向可用的 Python 3 环境。几何、统计与运行脚本使用标准库；绘图另需 NumPy 和 Matplotlib。脚本不连接官方服务。

```text
python -B ai_version/question1.py
python -B ai_version/question2.py
python -B ai_version/q4_geometry_calculations.py
python -B ai_version/recalculate_paper.py --update-tex
```

前三条重新计算几何结果。最后一条读取已保存逐例数据，更新 `paper_computations.json` 和正文的计算数值宏，不重新运行案例。

实际执行全向源或混合源策略，可使用下列入口。两个入口默认分别运行案例 8293100、8292100；批量运行需显式指定 `--batch`。默认只向标准输出报告紧凑结果，不生成动作日志，也不覆盖已保存的论文结果；可用 `--output` 指定另存路径。

```text
python -B ai_version/q3_evaluate.py --seed 8293100
python -B ai_version/q3_evaluate.py --batch normal20
python -B ai_version/q4_evaluate.py --seed 8292100
python -B ai_version/q4_evaluate.py --batch normal20
python -B ai_version/q4_evaluate.py --batch extended100
```

图表与文档编译：

```text
python -B ai_version/make_paper_figures.py
latexmk -xelatex main_ai.tex
latexmk -xelatex -cd ai_version/AI工具使用详情.tex
```

四问图采用 `main.tex` 的白底、蓝色与粉色区域、金色虚线圆及统一坐标单位。第一、二、四问分别读取 `question1.json`、`question2_results.json`、`q4_geometry_results.json`；第三问按七站坐标公式与圆心补测的半径递推直接复算。脚本输出矢量 PDF 和 300 dpi PNG，并在 `paper_figures.json` 中列出来源摘要。参考论文只提供写作结构参考，图中的坐标、区域和结果均来自本项目。

## 证据范围

问题一、二的结果来自相容区域的几何计算。问题二在保证第二次接收信号的区域内选择检测点，标准算例的检测点为 (840, ±550) 米，最坏后验直径上界为 111.00 米。该数值是有限网格候选的保守上界，不作连续全域最优性声明。四圆保证域的精确性以首次环扇形未受目标圆裁切为前提；一般情形保留其充分性。

2026-09-13 进一步核对推导与实际计算。问题一将仅由浮点容差支持的无界判断改为“数值未决”，并对已存储顶点使用精确有理数点积判断覆盖，正确拒绝了越出直径圆 5×10⁻⁸ 米的边界例；三角函数与交点计算仍使用浮点数。问题二记录角区间计算是否达到指定误差及停止原因，488 个网格候选均达到所设阈值，原选点和直径上界不变。问题四重新核对连续覆盖、探点对收缩和费用计数，补入包含最终覆盖圆外舍的标量误差递推；该误差界不代表全部几何运算经过区间验证。

全向源策略的 20 组本地案例共含 247 个源，全部清除，平均每源虚拟时间为 232.80 秒。这些数值来自实际运行记录。

混合源策略的 20 组正常案例共含 257 个源，平均每源虚拟时间为 449.08 秒；另 100 组扩展案例共含 1359 个源，平均每源虚拟时间为 429.81 秒，两批均全部清除。这两批数值由既有逐例记录重新汇总。2026-09-12 另实际运行正常案例 8292100，清除 11/11 个源，用时 6016.262935 秒，总时间和完整物理动作摘要与保存记录一致；该单例核验不代表重新运行全部 120 组案例。

虚拟时间按完整行动计费，包含最后一次清除之后的未知频道排除；平均每源时间为总虚拟时间除以总清除数。所列案例全部清除，因此分母等于总源数。墙钟时间单独报告。运行检查覆盖物理反馈、计费、状态及已有证书；不能把单例核验等同于全部历史案例的重新验证。全部性能属于本地合成环境证据。

正式测试材料及队员独立人工核验尚未确认。本地结果不得代填官方成绩，AI 自动检查也不能写成人工核验。最终提交材料应与实际采用的源码、文献和 AI 使用披露一致。
