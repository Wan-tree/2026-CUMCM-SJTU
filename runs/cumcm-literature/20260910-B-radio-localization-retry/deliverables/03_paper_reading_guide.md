# 高相关论文逐篇阅读导引

本导引覆盖全部 13 篇入选论文，13 篇已保留 PDF 和 Markdown。建议先按[赛题调研与建模指南](04_problem_research_and_modeling_guide.md)的优先顺序阅读。

Markdown 用于检索和文字阅读；部分独立公式、表格、图示或双栏顺序可能缺失或有误。关键推导与算法条件请核对配套 PDF，扫描件和旧文字层的识别限制见建模指南。

## 1. Smallest enclosing disks (balls and ellipsoids)

- 论文号：`doi:10.1007/bfb0038202`
- 作者 / 年份 / 来源：Emo Welzl / 1991 / Lecture notes in computer science
- 归属：主小问 Q1；同时支持 Q1；Q3；Q4
- 相关度：100.0/100；建模角色：candidate_model；baseline；validation
- 证据等级：B；依据：public_page
- 为什么相关：问题一直接询问给定区域直径的圆能否覆盖定位区域；最小包围圆也可为后续二十米光学清除提供保守的区域覆盖判据。
- 内容概况：Welzl提出平面点集最小包围圆的随机化算法，出版社摘要说明其期望复杂度为线性，并讨论推广到高维球和椭球及实现实验。把定位凸多边形的顶点作为输入，可寻找真正覆盖整个区域的圆心和最小半径。这与区域内最远两点距离是不同任务，不能直接把直径除以二当作可保证覆盖的半径。论文原作年份为1991，部分在线元数据年份为2005。
- 初学者先记住：应分别计算区域直径和最小包围半径：前者描述两点最远距离，后者描述从一个中心覆盖全部可能位置所需的最小距离。
- 方法：随机增量最小包围圆
- 数据：论文算法实现实验
- 变量/参数：有限点集；圆心；覆盖半径
- 验证方式：理论期望复杂度分析；实现实验
- 局限：当前依据出版社摘要核验；经典PDF存在字体映射问题，转换后需检查。；取多边形顶点求圆要求区域确为有界凸多边形。
- 建议重点阅读：平面最小包围圆算法；边界支撑点与递归结构；退化与数值误差处理
- 本地原文：[PDF](<01_papers/01_Smallest enclosing disks (balls and ellipsoids)_54cc7859.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/01_54cc7859/full.md>)；[分章目录](<01_papers/markdown/01_54cc7859/sections/>)
- 获取依据：open_access

## 2. Solving geometric problems with the rotating calipers

- 论文号：`openalex:W179323378`
- 作者 / 年份 / 来源：Godfried T. Toussaint / 1983 / 未知
- 归属：主小问 Q1；同时支持 Q1
- 相关度：98.75/100；建模角色：candidate_model；baseline；mechanism
- 证据等级：B；依据：abstract；metadata
- 为什么相关：问题一的有界交会区域是凸多边形，旋转卡壳可直接替代所有顶点对枚举，计算区域最大两点距离并给出清晰复杂度。
- 内容概况：本文以凸多边形直径的旋转卡壳思想为起点，将一个或多个平行支撑线组推广到单个及多个凸多边形，形成一系列线性时间几何算法。摘要列举最小面积包围矩形、多边形之间最大距离、向量和与临界支撑线等应用。对题面最直接的部分是按边界有序扫描候选最远点对，从已经求出的交会区域顶点计算直径。
- 初学者先记住：先用凸性说明最远距离由顶点对取得，再理解支撑线与对踵点的关系；实现时要把平行边和重复顶点作为独立边界情形处理。
- 方法：旋转卡壳；平行支撑线扫描；凸多边形几何优化
- 数据：暂未提取
- 变量/参数：凸多边形顶点数n；支撑线方向；候选最远点对
- 验证方式：算法复杂度分析，摘要给出线性时间结论
- 局限：仅核验摘要，没有据此宣称全文实现已验证；直径算法不等于最小覆盖圆算法；需自行处理题面可行域空集、无界与数值容差
- 建议重点阅读：凸多边形直径与对踵点；旋转卡壳的完整扫描及平行支撑线；退化输入和顶点有序假设
- 本地原文：[PDF](<01_papers/02_Solving geometric problems with the rotating calipers_f2a78232.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/02_f2a78232/full.md>)；[分章目录](<01_papers/markdown/02_f2a78232/sections/>)
- 获取依据：open_access

## 3. An Optimal Online Algorithm for Half Plane Intersection

- 论文号：`openalex:W3140847327`
- 作者 / 年份 / 来源：WU Jigan / 2000 / 未知
- 归属：主小问 Q1；同时支持 Q1；Q2；Q3；Q4
- 相关度：98.75/100；建模角色：candidate_model；mechanism；constraint_basis
- 证据等级：B；依据：abstract；metadata
- 为什么相关：每个正向示向度及其误差界可转换为两个有向半平面，问题一的多次观测交会正对应半平面交；后续搜索也要反复更新该区域。
- 内容概况：本文研究平面内多个半平面的在线求交，摘要给出与最优离线算法相同的总体复杂度。其思想是重新定义有向直线左侧和凸多边形顶点次序，再通过有序顶点集上的二分搜索更新交集，使用较简单的数组结构。题面每次获得新的示向度后都会增加两个边界约束，因此这种在线结构可以作为可行定位区域的实现依据。
- 初学者先记住：先确认射线方向、边界包含关系和顶点顺序，再考虑增量更新效率；不能只把无限直线相交当作有效定位区域。
- 方法：在线半平面求交；有序凸多边形顶点二分搜索
- 数据：暂未提取
- 变量/参数：半平面数量N；有向边界直线；交集顶点序列
- 验证方式：算法复杂度分析，摘要给出O(N log N)结论
- 局限：只核到摘要，具体退化与数值容差处理尚未知；论文不直接讨论测向±1°建模与曲边距离约束；无DOI的OpenAlex题录需继续核查完整出版信息
- 建议重点阅读：有向直线左右侧约定和顶点序；增量插入半平面与二分查找；空集、无界和退化输入是否在全文覆盖
- 本地原文：[PDF](<01_papers/03_An Optimal Online Algorithm for Half Plane Intersection_e5577631.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/03_e5577631/full.md>)；[分章目录](<01_papers/markdown/03_e5577631/sections/>)
- 获取依据：open_access

## 4. Characterizing the Worst-Case Position Error in Bearing-Only Target Localization

- 论文号：`openalex:W228566074`
- 作者 / 年份 / 来源：Mohammad Gholami；Sinan Gezici；Henk Wymeersch；Erik G. Ström；Magnus Jansson / 2015 / Chalmers Publication Library (Chalmers University of Technology)
- 归属：主小问 Q1；同时支持 Q1；Q2；Q3；Q4
- 相关度：97.5/100；建模角色：mechanism；candidate_model；constraint_basis；validation；interpretation
- 证据等级：B；依据：abstract；fulltext
- 为什么相关：题面±1°误差没有给随机分布，Q1的凸多边形和清除安全判断与本文的有界方位可行域直接对应。Q2可以比较候选第二观测位置带来的最坏误差；Q3和Q4在收到方向后也可复用该几何推断。
- 内容概况：文章直接研究纯方位定位中的最坏位置误差，以测量误差有界为前提，将所有可能目标位置表示为多面体。对于给定的位置估计，文中用估计点到可行多面体极点的最大距离刻画或约束最坏位置误差，并讨论外包椭球带来的误差界。摘要通过仿真说明这些界在多种配置下较紧。它关注的是每个容许误差都能得到保障的范围，而不仅是平均精度。
- 初学者先记住：分别计算多边形直径、给定估计点到各顶点的最大距离，以及可优化圆心的最小覆盖半径。三者有关但不相等；如果要保证一次清除成功，应检查清除位置到全部可行点的最大距离。
- 方法：有界误差可行多面体；极点上的最坏误差计算；外包椭球界
- 数据：多种观测配置的仿真；摘要未给公开数据
- 变量/参数：方位误差界；可行区域极点；估计点；最坏位置误差；外包椭球
- 验证方式：通过仿真比较最坏误差界并检查其紧性
- 局限：本地PDF为Chalmers机构提供的作者稿；原候选无DOI，按题名、作者和机构记录核验。；PDF第3页式(11)-(12)的负号位置存在异常，转换中单独标注；实现前须独立核对不等式方向。；最坏误差推导不解决无信号的未知方向歧义或全源搜索；浮点退化与有限时间完成性另行验证。
- 建议重点阅读：有界方位误差如何形成多面体；估计点到极点的最大距离证明；外包椭球误差界及其紧性；二维情况下的数值实现
- 本地原文：[PDF](<01_papers/04_Characterizing the Worst-Case Position Error in Bearing-Only Target Loca_e7aa8896.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/04_e7aa8896/full.md>)；[分章目录](<01_papers/markdown/04_e7aa8896/sections/>)
- 获取依据：open_access

## 5. Online Localization of Radio-Tagged Wildlife with an Autonomous Aerial Robot System

- 论文号：`doi:10.15607/rss.2015.xi.042`
- 作者 / 年份 / 来源：Oliver M. Cliff；Robert Fitch；Salah Sukkarieh；D. A. Saunders；Robert Heinsohn / 2015 / 未知
- 归属：主小问 Q2；同时支持 Q2；Q3
- 相关度：97.5/100；建模角色：candidate_model；mechanism；validation；baseline
- 证据等级：B；依据：abstract；metadata
- 为什么相关：问题二同样要利用首次方位及其误差选择后续观测位置，这篇论文直接把无线电方位不确定性与主动选点连接起来，且有真实系统验证。
- 内容概况：本文用小型自主飞行机器人定位佩戴无线电标签的野生动物，设计双点相控天线获得无方向歧义的方位观测及其不确定性，再把这种不确定性纳入位置估计和信息驱动的观测点选择。摘要明确算法可在线实时运行，并报告静止无线标签及活体带标签鸟类的自主定位实验。可优先阅读其中选点与角度不确定性处理，而非复制天线硬件。
- 初学者先记住：理解一次测向提供方向却不能单独给距离，机器人移动的目的是补充观测几何；把论文概率置信度与题面确定性角误差区间分开。
- 方法：无线电纯方位定位；信息驱动主动观测规划；在线位置估计
- 数据：静止无线电标签与活体带标签鸟类实验，摘要未给公开数据集下载信息
- 变量/参数：方位角；方位观测不确定性；候选观测位置；定位置信度
- 验证方式：自主机器人静态标签实验；带标签鸟类定位实验
- 局限：论文含活体移动目标和飞行平台，题面源静止、机器狗停点检测；概率不确定性模型不能直接视为题面±1°最坏保证；未提供未知多频道源的全部清除停止证明
- 建议重点阅读：测向不确定性的表示；信息驱动的下一观测点选择；静止标签实验及在线运行方式
- 本地原文：[PDF](<01_papers/05_Online Localization of Radio-Tagged Wildlife with an Autonomous Aerial R_adcb52b4.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/05_adcb52b4/full.md>)；[分章目录](<01_papers/markdown/05_adcb52b4/sections/>)
- 获取依据：open_access

## 6. An Information-Motivated Exploration Agent to Locate Stationary Persons with Wireless Transmitters in Unknown Environments

- 论文号：`doi:10.3390/s21227695`
- 作者 / 年份 / 来源：Daniel Barry；Andreas Willig；Graeme Woodward / 2021 / Sensors
- 归属：主小问 Q3；同时支持 Q3；Q4
- 相关度：97.5/100；建模角色：candidate_model；mechanism；baseline；validation
- 证据等级：B；依据：abstract；metadata；fulltext
- 为什么相关：Q3在源数量未知时必须持续探索，不能只定位已经发现的频道；本文明确以二值信号检测搜索未知多个静态发射源。Q4也可借鉴对未发现区域保留可能性，但要另外加入未知朝向及负观测歧义。
- 内容概况：论文研究在未知环境中搜索数量未知的多个静态无线发射源。其IEB探索方法根据候选位置的信息收益选择移动与感知动作，并用贝叶斯方式更新区域信息。正文明确算法只利用信号是否出现，不使用信号强度；AoA和区分发射源的附加信息列为后续扩展。它能为本题发现尚未见到的源提供直接探索思路，但原文的概率探测和环境模型不等于题面的固定接收半径、频道身份及未知发射半平面，不能照搬其完成时间或宣称最坏情形全部发现。
- 初学者先记住：把发现新源和提高已有源定位精度作为不同任务管理；仿真搜索快并不等于保证无遗漏，停止前仍要满足题面按频道的完整性证据。
- 方法：贝叶斯信息探索行为算法；预测信息增益最大化；多传感器信息融合
- 数据：离散未知复杂环境仿真，摘要未说明公开数据或代码
- 变量/参数：未知静态发射源位置；环境先验信息；预测信息增益；搜索步数或时间
- 验证方式：与随机搜索比较；与往返扫描策略比较；复杂场景仿真
- 局限：原方法使用概率探测与未知环境模型；本题固定位置误差、隐藏接收半径和频道身份必须另行建模。；算法不使用信号强度；其未来AoA扩展并非本文已验证能力。；原文搜索效率不构成本题有限时间全部发现和清除的确定性证明。；Q4需要自行建模未知发射半平面，不能从一次no_signal直接排除近处源。
- 建议重点阅读：贝叶斯状态和预测信息增益；探索与发射源搜索的调度；全部目标的终止定义及基线；观测类型是否可替换为题面示向度/无信号
- 本地原文：[PDF](<01_papers/06_An Information-Motivated Exploration Agent to Locate Stationary Persons_211a03c6.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/06_211a03c6/full.md>)；[分章目录](<01_papers/markdown/06_211a03c6/sections/>)
- 获取依据：open_access

## 7. Sensor placement and selection for bearing sensors with bounded uncertainty

- 论文号：`doi:10.1109/icra.2013.6630920`
- 作者 / 年份 / 来源：Pratap Tokekar；Volkan Isler / 2013 / 2013 IEEE International Conference on Robotics and Automation
- 归属：主小问 Q2；同时支持 Q1；Q2；Q3；Q4
- 相关度：97.5/100；建模角色：mechanism；candidate_model；validation；constraint_basis
- 证据等级：B；依据：abstract
- 为什么相关：题面明确给出正负一度的误差上界，并要求计算定位区域直径，因而论文的不确定区域定义和选点评价目标与前两问直接对应。
- 内容概况：论文把未知但有界的方位误差表示成以检测点为顶点的楔形区域，再用多次观测楔形的交集表示目标位置的不确定性。它以交集面积或直径的最坏情形评价传感器配置，并研究少量传感器布设与选择的近似保证。对本题最有价值的是有界集合及最坏误差指标，不能直接套用其方形场景中的网格数目。
- 初学者先记住：把一条示向线扩成窄楔形，再比较新增观测能缩小多少最坏可行区域，比只计算两条中心线交点更符合题目保证要求。
- 方法：有界楔形交集；双目标布设优化；三角网格近似算法
- 数据：暂未提取
- 变量/参数：角误差上界；交集直径；交集面积；传感器数量
- 验证方式：理论最坏情形近似界
- 局限：静态多传感器方形场景；本题单移动接收机、圆域、接收距离和频道成本需重新建模。
- 建议重点阅读：楔形噪声模型；区域面积与直径的最坏情形指标；传感器选择的结构性质
- 本地原文：[PDF](<01_papers/07_Sensor placement and selection for bearing sensors with bounded uncertai_f12a5e11.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/07_f12a5e11/full.md>)；[分章目录](<01_papers/markdown/07_f12a5e11/sections/>)
- 获取依据：open_access

## 8. Next-Best-Sense: A Multi-Criteria Robotic Exploration Strategy for RFID Tags Discovery

- 论文号：`doi:10.1109/lra.2020.3001539`
- 作者 / 年份 / 来源：Riccardo Polvara；Manuel F. Fernández；Gerhard Neumann；Marc Hanheide / 2020 / IEEE Robotics and Automation Letters
- 归属：主小问 Q3；同时支持 Q3
- 相关度：96.25/100；建模角色：candidate_model；baseline；validation；data_source
- 证据等级：B；依据：abstract
- 为什么相关：Q3需要在移动、切换频道和每次测量之间分配时间，本文提供可迁移的下一感知动作评价结构。RFID标签与干扰源都属无线电目标，但题面没有其距离或信号特征，必须仅用合法方位和有无信号重新设计效用。
- 内容概况：本文研究单个移动机器人发现环境中全部RFID标签的探索策略，通过多准则效用评价下一次感知动作。摘要明确同时考虑行走、信息获得、感知时间、电量以及RFID相关信息，并描述传感器扫描视场的动作安排。方法在Gazebo和实体机器人中评估，给出公开代码线索。它与本题最接近的地方是将移动和测量都视为有代价的动作，而不是只最小化路径长度。
- 初学者先记住：把一次动作的收益与总时间一起算：距离短可能要求更多停点扫描，走远一些也可能减少后续测量。实体实验找到所有标签只是实验结果，不能替代对任意源位置都成立的覆盖及终止证明。
- 方法：Next-Best-Sense动作选择；多准则效用评价；RFID在线探索与覆盖
- 数据：Gazebo仿真与实体机器人实验；摘要给出LCAS/nbs公开代码库线索，未在本轮访问或下载
- 变量/参数：访问距离；感知时间；信息收益；电量；扫描视场；标签发现情况
- 验证方式：Gazebo和实体机器人验证标签探索策略
- 局限：本轮仅阅读保存的题名和完整摘要，未阅读全文。；原RFID观测、视场和环境条件不完全等于题面。；电池或额外扫描动作不是题面参数，迁移时应删去或重写。；摘要未给有限时间发现所有未知源的数学保证，Q4需另证方向覆盖。
- 建议重点阅读：下一感知动作与多准则效用；行走和感知耗时建模；RFID信息项和视场扫描；Gazebo及实机实验和代码
- 本地原文：[PDF](<01_papers/08_Next-Best-Sense_ A Multi-Criteria Robotic Exploration Strategy for RFID_9bfd53f7.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/08_9bfd53f7/full.md>)；[分章目录](<01_papers/markdown/08_9bfd53f7/sections/>)
- 获取依据：open_access

## 9. Optimization-based Control for Bearing-only Target Search with a Mobile Vehicle

- 论文号：`doi:10.48550/arxiv.1908.00380`
- 作者 / 年份 / 来源：Zhuo Li；Keyou You；Shiji Song；Anke Xue / 2019 / arXiv (Cornell University)
- 归属：主小问 Q2；同时支持 Q2；Q3
- 相关度：96.25/100；建模角色：candidate_model；baseline；mechanism；validation
- 证据等级：B；依据：abstract
- 为什么相关：Q2不仅需要扩大交会夹角，还要支付移动和测量时间，本文的定位与接近双目标结构可提供具体候选方案。Q3可迁移估计、移动、再观测循环，但权重必须按题面真实时间目标重新设计。
- 内容概况：文章研究单个移动车辆仅用方位观测搜索未知目标，采用离散Dubins车辆模型，把改善定位和接近目标写成两个控制目标，再归一化并加权合成优化问题。目标位置由最小二乘估计，摘要通过仿真验证搜索策略，并说明方法不要求全局位置。它直接展示了测得更准与走得更近之间可能存在的冲突，契合本题第二观测点的取舍。
- 初学者先记住：最快接近当前估计点的方向未必能改善定位；稍作横向移动可能换来更稳定的角度交会。先分别画出接近项和信息项，再用实际秒数比较动作，避免未经标定的权重掩盖测量成本。
- 方法：双目标优化控制；方位最小二乘；离散Dubins车辆路径模型
- 数据：仿真场景；摘要无公开数值数据
- 变量/参数：车辆位置与航向；方位观测；定位目标；接近目标；归一化权重
- 验证方式：仿真检验仅方位搜索策略
- 局限：本轮仅阅读保存的题名和完整摘要，未阅读全文。；原模型的Dubins转弯约束不属于题面，应移除或另作说明。；题面已知机器人全局位置，不需要复刻其无全局坐标处理。；单目标搜索不等于未知10至16源、20频道的完整发现保证。
- 建议重点阅读：定位与接近的双目标；归一化权重和控制求解；方位最小二乘估计；仿真中的运动限制
- 本地原文：[PDF](<01_papers/09_Optimization-based Control for Bearing-only Target Search with a Mobile_5ffa5b6f.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/09_5ffa5b6f/full.md>)；[分章目录](<01_papers/markdown/09_5ffa5b6f/sections/>)
- 获取依据：open_access

## 10. Localization of Radio Signal Sources for Situational Awareness Enhancement

- 论文号：`doi:10.3390/s25237401`
- 作者 / 年份 / 来源：Krzysztof Malon；Paweł Skokowski；Gregor Pavlin / 2025 / Sensors
- 归属：主小问 Q4；同时支持 Q4；Q3
- 相关度：91.25/100；建模角色：mechanism；data_source；candidate_model；validation；interpretation
- 证据等级：B；依据：abstract
- 为什么相关：问题3和问题4的接口都直接返回direction、near或no_signal，负观测如何参与位置推断尤其关键。本文在同属无线电检测的场景中联合正负结果，可支持构造检测可行集；问题4仍须自行加入未知朝向和接收半径条件，防止错误排除。
- 内容概况：文章提出利用已有分布式无线电检测器进行被动发射源定位，把检测到信号的正观测和未检测到信号的负观测与环境数据联合起来缩小位置估计。该框架面向频谱监测、授权或非授权发射体跟踪以及干扰机定位，强调复用现有节点的检测结果。摘要还报告在示例城市区域进行估计算法实验。其价值在于明确把空检测当作具有条件的信息，而非简单丢弃或无条件判定没有目标。
- 初学者先记住：先写清一个源在什么位置和条件下会被检测到，再解释未检测意味着哪些假设组合不可能。没有信号不是附近没有源的同义词；把环境、接收能力和未知方向列入条件后，才有资格缩小位置可行域。
- 方法：利用现有分布式无线电节点的被动定位；正负检测结果融合；结合环境数据细化发射源位置估计
- 数据：分布式无线电检测节点的检测/未检测结果；示例城市区域环境数据；摘要未给开放数据链接
- 变量/参数：检测节点位置与结果；发射源位置；环境信息
- 验证方式：示例城市区域的定位估计实验，用于评价合作定位方法
- 局限：本轮仅阅读保存的摘要，未阅读全文。；原文为多节点合作检测，本题需在静态源假设下迁移为单机器狗的历史观测。；摘要未明确是否处理未知方向半平面辐射和隐藏接收半径，不能宣称直接解决Q4。；没有给全部未知源的发现及终止保证，必须另行论证覆盖。
- 建议重点阅读：正检测与负检测的观测模型；环境数据及覆盖/探测假设；合作定位融合规则和城市区域实验
- 本地原文：[PDF](<01_papers/10_Localization of Radio Signal Sources for Situational Awareness Enhanceme_15622c91.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/10_15622c91/full.md>)；[分章目录](<01_papers/markdown/10_15622c91/sections/>)
- 获取依据：open_access

## 11. A Counterexample to a Diameter Algorithm for Convex Polygons

- 论文号：`doi:10.1109/tpami.1982.4767248`
- 作者 / 年份 / 来源：Binay Bhattacharya；Godfried T. Toussaint / 1982 / IEEE Transactions on Pattern Analysis and Machine Intelligence
- 归属：主小问 Q1；同时支持 Q1
- 相关度：91.25/100；建模角色：validation；baseline；interpretation
- 证据等级：B；依据：abstract；metadata
- 为什么相关：问题一必须正确计算交会多边形内的最大距离，本论文直接提醒不能依据未经证明的距离单峰性或局部最远点规则跳过候选点。
- 内容概况：本文针对已有的凸多边形直径算法给出反例族，说明看似合理的候选点选择规则仍可能漏掉真正最远点对。摘要还指出任意简单多边形的直径可在线性时间内计算，但未展开具体实现和证明。其价值主要在算法验收：为问题一准备能击穿错误直径算法的几何实例，而不是提供无线电测向观测模型。
- 初学者先记住：先用全部顶点对枚举作为可信基线，再检验优化算法是否在特殊凸多边形上仍一致；复杂度较低并不自动保证算法正确。
- 方法：构造凸多边形直径算法的反例族
- 数据：暂未提取
- 变量/参数：凸多边形顶点；最远点对距离
- 验证方式：反例验证算法正确性
- 局限：仅核到摘要，具体反例坐标与证明尚未核验；不解决有界角误差可行域构造与最小覆盖圆
- 建议重点阅读：反例族的具体顶点构造与原算法失败原因；文中线性时间结论的适用条件，全文获取后核实
- 本地原文：[PDF](<01_papers/11_A Counterexample to a Diameter Algorithm for Convex Polygons_8426f3a0.pdf>)
- 本轮全文补充复核：已通过上海交通大学 VPN 的 IEEE 授权访问取得4页原文并核对身份。第I节完整复述 DIAMCON，第II节用 lunar polygon 说明局部距离停止会漏掉真正直径，附录证明 lunar 顶点至多两个；不应把结论扩张为所有线性算法失效。原图未给数值坐标，自建测试集需另行穷举验证。校订 Markdown 已剔除首页、末页的相邻论文，保留本篇正文、附录与8条参考文献；图形和原式疑点请对照 PDF。
- 可复制 Markdown：[全文](<01_papers/markdown/11_8426f3a0/full.md>)；[分章目录](<01_papers/markdown/11_8426f3a0/sections/>)
- 获取依据：sjtu_authorized_session

## 12. Real-Time Area Coverage and Target Localization Using Receding-Horizon Ergodic Exploration

- 论文号：`doi:10.1109/tro.2017.2766265`
- 作者 / 年份 / 来源：Anastasia Mavrommati；Emmanouil Tzorakoleftherakis；Ian Abraham；Todd D. Murphey / 2018 / IEEE Transactions on Robotics
- 归属：主小问 Q3；同时支持 Q3；Q4
- 相关度：83.75/100；建模角色：candidate_model；baseline；validation；interpretation
- 证据等级：B；依据：abstract；fulltext；public_page
- 为什么相关：Q3需要单机器人在未知目标数量下兼顾未探区域与已发现目标，该文正文和单机器人纯方位实验提供直接参照。Q4可借鉴保留非零未探信息的策略，但无信号更新必须考虑未知辐射方向。
- 内容概况：论文把区域探索和目标定位统一为对期望信息密度的遍历控制，并用滚动时域优化实时规划动作。正文明确讨论未知目标总数、有限传感范围和纯方位观测，不仅是一般覆盖框架；还报告单个Sphero机器人的方位定位实验。其做法避免只追随当前信息最大值而放弃其他可能区域，可支撑本题搜索未知源与精确定位已发现源的权衡。原实验用视觉位置生成方位并采用概率滤波，迁移到本题时需改为合法检测结果、停点动作和逐频道秒成本，保留确定性覆盖与清除兜底。
- 初学者先记住：遍历探索使访问分布逐渐匹配信息分布，但渐近性质不能直接证明有限时间已找到所有源。可以将其作为加速搜索的启发式层，同时另设确定的覆盖任务和完成条件，避免把稳定性结论误读成搜索保证。
- 方法：期望信息密度驱动的遍历探索；滚动时域控制；纯方位目标状态估计与信息更新
- 数据：仿真与实体机器人实验；摘要未给专用射频数据集
- 变量/参数：空间信息密度；机器人轨迹；控制时域；目标位置不确定性
- 验证方式：单个Sphero机器人纯方位定位实验，方位由相机位置生成；未知目标数与有限传感范围的仿真及实验比较
- 局限：期刊卷期年份为2018，2017为在线/预印本时期；本地PDF为同工作作者稿。；实验由视觉位置生成方位，不能当成射频硬件实测。；连续控制、EKF统计误差和测量频率需按本题停点逐频道成本重写。；遍历收敛或实验成功不等于本题现实限时内最坏情形全部清除。；未知发射半平面不在原方法直接保证范围内。
- 建议重点阅读：预期信息密度定义；滚动时域遍历控制；搜索与定位需求的统一；稳定性结论的具体对象
- 本地原文：[PDF](<01_papers/12_Real-Time Area Coverage and Target Localization Using Receding-Horizon E_9943249c.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/12_9943249c/full.md>)；[分章目录](<01_papers/markdown/12_9943249c/sections/>)
- 获取依据：open_access

## 13. On exploiting ‘negative’ sensor evidence for target tracking and sensor data fusion

- 论文号：`doi:10.1016/j.inffus.2005.09.002`
- 作者 / 年份 / 来源：Wolfgang Koch / 2007 / Information Fusion
- 归属：主小问 Q4；同时支持 Q3；Q4
- 相关度：81.25/100；建模角色：mechanism；candidate_model；interpretation
- 证据等级：B；依据：public_page
- 为什么相关：问题四的主要困难是无信号存在多个成因，直接把检测点周围划为空白会漏掉背向发射源，这篇论文能支撑更准确的负观测解释。
- 内容概况：论文讨论在目标跟踪和传感器融合中利用本应检测到却未出现的观测。其基本要求是先描述传感器在给定状态下的检测能力，再把观测缺失用于状态更新。对本题，无信号可以带来排除信息，但必须同时考虑源不存在、已经清除、距离超限和定向辐射背面等原因；论文提供的是负观测建模原则，并未给出本题未知发射半平面的完整覆盖结论。
- 初学者先记住：没有测量值也可能有信息，但只有在候选状态本应能被检测到时才可据此排除；先写可见性条件，再更新可能位置。
- 方法：负传感器证据；贝叶斯状态更新
- 数据：暂未提取
- 变量/参数：检测概率或可见性；候选目标状态；观测缺失
- 验证方式：论文记录中未提取，需阅读原文核查
- 局限：期刊全文尚未核验；当前依据本轮保存的出版社公开摘要。；不等于未知180度发射半平面下的确定性覆盖证明。
- 建议重点阅读：负观测的统计解释；检测能力与观测缺失；搜索与传感器融合示例
- 本地原文：[PDF](<01_papers/13_On exploiting ‘negative’ sensor evidence for target tracking and sensor_e3c427b4.pdf>)
- 可复制 Markdown：[全文](<01_papers/markdown/13_e3c427b4/full.md>)；[分章目录](<01_papers/markdown/13_e3c427b4/sections/>)
- 获取依据：sjtu_authorized_session
