# 无线电干扰源的快速自动定位与清除：文献调研与初步建模指南

## 一、赛题整体理解

本题要让一只机器狗在源数量未知时找出并清除全部无线电干扰源，同时尽量减少移动、测量、频道切换和清除的总时间。四问依次解决定位区域、第二测点、全向源完整搜索以及未知方向源的完整搜索。每次只检测一个频道，能获得有界误差方位、near或no_signal；同地点角误差固定，原地重复采样不能靠平均缩小误差。源在半径1800米圆域内，机器狗可以走出圆域，各源独占频道，接收半径隐藏但在1000至1500米之间。本轮完成76条检索查询并审阅508条去重候选，初选38篇后按用户要求再次严格检查相关性、方法增量和来源证据，最终保留13篇；四问均有直接参考，篇数由质量和独立用途决定。下面的文献编号01至13与最终名录对应，优先阅读顺序另行标出。题面依据是用户提供的Markdown正文和附件，工作PDF由这些材料转换，不能称为官方原始赛题PDF。本总览包含文献支持的模型及按题面条件独立推导的几何基线；没有运行赛题仿真、模拟器演练或正式测试，也没有清除率或耗时成绩。所有Markdown供文字阅读，公式、表格、图示和算法条件须查PDF；部分公式可能缺失，不能直接当作可执行算法输入。 本轮补充获取后，最终13篇均已取得并验证原生PDF；文献11通过用户连接的上海交通大学VPN及IEEE授权页面下载，仍属于订阅原文。

题面要求的交付：问题1：由多个检测点和示向度计算多边形定位区域直径的算法，以及直径圆能否覆盖区域的严格判断。；问题2：在首次全向源示向度已知时，给出第二检测点选择策略与候选区域，并解释定位精度与移动代价。；问题3：在20个频道、10至16个未知全向源条件下，给出保证全部清除的搜索、定位、频道安排、清除和停止算法，并提出模拟器验证方案。；问题4：针对全向与未知方向定向源混合情形修正检测、定位和停止策略，尤其处理无信号观测的歧义，并提出模拟器验证方案。；逐问中英文关键词、合法来源中最强相关且整题不超过50篇的文献、逐篇导读及建模入门指南；对身份和结构验证成功的PDF保留PDF并转换为Markdown。；题面要求问题3、问题4各做三次正式测试并提交加密日志；本轮任务是前期文献调研，不将模拟建议或示例误称为已执行的正式测试结果。
需要优先核查的假设：题面只给出全局角误差在[-1°,1°]且同地点重复测量误差固定，未给出独立、同分布、均匀或高斯分布；随机误差模型仅可作为经说明和验证的辅助假设。；返回示向度保留两位小数；应核对误差界是否已经包含显示舍入，并对几何判定设置有说明的数值容差。；每个源的有效接收半径属于[1000,1500]米且隐藏，不能统一当作已知1500米；完整搜索应基于保守半径下界论证。；问题1所称多边形定位区域需要非空且有界；平行、近共线或不一致测向可能导致空集、无界集或退化线段，算法必须说明处理方式。；问题1仅问多边形交会区域；额外与1800米目标圆或距离界相交会产生曲边区域，必须区别精确区域与多边形近似。；第二检测点尚不知道源的真实距离，不能直接套用以已知目标为中心的正交观测结论；需对首次观测可行域进行稳健或期望评估。；问题4定向源的信号覆盖是未知方向的闭半平面与未知半径圆盘之交；单次无信号不能将检测点1000米邻域全部排除。；总源数只知10至16，不能发现10个或短暂收不到信号就停止；须论证每个未清除频道不存在残留源，或使用可证明完整的兜底覆盖。；题面未提供源位置、数量、接收半径和定向方向的概率分布，也没有可直接读取的案例数据；仿真分布、随机种子和结果必须标为自行设计。；机器狗可以走出目标圆，移动无障碍且按直线欧氏距离计费；不能无依据添加地形障碍、连续运动中测量、RSS数值、TDOA或多机器人观测。；现场算法的主要优化量是虚拟定位清除总时间，现实程序运行时间和接口时限另计；最优定位精度并不自动等于最短完成时间。

## 二、逐小问拆解

### Q1（文献权重 3/5）

一次有±1°误差的示向度把目标限制在一个窄楔形内，多次测向的交集才是仍然可能的位置。本问要求计算区域内最远两点的距离，还要判断以这个距离作为直径的圆能否覆盖区域。最大点间距离和最小覆盖半径是两个不同量。

- 目标：建立正确的有界角误差几何，求凸定位多边形直径，并判断覆盖圆是否能支持一次20米清除。
- 输入：同一频道各测点坐标、从正东逆时针计的示向度、±1°误差界及两位小数显示规则。；是否另加1800米目标圆和接收距离约束；加入圆约束后边界可能含圆弧，须区别于本问纯半平面交。
- 输出：把正向角度楔形写为两个有向半平面并求交，输出按边界排列的顶点，以及空集、无界集和退化线段等状态。；对k个凸多边形顶点先做O(k²)最大点对穷举，再实现旋转卡壳并逐例核对。文献03用于半平面交，02用于卡壳思想，11用于反例检验。；用文献01的最小覆盖圆求圆心c和半径ρ，并检查c到全部顶点的最大距离。文献04说明给定估计点的最坏误差如何由可行区域极点控制。；给出反例：边长D的等边三角形直径为D，但最小覆盖半径为D/√3>D/2，所以一般凸多边形不能被某个直径D的圆完全覆盖。；清除的保守判据是存在c使所有可行位置距c不超过20米；ρ≤20米足够，而区域直径≤40米单独并不足够。
- 成功标准：区分示向射线与无向直线，正确处理0°/360°跨界及±1°约束。；对非空有界凸多边形得到正确直径；与所有顶点对穷举基线一致。；不把最长顶点对的中点半径圆误当为所有凸多边形的覆盖圆。；明确空集、无界、重复观测、共线和退化区域等适用边界。
- 关键难点：角度是有向射线而非无向直线；必须处理0°/360°跨界、边界包含关系和角度单位。；近共线或近乎平行观测可能留下很长或无界区域，不能任意加入大方框后把裁剪结果当成真实误差界。；最远点对中点未必是最小覆盖圆圆心。若可行集含圆弧，应使用精确曲边计算或包含真实集合的保守外包，不能只取少量内采样点。；重复点、共线点、平行边、舍入及浮点容差要有独立用例；不应丢弃不利观测来制造非空交集。；文献04原PDF式(11)和式(12)的负号位置存在异常，阅读稿已保留提示而未擅改论文；实现半平面约束必须从角度几何独立核对不等式方向。
- 依赖小问：无
- 需要的文献证据：mechanism；candidate_model；baseline；validation；constraint_basis；interpretation

### Q2（文献权重 4/5）

首次测向只知道方向，不知道沿这个方向有多远。第二次测量应在能改善交会几何的地方进行，但横向走得越远也越费时间，而且不一定继续收到信号。应比较当前整个可行区域上的最坏后果，而不是把真实源位置当作已知来画理想直角。

- 目标：给出只利用已有观测的第二测点候选区域和选择原则，兼顾最坏定位误差、可探测性与移动耗时。
- 输入：首次位置S1、示向度θ1和正检测结果；目标圆域、±1°误差和R∈[1000,1500]。；机器狗5米/秒的速度、每次检测5秒和频道切换状态；位置是已知量，源真实距离及R不是输入。
- 输出：由首次楔形、目标圆及正检测距离条件建立位置—接收半径联合可行集。；在当前测点前方及两侧生成有限的方向、步长候选；说明候选域与数值退化检查，不声称某个未经标定的固定步长普遍最优。；按可能源位置与容许角误差预测第二次观测，比较更新后最坏直径或最小覆盖半径，并与路程/5、测量成本形成精度—时间候选组。；需要保证再探测时，对与首次正观测相容的全部位置和R检查可见性；不能把R统一设为1500米。无法保证时，算法必须包含第二次no_signal的更新和恢复步骤。；先用文献04、07建立有界最坏误差评价，再用09的定位—接近双目标生成动作，05提供实际无线电方位观测与主动选点闭环的参照。
- 成功标准：选点只使用当前可获取信息，不依赖隐藏的真实源位置或接收半径。；分析近共线观测的病态性，以及误差界下第二观测后的最坏定位区域。；将远距离横向移动造成的额外时间纳入解释，避免只优化理想信息量。；随机误差信息矩阵作为辅助工具时披露其分布假设，并用有界误差几何检验。
- 关键难点：正交交会只在目标位置已知等条件下容易描述，不能直接给未知距离时唯一的实际第二点。；单独预测区域中心的方位会低估最坏不确定性；有限网格可用于评分，但安全几何应保留真实可行集的外包。；题面未给误差独立性、高斯分布或源位置先验。信息量、协方差或统计点估计只能作明确假设下的比较，不能替代固定角界。；文献07的静态多传感器方形布设、09的Dubins转弯和无GPS设置均需改写；题面机器狗可以直线移到给定坐标。；候选步长、信息与接近权重、规划时域和回退预算缺少可直接套用的参数证据；下一点坐标或动作序列等优化变量也要按本题明确定义。
- 依赖小问：Q1
- 需要的文献证据：mechanism；variable；parameter；candidate_model；baseline；validation；constraint_basis

### Q3（文献权重 5/5）

先证明所有可能位置、所有未解决频道都会被检查到，再优化行动顺序。总源数只知10至16，清除了10个或者连续无信号都不能作为停止依据。每个频道至多一个源，适合分别保存发现、定位、清除与排除证据。

- 目标：在全向源条件下完成有完整性保证的搜索、局部定位和清除，并减少总虚拟时间。
- 输入：1800米圆域、20频道、10至16个静态全向源及各源未知但至少1000米的接收半径。；原点和频道1的初始状态，direction、near、no_signal及清除成功/失败反馈。；动作串行、移动和动作耗时、现实20分钟及实际剩余运行窗口。
- 输出：按频道维护未发现、已发现待定位、待清除、已清除、有完整覆盖证据的空频道等状态；状态只能由合法执行的动作反馈推进。；以路线A的7点全向覆盖为发现基线，保存每个未解决频道实际完成的检测点；局部追踪结束后继续未完成覆盖。；near时直接在当前位置清除；direction时用Q1/Q2继续定位，在安全覆盖圆中心清除；困难情况使用有限条带清除兜底。；统一成本T=总路程/5+5×检测次数+实际频道切换次数+5×成功清除次数+3×失败清除次数。最短路径不自动等于最短完成时间。；停止必须同时满足：所有已发现源均收到success，所有其余频道均完成足以排除残留源的覆盖；随后才退出。；文献08支持把行走与感知时间一起评价，06支持未知多静态源的二值搜索，12支持未知数量下覆盖与方位定位的共同调度。
- 成功标准：全部源清除优先于平均时间优化；不以已发现数量或连续空观测替代完整搜索证明。；总时间精确计入路程/5、每次检测5秒、实际频道切换1秒、成功清除5秒及失败清除3秒。；利用每频道至多一源，区分无信号的距离原因、空频道与已清除状态。；同点重复检测不能降低固定测向误差；接口动作串行且同一动作重试保持幂等。；遵守实际剩余现实时间与100小时虚拟时间限制，并保留测试过程与案例编号。
- 关键难点：对全向源，no_signal可排除保证能接收的近邻区域；必须按频道区分从未发现、已确认存在和已清除。；扫描20频道需要时间；同点可测多个未解决频道，成功清除后可停止检测该频道，但原地重复同频道方向不能降低固定误差。；文献06只使用信号有无，不使用RSS，原文AoA是进一步扩展而非已实现能力；其概率beacon与未知环境模型仍需改写。；文献08的RFID功率、视场和电池，12的连续运动与概率滤波，都不是题面直接提供的输入；只迁移动作效用与调度结构。；几何上有限的动作序列仍可能因请求数量和网络等待超过现实20分钟；须单独测接口吞吐并预留回退时间，不能以虚拟时间小来保证现实可执行。
- 依赖小问：Q1；Q2
- 需要的文献证据：background；mechanism；data_source；candidate_model；baseline；validation；constraint_basis；interpretation

### Q4（文献权重 5/5）

定向源只向一个闭半平面发射。机器人在背面时，即使很近也可能完全无信号，因此不能沿用第三问的近邻排除规则。需要同时保留源位置、朝向、半径和不存在等解释，并采用对所有朝向都有效的多侧覆盖。

- 目标：在全向与未知朝向定向源混合时保持保守推断，保证发现和清除完整性，并优化额外检测与移动代价。
- 输入：Q3全部条件；源类型、定向数量和朝向未知。定向接收域为距离圆盘与朝向两侧各90°的闭半平面之交。；所有检测与清除历史；near仍受信号覆盖角约束，20米光学清除不受发射方向约束。
- 输出：对尚未解决频道保留存在性、类型、位置x、接收半径R和方向单位向量n的联合可行解释。；定向正观测要求距离≤R且n·(测点−x)≥0，再叠加方位界；负观测保留无源、已清除、超距离或处于背面的可能原因，不能无条件删除1000米邻域。；用路线A的81点多侧覆盖给任意朝向的发现证明，允许圆外测点；局部选点可用换侧观测减少方向歧义，但不取代覆盖账本。；一旦几何证明目标距清除点≤20米即可清除，无须先让射频可见。对已确认存在且未清除的源，清除失败可以产生不受发射朝向影响的距离排除。；文献10提供无线电正负检测融合实例，13提供依赖检测能力解释负证据的原理；两者都没有给出本题未知半平面下的完整覆盖定理。
- 成功标准：不将Q3基于最小接收半径的无信号排除规则直接搬用于未知方向源。；对目标圆边缘、最小接收半径、辐射朝外、覆盖边界等情形检查发现与停止保证。；显式区分方向信号接收与不受方向影响的20米光学清除。；在完整清除条件下比较额外观测成本、路径长度和总虚拟时间，并披露保证所依赖的条件。
- 关键难点：位置、方向和半径耦合；简单方向粒子丢失或后验趋近零不等于某个真实方向已经不可能。；在圆域边缘向外发射的源会击穿只在圆内采样的简单方案，必须利用机器狗可走出圆域的条件。；连续方向需用保守区间或外包集合表示；若离散样本只用于优化评分，不得据它们删除安全层可行解释。；负观测不能被错误当作证据缺失，也不能被过度解释；先写检测逻辑，再做集合或概率更新。；联合状态表示、方向区间宽度、剪枝容差、收益权重和回退预算没有可直接采用的外部标定依据。完整性证明和现实限时可执行性需要分别验证。
- 依赖小问：Q1；Q2；Q3
- 需要的文献证据：mechanism；variable；parameter；candidate_model；baseline；validation；constraint_basis；interpretation

## 三、中英文关键词与实际检索式

- `convex_polygon`（core_object，用于 Q1）：中文 凸多边形；英文 convex polygon；证据用途 background；candidate_model。
- `bearing_localization`（core_object，用于 Q2）：中文 纯方位定位；测向定位；英文 bearing-only localization；bearing-only target localization；证据用途 background；mechanism。
- `radio_source_localization`（core_object，用于 Q3；Q4）：中文 无线电源定位；辐射源定位；英文 source localization；radio source localization；RF emitter localization；transmitter localization；证据用途 background；mechanism。
- `halfplane_intersection`（mechanism，用于 Q1）：中文 半平面交；英文 half-plane intersection；证据用途 mechanism；candidate_model。
- `polygon_diameter`（variable，用于 Q1）：中文 多边形直径；英文 diameter；证据用途 variable；interpretation。
- `bounded_error`（parameter，用于 Q1；Q2）：中文 有界测量误差；英文 bounded measurement error；bounded error；证据用途 parameter；constraint_basis。
- `enclosing_circle`（method，用于 Q1）：中文 最小覆盖圆；英文 minimum enclosing circle；smallest enclosing circle；证据用途 candidate_model；interpretation。
- `rotating_calipers`（baseline，用于 Q1）：中文 旋转卡壳；英文 rotating calipers；证据用途 baseline；candidate_model。
- `geometric_robustness`（validation，用于 Q1）：中文 几何算法鲁棒性；英文 geometric robustness；证据用途 validation。
- `active_localization`（mechanism，用于 Q2）：中文 主动定位；英文 active localization；active sensing；证据用途 mechanism；candidate_model。
- `sensor_geometry`（variable，用于 Q2）：中文 观测几何；英文 sensor geometry；证据用途 variable；baseline；candidate_model。
- `set_membership`（method，用于 Q2；Q3；Q4）：中文 集合成员估计；英文 set-membership estimation；set membership localization；证据用途 candidate_model；parameter。
- `travel_cost`（constraint，用于 Q2；Q3；Q4）：中文 移动代价；英文 travel cost；证据用途 constraint_basis；variable。
- `worst_case_localization`（validation，用于 Q2）：中文 最坏情形定位误差；英文 worst-case localization error；证据用途 validation；constraint_basis。
- `directional_radiation`（mechanism，用于 Q4）：中文 定向辐射源；英文 directional transmitter；directional radiation；证据用途 mechanism；constraint_basis。
- `coverage_path`（mechanism，用于 Q3；Q4）：中文 覆盖路径规划；英文 coverage path planning；coverage planning；证据用途 mechanism；candidate_model。
- `mobile_robot`（context，用于 Q3；Q4）：中文 移动机器人；英文 mobile robot；证据用途 background。
- `multichannel_search`（variable，用于 Q3；Q4）：中文 多频道搜索；英文 multichannel search；证据用途 variable；constraint_basis。
- `binary_observations`（data，用于 Q3；Q4）：中文 二值观测；英文 binary observations；证据用途 data_source；mechanism。
- `lawnmower_search`（baseline，用于 Q3；Q4）：中文 往复式扫描；英文 lawnmower search；证据用途 baseline。
- `coverage_guarantee`（validation，用于 Q3；Q4）：中文 完整覆盖；英文 complete coverage；证据用途 validation；constraint_basis。
- `stopping_rule`（interpretation，用于 Q3；Q4）：中文 停止准则；英文 stopping criterion；证据用途 interpretation；validation。
- `unknown_orientation`（parameter，用于 Q4）：中文 未知朝向；英文 unknown orientation；证据用途 parameter；variable。
- `negative_information`（method，用于 Q4）：中文 负观测信息；英文 negative information；negative observations；证据用途 candidate_model；mechanism；interpretation。

代表性实际检索式：

- [core/en/Q1] `"convex polygon" AND "half-plane intersection"`
- [core/en/Q1] `"convex polygon" AND diameter`
- [core/zh/Q1] `凸多边形 AND 多边形直径`
- [core/zh/Q1] `凸多边形 AND 半平面交`
- [core/en/Q2] `"bearing-only localization" AND "sensor geometry"`
- [core/en/Q2] `"bearing-only localization" AND "active localization"`
- [core/zh/Q2] `纯方位定位 AND 主动定位`
- [core/zh/Q2] `纯方位定位 AND 观测几何`
- [core/en/Q3；Q4] `"source localization" AND "mobile robot"`
- [core/en/Q3；Q4] `"source localization" AND "coverage path planning"`
- [core/zh/Q3；Q4] `无线电源定位 AND 覆盖路径规划`
- [core/zh/Q3；Q4] `无线电源定位 AND 移动机器人`
- [core/en/Q4] `"source localization" AND "directional transmitter"`
- [core/zh/Q4] `无线电源定位 AND 定向辐射源`
- [gap/en/Q1] `"convex polygon" AND "bounded measurement error"`
- [gap/en/Q1] `"convex polygon" AND "minimum enclosing circle"`
- [gap/en/Q1] `"convex polygon" AND "geometric robustness"`
- [gap/en/Q1] `"convex polygon" AND "rotating calipers"`
- [gap/zh/Q1] `凸多边形 AND 旋转卡壳`
- [gap/zh/Q1] `凸多边形 AND 最小覆盖圆`
- [gap/zh/Q1] `凸多边形 AND 有界测量误差`
- [gap/zh/Q1] `凸多边形 AND 几何算法鲁棒性`
- [gap/en/Q2] `"bearing-only localization" AND "bounded measurement error"`
- [gap/en/Q2] `"bearing-only localization" AND "travel cost"`
- [gap/en/Q2] `"bearing-only localization" AND "worst-case localization error"`
- [gap/en/Q2] `"bearing-only localization" AND "set-membership estimation"`
- [gap/zh/Q2] `纯方位定位 AND 移动代价`
- [gap/zh/Q2] `纯方位定位 AND 集合成员估计`
- [gap/zh/Q2] `纯方位定位 AND 有界测量误差`
- [gap/zh/Q2] `纯方位定位 AND 最坏情形定位误差`
- [gap/en/Q3；Q4] `"source localization" AND "stopping criterion"`
- [gap/en/Q3；Q4] `"source localization" AND "multichannel search"`
- [gap/en/Q3；Q4] `"source localization" AND "travel cost"`
- [gap/en/Q3；Q4] `"source localization" AND "lawnmower search"`
- [gap/en/Q3；Q4] `"source localization" AND "binary observations"`
- [gap/en/Q3；Q4] `"source localization" AND "set-membership estimation"`
- [gap/en/Q3；Q4] `"source localization" AND "complete coverage"`
- [gap/zh/Q3；Q4] `无线电源定位 AND 多频道搜索`
- [gap/zh/Q3；Q4] `无线电源定位 AND 移动代价`
- [gap/zh/Q3；Q4] `无线电源定位 AND 二值观测`
- [gap/zh/Q3；Q4] `无线电源定位 AND 完整覆盖`
- [gap/zh/Q3；Q4] `无线电源定位 AND 集合成员估计`
- [gap/zh/Q3；Q4] `无线电源定位 AND 往复式扫描`
- [gap/zh/Q3；Q4] `无线电源定位 AND 停止准则`
- [gap/en/Q4] `"source localization" AND "negative information"`
- [gap/en/Q4] `"source localization" AND "unknown orientation"`
- [gap/zh/Q4] `无线电源定位 AND 未知朝向`
- [gap/zh/Q4] `无线电源定位 AND 负观测信息`
- [expansion/en/Q1] `"convex polygon" AND "bounded error"`
- [expansion/en/Q1] `"convex polygon" AND "smallest enclosing circle"`
- [expansion/en/Q2] `"bearing-only localization" AND "bearing-only target localization"`
- [expansion/en/Q2] `"bearing-only localization" AND "set membership localization"`
- [expansion/en/Q2] `"bearing-only localization" AND "active sensing"`
- [expansion/en/Q2] `"bearing-only localization" AND "bounded error"`
- [expansion/zh/Q2] `纯方位定位 AND 测向定位`
- [expansion/en/Q3；Q4] `"source localization" AND "set membership localization"`
- [expansion/en/Q3；Q4] `"source localization" AND "radio source localization"`
- [expansion/en/Q3；Q4] `"source localization" AND "coverage planning"`
- [expansion/zh/Q3；Q4] `无线电源定位 AND 辐射源定位`
- [expansion/en/Q4] `"source localization" AND "negative observations"`
- [expansion/en/Q4] `"source localization" AND "directional radiation"`
- [gap/en/Q1；Q2] `Sensor placement and selection for bearing sensors with bounded uncertainty`
- [gap/en/Q1；Q2] `Characterizing the Worst-Case Position Error in Bearing-Only Target Localization`
- [gap/en/Q1] `Solving Geometric Problems with the Rotating Calipers`
- [gap/en/Q1] `Smallest enclosing disks balls and ellipsoids`
- [gap/en/Q4] `On exploiting negative sensor evidence for target tracking and sensor data fusion`
- [gap/en/Q2；Q3；Q4] `Trajectory Optimization for Multi-Sensor Multi-Target Search and Tracking with Bearing-Only Measurements`
- [gap/en/Q3；Q4] `Spatially Intelligent Patrol Routes for Concealed Emitter Localization by Robot Swarms`
- [gap/en/Q1；Q2] `Characterizing the Worst-Case Position Error in Bearing-Only Target Localization`
- [gap/en/Q1；Q2] `Solving Geometric Problems with the Rotating Calipers`
- [gap/en/Q1；Q2] `Smallest enclosing disks balls and ellipsoids`
- [gap/en/Q2；Q3；Q4] `Trajectory Optimization for Multi-Sensor Multi-Target Search and Tracking with Bearing-Only Measurements`
- [gap/en/Q1；Q2] `bearing only localization bounded uncertainty sensor placement`
- [gap/en/Q2；Q3；Q4] `radio emitter localization mobile robot active sensing`
- [gap/en/Q2；Q3；Q4] `directional source localization negative observations search`
- [expansion/en/Q3；Q4] `id:2510.14018`

## 四、论文来源、API 与上海交大授权访问

- OpenAlex：跨学科元数据与 OA 位置；`OPENALEX_EMAIL` 和可选 API key 可改善稳定性。
- Semantic Scholar：引用与语义补充；可选 API key 有助于配额。
- Crossref：DOI 与出版元数据；通常无需 key。
- PubMed/PMC、Europe PMC：生命医学题目按需使用；NCBI API key 可选。
- arXiv：预印本元数据和公开 PDF；通常无需 key。
- Unpaywall：核验合法 OA 副本；OA 获取阶段需配置 `MEDSCI_CONTACT_EMAIL`。
- 出版社公开页面与作者/机构仓储：仅使用公开全文或用户依法享有的访问权限。
- 中文来源：按题目需要使用公开可核验的元数据记录；不抓取封闭数据库。
- 上海交大授权：用户明确同意后，可在可见浏览器中亲自完成 JAccount、密码和验证码；当前会话 Cookie 由浏览器自动携带，Agent 不读取或导出。若浏览器批量下载不稳定，用户还可显式导出临时、限定域名的 Netscape Cookie 文件，由经请求哈希批准的脚本仅在内存中使用。订阅下载仅供授权用户本人使用，不自动等同于 OA 或可再分发。

## 五、可实行技术路径

### 确定性覆盖与有界几何定位（A）

适用小问：Q1；Q2；Q3；Q4

先建立每个环节都能说明不漏源原因的基线：有限测点保证发现，角度可行集保证定位安全，覆盖圆或有限清除点保证清除。文献03、04、07支撑有界观测几何，02、11支撑直径算法及检验，01支撑最小覆盖圆。下面7点、81点和228点构造均按题面独立推导，并非某篇论文已给出的赛题解法。证明以各动作合法执行完成为条件，不等于已验证现实限时内能完成。

- 实施步骤：统一几何与串行接口：每条direction形成±1°正向楔形，维护保守可行区域；直径用穷举校验卡壳，清除前重算最终圆心到全部顶点的最大距离。检测频道、当前位置、虚拟时刻、覆盖完成项与清除成功分别记账。；7点全向发现证明：取原点及半径1200米正六边形的6个顶点。在每点扫描所有尚未确认清除频道。源距原点r≤1000米时由原点覆盖；r∈[1000,1800]时最近六边形顶点的夹角|δ|≤30°，距离平方为r²+1200²−2400r cosδ。最坏角是±30°，所得关于r的凸二次式在该区间的最大值由端点取得，最坏距离约968.902米<1000米。因此7点检测完成后，每个全向源必已被发现或此前清除。该构造没有证明点数最少或路径最短。；81点任意朝向发现证明：取每个坐标均来自{−2400,−1800,−1200,−600,0,600,1200,1800,2400}的点，共81点。对任意源s，取所有包含s的闭网格单元的角点集V；格内用1个单元，格边用2个，格点用4个。所有v∈V每个坐标距s至多600米，因此||v−s||≤600√2≈848.528米<1000米；同时s严格位于conv(V)内部。若某非零方向n对所有v都有n·(v−s)≤0，conv(V)将落在过s的一个闭半平面内，矛盾于s为内点。因此总有角点满足n·(v−s)>0，严格位于发射半平面内且不与源重合。s的各坐标在[−1800,1800]，距外框至少600米，所需相邻单元均存在。允许圆外检测使该证明覆盖目标圆边界和朝外源。扫描全部尚未清除频道后，任意全向或定向源均已被发现或清除。；发现后的常规处理：near时当前位置已在5米内，可以清除；direction时先做少量Q2主动测向，若可行区域最小覆盖半径≤20米，在对应圆心清除。仅将success记为已清除。若几何交不一致，先检查测向方向、角度舍入、频道归属和数值容差。；228点条带清除证明：取任一已检测到的direction，以测点为原点、示向度为局部x轴。由源距≤1500米且角误差≤1°，源位于0≤x≤1500、|y|≤1500 sin1°<27米。取x=0,20,…,1500的76个值与y∈{−20,0,20}组合成228个清除点。条带内任一点与最近清除点的横、纵坐标差均≤10米，距离≤10√2<20米。对该已发现而未清除的频道逐点执行清除，出现success即停止；动作确实完成时必成功。光学清除不受发射方向影响，因此Q3/Q4共用。若显示舍入需要额外角裕量，应先重算条带宽度并重新检查覆盖。；局部清除后回到未完成覆盖任务，或按账本重排剩余访问顺序。所有已发现源均success且每个其余频道完成完整测点集检测后，才可排除所有残留源并退出。条带清除用于定位进展停滞时兜底，正常情况优先缩小可行集以减少动作。
- 最低数据需求：题面给定的区域、接收半径上下界、角误差、5米near、20米清除、20频道、速度和动作耗时。；合法检测及清除历史、位置和频道状态、各频道覆盖账本。；后续自行构造的几何验证案例；它们不是官方隐藏案例或正式成绩。
- 候选模型：文献03在线半平面交，04有界方位可行多面体及极点误差，07有界楔形的最坏不确定性指标。；文献02的卡壳思想与11的反例检验；文献01的随机增量最小圆。；由题面独立推导的7点/81点发现、228点清除、逐频道状态机和停止证明。
- 验证方法：等边和钝角三角形、矩形、细长凸多边形、共线与重复点、空交、无界交逐例检验；卡壳与最大点对穷举一致，覆盖圆包含全部顶点。；对7点覆盖核对端点最大距离；对81点覆盖检查格内、格边、格点、圆边界和发射半平面边界，使用连续几何证明而非只做随机抽样。；对228点验证完整条带的最远最近点距离，检查坐标变换及角度显示舍入是否需要裕量。；未来自设场景覆盖源数10至16、接收半径1000/1500、误差0/±1°、近源背向、边界朝外以及清除失败；明确数据生成方式和随机种子。；未来演练分别记录完整性、路程、测量/切换/失败清除数、总虚拟时间及现实运行时间；测串行接口吞吐后才判断剩余动作能否在现实20分钟内执行。
- 风险：81点逐频道检测和228点局部清除可能产生大量请求；静态几何证明没有保证现实20分钟内的全部执行。；粗网格内逼近、擅自丢弃观测或错误角度方向会使可行集漏掉真实源，从而破坏清除安全。；本轮未运行模拟器或离线场景试验，不能报告基线已达到100%清除或满足耗时。；若官方澄清改变边界、显示误差或行动范围，需要重新核对这些构造。
- 适用条件：先完成可解释、可验收的基线，适合将完整性与数值正确性作为第一优先；其动作效率需在后续实现与演练中改进。

### 保留完整覆盖的在线主动规划（B）

适用小问：Q2；Q3；Q4

在路线A的保守可行集和覆盖账本上选择更划算的下一动作：继续探测已有源、就近清除、顺带扫描其他频道或访问尚未覆盖位置。文献09提供单车定位与接近的双目标，08提供移动和感知多成本，06与12提供未知目标探索和定位之间的调度。启发式只改善效率，不决定安全排除或最终停止。

- 实施步骤：分别维护安全层与规划层。安全层保存真实解释的保守外包、合法覆盖和success；规划层可用样本、信息密度或概率权重估计动作收益，但其近似不得删去安全层仍可行的解释。；候选动作包含：完成一个剩余覆盖点的频道扫描、横向移动改善某源交会几何、在安全覆盖圆中心清除、利用当前位置检查其他未解决频道。候选集先保持小而可解释。；为候选计算实际秒成本：路程/5、必要切换和测量/清除耗时。定位收益可用最坏覆盖半径或直径的下降，探索收益可用确定未覆盖任务或未排除解释的减少。按09理解定位与接近的冲突，按08组织多准则；权重经后续演练确定，不直接抄RFID功率、电池或飞行转弯参数。；以06的二值搜索区分探索与发现阶段，并利用本题已有频道身份消除不必要的数据关联；若采用12的期望信息密度与滚动时域，则把连续控制改为合法停点动作，保持未探区域的信息，不以渐近遍历性作有限停止证据。；Q4保留位置x、存在性、类型、R和n。对定向正观测加入距离≤R及n·(测点−x)≥0；no_signal保留超距离或n·(测点−x)<0等析取。10和13提供条件化负证据原则，但具体半平面模型自行推导；方向粒子只评分，安全排除使用保守区间或多集合。；按增量时间插入附近清除和机会扫描，并持续更新剩余覆盖任务。设局部进展停滞、优化预算达到阈值或剩余现实时间接近预留量等回退条件，恢复路线A。回退余量必须依据实测吞吐与最坏剩余动作安排。；终止仍由完整覆盖和成功清除账本批准。概率接近零、优化器收敛、连续无信号或已经清除10个均不能触发最终停止。
- 最低数据需求：路线A全部状态、当前剩余覆盖任务、候选测点与清除点。；待标定的候选间距、收益权重、规划时域、方向区间和计算预算；实测串行响应时间用于回退安排。；若使用概率先验，必须明确为队伍附加假设；题面没有提供源位置、朝向、半径或误差的分布。
- 候选模型：04、07的最坏区域评价作为安全检查，05的无线电方位观测—移动闭环及09的单车双目标作为局部策略。；08的Next-Best-Sense多成本选择，06的多静态源二值信息探索，12的未知目标数下方位遍历探索。；10的无线电正负检测集合融合及13的负证据理论；仅采用题面允许的观测和自行证明的可见性条件。
- 验证方法：未来在同一批自设场景上比较A与B，并保留同等覆盖和清除判据；官方随机案例不能宣称可读或控制其隐藏真值。；逐项去除主动选点、机会扫描、访问重排或联合方向更新做消融，比较完整性与总秒成本，而不是只展示最快一次。；改变步长、效用权重、规划时域、方向区间宽度及回退余量做敏感性分析；安全集合不能因调参丢掉真实解释。；以背向近源、圆边朝外源、格边格点源和连续no_signal作为Q4压力例，检查是否错误排除。；分别统计虚拟总时间与现实时间分布、高分位请求耗时、失败清除数和未完成任务；在真实限时内有足够回退量后才尝试正式测试。
- 风险：概率信息密度和有限候选优化可能偏离真实最坏情形，不能承担发现完备性。；Q4联合集合与负观测析取会膨胀，复杂求解可能消耗现实20分钟；需要受限规划预算。；若提前花完预算而未完成剩余覆盖，路线B失去全清除依据。；文献的实验成功、平均精度、遍历稳定与本题最短完成时间是不同结论。
- 适用条件：路线A的实现已经通过几何、接口和演练验证后，用少量可解释动作评分减少时间；条件不成熟时保持小候选集和可靠回退。

## 六、建议主路径与最小开工计划

先按03→04→07读清半平面交、有界方位误差和最坏不确定性，再读02→01→11完成直径、最小覆盖圆与反例检验。实现路线A的几何、7点/81点覆盖、清除账本和有限兜底。随后按09→05→08学习第二测点、单载体定位和感知成本；10→13建立Q4负观测逻辑；06→12扩展未知源探索与已有源定位的调度。先证明不漏，再优化动作。这里的箭头表示阅读顺序，编号始终是最终13篇名录编号。两条路线都只是文献综合与建模开工方案，尚无本题仿真或正式成绩。

1. 先做题面参数和接口表：1800米区域、R∈[1000,1500]、±1°、5米near、20米清除、20频道、5米/秒及动作秒成本。区分虚拟时间、现实20分钟与平台实际剩余窗口；确认/clear的channel不是测向频道切换。
2. 按优先阅读顺序提取每篇能直接使用的数学对象、要重写的假设和验证方法。文献提供方法不等于提供本题参数；没有完整核读的部分不写成已复现结论。
3. 独立实现Q1最小闭环并用手算几何案例核对：角度转半平面、交集、直径、最小覆盖圆。对文献04式(11)-(12)从角度关系重推符号，不修改原论文来掩盖异常。
4. 分别整理7点全向覆盖、81点多侧覆盖、228点条带清除的距离与凸包证明，将格边格点、源重合、边界接收和舍入列成实现验收项。
5. 建立串行接口与频道账本：只有accepted=true推进状态；同一动作故障重试保持request_id与原请求内容，新动作使用新ID。accepted=false的time=0不当作当前虚拟时刻。用附件计时例核对切换和清除语义。
6. 后续先用明确标注为自行设计的场景联调A，再用演练检查完整清除、现实吞吐和日志体积。图书馆授权会话只用于论文访问；本轮没有登录赛题模拟器，也未运行演练或正式测试。
7. 基线通过后，每次只加入一种B路线改动，记录参数、随机种子、消融和失败例；将回退预留量按实测最坏剩余动作核算。
8. 充分演练并冻结算法后，再由队伍安排Q3和Q4各三次正式测试，保存案例编码、清除数、平均定位清除时间、现实时间和原名加密日志。有限正式机会不用于随意试错；本轮未消耗这些机会，结果表不得填入论文原实验数字。

跨小问衔接：
- 四问共用几何和动作账本：Q1输出可行区域与安全清除判据，Q2改善观测位置，Q3加入完整发现与逐频道调度，Q4再加入未知发射朝向的可见性逻辑。
- 每频道至多一个源，频道已解决身份关联；多机同频分离、目标运动预测、相机标定和无人机位姿误差都不是本题默认需要的模块。
- 机器狗可走出目标圆，这对Q4边缘朝外源的多侧覆盖很关键；源位置范围不能被误当作机器人行动边界。
- near受信号覆盖角约束，光学清除只受20米距离约束；已确认源的清除失败可以提供独立于射频朝向的负距离证据。
- 原地重复同频道测向不产生独立角误差样本；任何均匀、高斯或其他误差分布必须标为附加假设，不得替代题面的固定有界条件。
- 文献06的IEB只利用信号有无，不使用RSS；原文把AoA等额外信息放在进一步扩展中，不能把本文说成已经用方位融合实现。文献05则确有无线电方位估计与规划，其天线标定或RSSI硬件引导部分不能直接调用题面不存在的功率值。
- 文献12的正式期刊年份为2018，2017对应在线/作者稿时期；本地保留同工作作者稿。正文含未知目标数量和纯方位模型，单Sphero实验的方位由上方视觉位置生成，不能称为射频硬件实测。文献09按当前确认的2019预印本版本引用，不冒称已正式期刊发表。
- Welzl文献01按1991年引用；负证据文献13的期刊卷期为2007年、在线发表为2005年。书目卷期年与online年已区分。
- 76条查询和508条候选均已完成审阅；初选38篇后按用户要求去除输入失配、泛相关和重复功能，形成最终13篇。没有为满足数量而保留弱条目，也没有因年代旧或暂未取得PDF而直接剔除。
- 检索服务恢复后已完成补检；Unpaywall因缺少必需的联系邮箱未使用，不能据此判断某论文不存在开放版本。原文取得情况与来源见下载名录；下载、身份验证和数学内容校对是不同判断。
- 所有Markdown均为文字阅读辅助。原生PDF转换也可能漏掉整块独立公式或交错双栏顺序，OCR还会误认变量和索引；公式、伪代码、表格与图示须查PDF，不能把可读文本视为完美转写或直接用作算法输入。
- 最终保留文献中，01 Welzl和03 JCST半平面算法采用逐页英语OCR并做了有限人工校订。Welzl在PDF第3页修正三处空集及概率界≤3/n；JCST在PDF第1、3页各修正一个半平面定义的≤。原OCR保留，校订稿仍有未全面校对的希腊字母、常数、集合变量、顶点下标和伪代码条件，必须对照PDF。
- 文献04 Chalmers的PDF第3至4页式(3)-(19)已做逐式核对补录，原PDF式(11)-(12)负号位置异常已明确保留并提示，不擅自把推测改写成论文原式。实现者仍需从观测几何独立验证不等式方向；其他公式和双栏阅读顺序也须查原页。
- 文献05、08、12的实体实验分别涉及不同平台和传感方式；文献06的复杂环境仿真也不是本题案例。引用时分开题面事实、论文方法、独立推导、自设仿真和官方结果。
- 源总数的演练反馈、平均清除时间的分母以及正式日志要求应按附件执行。只有成功清除数可由本方过程记录确认；不能从短暂无信号推算正式案例隐藏总数。
- 工作题面PDF来自用户Markdown而非官方原始PDF；后续取得官方原件或澄清时，应重新核对角度舍入、边界、动作与时限。
- 文献11已核读印刷页306–309：它反驳的是第I节复述的DIAMCON算法，不能泛化成所有线性直径算法均错误。其意义在于区分邻接距离的局部停止条件与全局最大点对，并用反例和穷举核验几何实现。第III节给出的线性方法路线依赖其引用文献中的凸包与直径算法，不是本文新给出的完整实现。
- 文献11原始PDF共4页，首页与末页夹有相邻文章。校订Markdown只保留本篇题名、摘要、正文、附录、图题和8条参考文献；原PDF未裁切。图1–5的几何图形请对照原页。末页的Snyder与Tang回应及后续回溯算法论文属于邻文，不计入本篇全文。

## 七、优先阅读顺序

### 1. An Optimal Online Algorithm for Half Plane Intersection

- 论文号：`openalex:W3140847327`；总相关度排名：3；主小问：Q1。
- 优先原因：文献03：先建立Q1输入到可行多边形的直接算法模块，后续各问的正观测都要重复这一更新。
- 重点获取：先读PDF第2页关于直线左右侧、顶点序和REORDER的内容，再读第3页3.1 Main Idea与后续在线更新；提取如何插入新半平面。；独立核对空集、无界、共线和重复边的适用条件。OCR仅校正第1、3页两处≤，集合变量、下标和定理条件必须对照PDF。

### 2. Characterizing the Worst-Case Position Error in Bearing-Only Target Localization

- 论文号：`openalex:W228566074`；总相关度排名：4；主小问：Q1。
- 优先原因：文献04：它最直接连接题面的±1°界、可行区域和最坏清除误差，应在尝试任何统计点估计前读。
- 重点获取：读II System Model及III An Upper Bound on a Single Position Error，明确楔形/多面体、极点最远距离和外包椭球分别解决什么问题。；对照PDF第3–4页的式(3)-(19)补录；原式(11)-(12)负号异常保持提示，自己从角度几何核查，不机械抄入程序。；读IV Simulation Results了解误差界紧性的比较方式；该仿真不能作为本题执行结果。

### 3. Sensor placement and selection for bearing sensors with bounded uncertainty

- 论文号：`doi:10.1109/icra.2013.6630920`；总相关度排名：7；主小问：Q2。
- 优先原因：文献07：用明确的有界噪声和最坏区域指标为Q2选点评价提供依据，避免只优化中心线交点。
- 重点获取：先读Adversarial Formulation of Uncertainty与Objective两节，区分面积、直径和最坏目标位置。；再读IV Lower Bounds for Optimal Placement、V Performance of the Triangular Grid；只提取结构性质，不直接沿用方形多传感器网格数目。

### 4. Solving geometric problems with the rotating calipers

- 论文号：`openalex:W179323378`；总相关度排名：2；主小问：Q1。
- 优先原因：文献02：它提供旋转卡壳的原始几何思想，服务Q1最大两点距离，与最小覆盖圆承担不同功能。
- 重点获取：先读第1节Introduction中凸多边形直径和旋转支撑线的介绍；结合第3节Maximum Distance Between Two Convex Polygons理解候选对扫描的扩展。；落实单多边形直径实现时使用完整顶点对穷举核对，对平行边、共线和重复顶点单独处理；其他应用不必全部复现。

### 5. Smallest enclosing disks (balls and ellipsoids)

- 论文号：`doi:10.1007/bfb0038202`；总相关度排名：1；主小问：Q1。
- 优先原因：文献01：用于回答直径圆覆盖命题并计算安全清除圆心，直接补上只求区域直径所缺的量。
- 重点获取：先读PDF第2–5页最小圆、minidisk及边界点递归，理解由少量边界支撑点决定圆的原因。；第3页三处空集与概率界≤3/n已有限校订；其余希腊字母、常数和伪代码仍查PDF。期望复杂度与单次最坏复杂度不可混说。

### 6. A Counterexample to a Diameter Algorithm for Convex Polygons

- 论文号：`doi:10.1109/tpami.1982.4767248`；总相关度排名：11；主小问：Q1。
- 优先原因：文献11：把反例检查安排在几何模块完成后，可直接发现看似合理但漏掉最远点对的实现。
- 重点获取：阅读全文第I节的DIAMCON四步算法与第II节lunar polygon反例族，核对图2中算法停在A、B而真正直径由C、D决定的条件。原文给出几何构造而未列数值坐标；自行构造的测试顶点须明确标为独立实例，并用O(k²)穷举验证。；将反例转为穷举与优化算法的对照案例；它提供验证角色，不提供测向噪声或覆盖圆模型。

### 7. Optimization-based Control for Bearing-only Target Search with a Mobile Vehicle

- 论文号：`doi:10.48550/arxiv.1908.00380`；总相关度排名：9；主小问：Q2。
- 优先原因：文献09：先看单车如何权衡定位与接近，再设计Q2的实际第二测点；当前按2019预印本版本引用。
- 重点获取：读II Problem Formulation与定位/控制目标函数、归一化求解部分，再读IV Optimization-Based Controller，把估计—优化—移动循环画清楚。；读VI.C The Role of the Weighting Parameter β，理解权重改变的影响；题面用实际秒成本另行标定。V的无GPS处理和Dubins转弯约束不照搬。

### 8. Online Localization of Radio-Tagged Wildlife with an Autonomous Aerial Robot System

- 论文号：`doi:10.15607/rss.2015.xi.042`；总相关度排名：5；主小问：Q2。
- 优先原因：文献05：它将真实无线电方位不确定性与在线下一观测点联系起来，为Q2/Q3提供应用闭环。
- 重点获取：先读III.A Bearing-only Observation、III.C Bearing-only Likelihood Function及IV.A/B的信念融合和Greedy Information Gain Planner。；再读VI.B静止标签验证，区分概率模型与题面固定角界；天线硬件、RSSI引导和活鸟运动部分不直接作为赛题可用输入。

### 9. Next-Best-Sense: A Multi-Criteria Robotic Exploration Strategy for RFID Tags Discovery

- 论文号：`doi:10.1109/lra.2020.3001539`；总相关度排名：8；主小问：Q3。
- 优先原因：文献08：在局部定位之后阅读，可把下一测点的价值与检测和移动耗时统一起来，直接服务Q3动作调度。
- 重点获取：读III Problem Formulation，定位Candidate Pose Selection及Information Integration的候选效用，再对照Parameters and Evaluation Metrics、仿真和实机实验。；IV Sensor Model的Friis/功率模型用于理解迁移边界；题面不提供RFID功率或电池观测，保留多成本组织方式并按真实秒数重写。

### 10. Localization of Radio Signal Sources for Situational Awareness Enhancement

- 论文号：`doi:10.3390/s25237401`；总相关度排名：10；主小问：Q4。
- 优先原因：文献10：先用无线电正负检测的具体实例理解集合更新，再抽象到Q4未知半平面条件。
- 重点获取：读1.2 Problem Definition和2 Proposed Solution，区分正检测交集、负检测排除和两者合并所依赖的覆盖假设。；读3.1 Assumptions and Scenario后再看实验，标出环境数据和多节点条件；在本题重写背向no_signal的析取，不能直接删除邻域。

### 11. On exploiting ‘negative’ sensor evidence for target tracking and sensor data fusion

- 论文号：`doi:10.1016/j.inffus.2005.09.002`；总相关度排名：13；主小问：Q4。
- 优先原因：文献13：为Q4提供负证据的理论解释，说明只有本来应该检测到时，缺失观测才可排除候选。
- 重点获取：先定位1.1 The Notion of Negative Evidence与1.3 Negative Evidence and Bayes Formalism，提取检测能力对状态更新的作用；本轮正式语义依据仍以已核公开摘要和记录为准。；按需看3.2 Search by Exploiting Negative Evidence及第5节负证据与干扰；雷达波束、GMTI检测模型不能当成本题未知发射半平面。

### 12. An Information-Motivated Exploration Agent to Locate Stationary Persons with Wireless Transmitters in Unknown Environments

- 论文号：`doi:10.3390/s21227695`；总相关度排名：6；主小问：Q3。
- 优先原因：文献06：用于补足数量未知时的持续探索，文中只用二值信号存在性，适合与本题已有频道和方位信息比较。
- 重点获取：先读3 System Model，尤其PDF第7页仅假定信号出现/缺失的说明；再读4.1 Search/Discovery Phase、4.3 Model Update Function、4.4 Action Function。；读5 Baseline Algorithms及8 Discussion；PDF第21页明确IEB不使用信号强度。其未来AoA扩展不能当作已验证方法，仿真倍数不迁移为本题成绩。

### 13. Real-Time Area Coverage and Target Localization Using Receding-Horizon Ergodic Exploration

- 论文号：`doi:10.1109/tro.2017.2766265`；总相关度排名：12；主小问：Q3。
- 优先原因：文献12：最后阅读较复杂的全局调度替代：它确有未知目标数与单机器人方位实验，可拓展路线B而不取代路线A。
- 重点获取：先读III Ergodicity Metric，再读V Expected Information Density与Limited Sensor Range，理解访问分布和搜索/定位需求如何连接。；读VII Experimental Results：单Sphero、视觉位置生成bearing，原PDF第13–14页给出实验装置与试验，不是RF硬件测向实测。；对照稳定性和VIII Convergence Rate区分渐近指标与有限时间发现；按2018年期刊卷期引用，2017是online/作者稿时期。

## 八、整题 50 篇上限与小问分配

本轮最终保留 13 篇高相关论文；这是整道赛题的总数，不是每个小问各自的数量。

- Q1：权重 3/5，合格 5 篇，最终主归属 5 篇；已覆盖角色 baseline；candidate_model；constraint_basis；interpretation；mechanism；validation；仍缺 无。
- Q2：权重 4/5，合格 3 篇，最终主归属 3 篇；已覆盖角色 baseline；candidate_model；constraint_basis；mechanism；validation；仍缺 parameter；variable。
- Q3：权重 5/5，合格 3 篇，最终主归属 3 篇；已覆盖角色 baseline；candidate_model；data_source；interpretation；mechanism；validation；仍缺 background；constraint_basis。
- Q4：权重 5/5，合格 2 篇，最终主归属 2 篇；已覆盖角色 candidate_model；data_source；interpretation；mechanism；validation；仍缺 baseline；constraint_basis；parameter；variable。

证据等级说明：A=已核验全文；B=有可核验摘要或公开页面；C=仅题名/元数据线索。最终清单只允许 A/B 级，C 级只能留在内部候选审计中。

## 九、证据缺口与风险

- 四问均有方法依据，但Q2和Q4仍缺少可直接采用的参数标定及变量设计证据。论文中出现变量不等于它已为题面提供独立设计依据；候选步长、权重、方向区间、联合状态表示和回退预算需要明确建模并另行验证。
- 严格精简后没有专门承担Q3宏观应用背景的综述，保留材料主要支持直接算法、基线和实验。题面本身足以说明当前任务；若写作要求更广背景，可有针对性补证据，不能把方法论文自动当作完整领域综述。
- 没有现成文献同时给出未知源数、唯一频道、隐藏1000至1500米半径、任意180°发射方向和有限时间全清除结论。Q4发现完整性依赖本文独立的多侧覆盖证明与频道账本，文献10/13仅支持负观测机制。
- 7点、81点、228点构造已有连续几何推导，但尚无程序实现、接口吞吐或现实20分钟内全部执行的实测证据。有限且必覆盖不能被写成已经在时限内完成全部清除。
- 01与03只做了列明符号的有限OCR校订；其他数学仍需查PDF。04虽补录式(3)-(19)，原式(11)-(12)异常没有被擅自修正。所有原生转换也可能有公式遗漏、双栏交错或表图损失，不能将Markdown视为完整数学源码。
- 文献09的当前确认版本是预印本，个别无DOI记录依据题名、作者、机构和PDF核对；不得因取得PDF就把摘要级或局部阅读升级为全篇复现。具体全文取得状态以名录为准。
- 没有本题公开源位置数据集、离线实验结果、模拟器响应时间、演练清除比例、正式成绩或加密测试日志。外部论文代码和实验只能提供验证范式，不能充当本题数据或实测结论。
- 用户Markdown与官方原始题面的一致性尚不能由派生PDF证明；示向度两位小数舍入是否已包含在±1°中，以及以后官方澄清引入的变化，都需要依据权威材料核对。检索次数也不表示已穷尽所有相关研究。
- 文献11定义DISK时用≤、LUNE时用<，随后称LUNE为DISK的superset；严格按该符号，端点边界存在不一致。校订稿忠实保留原式并注记，不能默改论文，也不能直接将开闭边界照搬为本题有界误差约束。其图2未提供数值坐标，构造反例测试集仍需独立实现和核验。
