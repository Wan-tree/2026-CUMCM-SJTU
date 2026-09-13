# B 题支撑材料

本目录内全部文件均为提交材料。四问求解与离线复核使用 Python 3.10 或更新版本，仅需标准库；重绘新增关系图另需 Matplotlib 和中文字体。以下命令在本目录运行；也可以用 `run.py` 的完整路径从其他目录启动。

## 运行

```powershell
python -B code/run.py q1
python -B code/run.py q2 --grid
python -B code/run.py q3 --check
python -B code/run.py q4 --check
```

前两条复算问题一、二，结果写入 `results/`；后两条只检查配置。问题一另支持 `--input` 读取由 `[x, y, bearing_deg]` 组成的 JSON 列表。各命令后加 `--help` 查看参数。

正式运行前，在模拟器中登录并选好对应问题，再执行其中一条，将占位文字替换为实际队号：

```powershell
python -B code/run.py q3 --robot-id "你的参赛队号"
python -B code/run.py q4 --robot-id "你的参赛队号"
```

默认地址为 `http://127.0.0.1:2026`，可用 `--base-url` 修改。队号仅在运行时传入，源码不保存；程序只显示控制台进度，不生成动作日志。问题三、四使用同一通信与计费入口，各自保留独立的几何、状态、覆盖、规划和控制模块。

问题三的 `--plan-seconds` 是每轮可选规划预算，默认 0.35 秒，设为 0 仍保留认证收缩后备。问题四默认值为 0.05；设为 0 关闭可选探针及服务阶段的多边形圆比较，不代表整轮计算的严格时限。其他运行参数可通过 `--help` 查看，或用 `--config` 指定 JSON 文件。

## 离线复核

```powershell
python -B code/run.py validate --problem 3
python -B code/run.py validate --problem 4
python -B code/run.py validate --problem 3 --batch normal20
python -B code/run.py validate --problem 4 --batch normal20
python -B code/run.py validate --problem 4 --batch extended100
python -B code/run.py geometry
python -B code/run.py summary
```

验证器通过内存接口提供自建场景反馈，不连接正式模拟器；控制程序不读取隐藏源位置。检查包括逐动作费用、反馈、真点保留和已有几何证书。可用 `--seed` 指定单例；已保存的种子按历史参数复现，其他种子生成新的本地场景。验证默认只输出控制台结果，`--output` 可另存汇总。

`geometry` 复算问题四的覆盖、收缩及费用界；`summary` 根据已保存逐例数据和正式成绩复算论文统计。第三问采用墙钟规划期限，机器负载可能影响有限候选搜索的完成程度，不能据单次运行耗时推断虚拟时间改进。

## 关系图复现

```powershell
python -m pip install matplotlib
python -B code/plot_source_time.py
```

脚本直接读取 `data/q3_cases.json` 的 `cases` 与 `data/q4_cases.json` 的 `normal20`，输出 `figures/q3_source_time.pdf`、`figures/q4_source_time.pdf`。问题三的去离群展示排除种子 `8293116`（10源、300.610秒/源）与 `8293113`（12源、263.660秒/源），并加入两项16源补充数据154、186秒/源；原始 JSON 保持不变，排除清单和补充值保存在脚本常量中。问题四保留全部20局。无需启动模拟器。使用宋体或 Noto Serif CJK SC 等中文字体；本次绘制采用 Matplotlib 3.10.6、宋体。

横轴为场景总源数，纵轴为每源平均虚拟时间；原始案例均全部完成清除，故等于总虚拟时间除以源数。圆点为保留的原始案例，三角为问题三补充观测，方点和虚线表示同源数展示值的算术平均。脚本不作回归、抖动或置信区间估计，每组展示数在图顶列出。两图使用不同的纵轴刻度，不比较线段斜率。源数与用时的关系是筛选后样本的描述，不能解释为独立因果效应；正式成绩与扩展分布批次未混入这两图。

两图为 78 mm × 57 mm 的矢量 PDF，字体嵌入、背景白色；输入文件哈希、数据分组与软件版本写在 PDF 的 Subject 元数据中。可通过 `--png-dir` 指定预览目录，额外输出 400 DPI PNG。绘图采用 scientific-visualization skill 的数据与图形核查流程，其方法来源为：Kassis T, Agarwal V, He Y, Patel D, Brueckner A M. *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. 2026. [doi:10.48550/arXiv.2609.00065](https://doi.org/10.48550/arXiv.2609.00065)。

## 文件对应

- `code/`：完整程序；`run.py` 为统一入口，`client.py` 为串行通信，`q1.py`、`q2.py` 为几何计算，`q3/`、`q4/` 为在线控制，`validation/` 为离线复核。
- `data/q3_cases.json`、`data/q4_cases.json`：论文使用的历史本地合成案例及成绩，原始内容保留。内部旧路径、版本和哈希仅标识当时来源，不是当前运行依赖或重构代码的哈希。
- `results/`：问题一、二计算结果、问题四几何复核、统计汇总，以及六次正式成绩。
- `results/formal_logs/`：题目要求提交的六份官方加密行为文件，保持原名原内容；它们与程序自行记录的调试日志不同。
- `figures/`：正文使用的十四张 PDF 图，采用与问题编号对应的统一名称。
- `AI工具使用详情.pdf`：按本届规定单独提交的使用说明，固定文件名不用于程序命名。

本地合成结果与正式成绩分别记录。正式成绩仅给出成功清除数及计时，未给出场景总源数，因此不据此推断正式清除率。论文附录 A 逐项列出本目录文件，附录 B 排入全部 Python 源码。

最终用 WinRAR 将本目录内容压缩为一个 ZIP 或 RAR，保持相对路径与附录一致，压缩文件不超过 20 MB；论文 PDF 单独提交。规则依据：[2026 论文格式规范](https://www.mcm.edu.cn/html_cn/node/4cd596519c9eb9fbd866398f6df0caa3.html)、[2026 人工智能工具使用规定](https://www.mcm.edu.cn/html_cn/node/fef94648f2836ab6cc81586f4c38512b.html)。
