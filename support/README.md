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
python -B code/run.py geometry
python -B code/run.py summary
```

验证器通过内存接口提供独立自建场景反馈，不连接正式模拟器；控制程序不读取隐藏源位置。检查逐动作费用、反馈、真点保留和已有几何证书，可用 `--seed` 指定新场景，`--output` 另存汇总。当前JSON未附完整场景及原生成器，因此验证入口不重放用户的100组测试，旧历史批次也不再提供。

`geometry` 复算问题四的覆盖、收缩及费用界；`summary` 仅读取原始JSON的 `candidate` 字段，将它作为论文算法的本地执行结果，复核每问100组、案例唯一性、源数、完成字段及费用恒等式，生成 `results/summary.json` 和 `results/local_results.csv`。其他版本字段不参与统计或绘图。输入的审计标志只作为原测试报告状态保留，本轮未重新执行原测试。

## 关系图复现

```powershell
python -m pip install matplotlib
python -B code/plot_source_time.py
```

脚本使用每问算法的全部100组结果，输出 `figures/q3_source_time.pdf` 和 `figures/q4_source_time.pdf`。横轴为场景总源数，纵轴为单局虚拟时间除以源数；圆点为全部本地案例，方点与虚线为同源数案例的算术平均，图顶的 `n` 为组内场景数。总体秒/源按累计时间除以累计源数计算。两问纵轴刻度不同；源数、布局与误差模型同时变化，图示趋势仅作描述。

不剔除离群点、不补入数据，不作抖动、回归或置信区间估计。两图均为78 × 57毫米的白底矢量PDF，字体嵌入。输入哈希、数据字段、变换规则与导出哈希见 `results/figure_manifest.json`；可用 `--font` 指定中文字体，`--png-dir` 在提交目录之外生成预览。

## 最新本地测试结果

|问题|场景数|清除数/总源数|累计虚拟时间/秒|平均秒/源|光学未命中次数|
|---|---:|---:|---:|---:|---:|
|三|100|1303/1303|308507.389636|236.767|610|
|四|100|1331/1331|594980.934945|447.018|258|

问题三包含均匀分布34组、边缘聚集33组及外边界33组；问题四包含混合随机、外向环形、网格节点、示向度跨零与全向源各20组。每场景10至16个源，全部测试结果保留，不使用其他版本的计时或结果。

原始输入按字节完整保存，数值和来源元数据未改；其中Windows路径不是当前运行依赖。实际用于论文的只有 `candidate` 字段。旧本地数据与图件备份在项目 `docs/test_history/` 下，不属于提交材料。

- `data/q3_cases.json` SHA-256：`e2e57d68611306d8d74e659aedd83bf279488a6183a85b1f403308c97fe2ca6a`。
- `data/q4_cases.json` SHA-256：`d52ec2adfa079ca54f71099688724dca369b56460c53f2ef70636b1563defd0d`。

## 文件对应

- `code/`：四问算法、统一入口、离线验证、统计及关系图复现程序。在线控制策略未因本次数据替换而修改。
- `data/q3_cases.json`、`data/q4_cases.json`：最新原始本地成绩输入。
- `results/`：问题一二计算结果、问题四几何复核、最新本地汇总和明细，以及独立记录的正式成绩。
- `results/formal_logs/`：六份正式测试的官方加密行为文件，保持原名原内容；本次100组本地JSON未附加行为日志，不虚构新增日志文件。
- `figures/`：正文使用的十四张PDF图。
- `AI工具使用详情.pdf`：单独提交的工具使用说明。

本地与正式成绩分开记录。正式成绩未披露场景总源数，不据此推断正式清除率；正文附录按实际文件列出材料，完整源码由 `code/` 提供。

最终用WinRAR将本目录内容压缩为ZIP或RAR，保持相对路径与附录一致，压缩文件不超过20 MB；论文PDF单独提交。规则依据：[2026论文格式规范](https://www.mcm.edu.cn/html_cn/node/4cd596519c9eb9fbd866398f6df0caa3.html)、[2026人工智能工具使用规定](https://www.mcm.edu.cn/html_cn/node/fef94648f2836ab6cc81586f4c38512b.html)。
