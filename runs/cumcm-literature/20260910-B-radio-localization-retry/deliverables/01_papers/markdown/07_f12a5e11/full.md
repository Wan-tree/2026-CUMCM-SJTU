# **Sensor Placement and Selection for Bearing Sensors with Bounded Uncertainty**

Pratap Tokekar and Volkan Isler

**_Abstract_ — We study the problem of placing bearing sensors so as to estimate the location of a target in a square environment. We consider sensors with unknown but bounded noise: the true location of the target is guaranteed to be in a** 2α **-wedge around the measurement, where** α **is the maximum noise. The quality of the placement is given by the area or diameter of the intersection of measurements from all sensors in the worst-case (i.e. regardless of the target’s location). We study the bi-criteria optimization problem of placing a small number of sensors while guaranteeing a worst-case bound on the uncertainty. Our main result is a constant-factor approximation: We show that in general when** α ≤ <u>π4</u><sup>**,atmost**9n∗</sup> **sensors placed on a triangular grid has diameter and area uncertainty of at most** 5.88UD<sup>∗</sup><sup>**and**7.76U</sup> A<sup>∗</sup><sup>**respectively,**</sup> **where** n<sup>∗</sup> , UD<sup>∗</sup><sup>**and**U</sup> A<sup>∗</sup><sup>**are the number of sensors, diameter**</sup> **and area uncertainty of an optimal algorithm. In obtaining these results, we present some structural properties which may be of independent interest. We also show that in the triangular grid placement, only a constant number of sensors need to be activated to achieve the desired uncertainty, a property that can be used for designing energy/bandwidth efficient sensor selection schemes.**

## I. INTRODUCTION

Sensor placement for target localization is a fundamental problem in robotics and sensor networks. A good placement scheme can improve the performance of sensor networks in applications such as intruder detection in surveillance, robot navigation using exteroceptive measurements, and providing location information to mobile devices for location-aware computing – a technology identified as key for the advancement of robotics [3].

Most sensors employed for localization have a strong structure associated with their sensing model. This structure plays a critical role in how information from multiple sensors can be combined. In this paper, we study the sensor placement problem for bearing sensors which are commonly used in robotic and networked sensor systems: monocular cameras, microphone/acoustic arrays, directional radio antennas, passive infrared receivers, etc., all measure bearing towards a target. We consider

The authors are with the Department of Computer Science and Engineering, University of Minnesota, Minneapolis, MN, USA. { `tokekar,isler` } `@cs.umn.edu`

sensors measuring bearing corrupted by unknown but bounded noise. Bounded noise models provide a useful alternative to probabilistic models especially when a precise device model is not available (perhaps due to the difficulty of calibration or changing device parameters). Such models have long been used for state estimation [2] and for sensor fusion in robotics applications [7].

As an example, consider an application where sensors are deployed to be used as beacons for localizing a navigating robot (Figure 1). At each time instant, the robot can query the sensor network for their bearing measurements towards the robot. In the bounded uncertainty model, the true bearing to the robot is guaranteed to lie in a 2D wedge which is centered at the measured bearing and has an apex angle equal to the maximum sensing noise. Measurements from multiple sensors are combined by intersecting the corresponding wedges. The uncertainty in the robot’s estimate is usually taken to be the diameter or area of the intersection. We seek worstcase quality guarantees for our estimate: Given the true location of the robot, imagine an adversary choosing the noise values for sensors. The true location can be anywhere in the intersection and we would like this set to be “small” no matter where the robot is.


Fig. 1: Here, the area of intersection for a square grid<sup>1</sup> (middle) and random placement (right), for the true robot location (marked by triangle), is 1.32 and 3.27 times that of the triangular placement (left). In this paper, we derive the relationship between the triangular grid parameters and worst-case uncertainty, and show that the number of sensors required are near optimal.

We consider a simple workspace for the problem: The target can lie anywhere within a square without any obstacles or visibility constraints. Even in this basic setting, devising a sensor placement scheme is tricky. It

is intuitively clear that the optimal placement should be some kind of a uniform grid. However it is not clear if the grid should be square, triangular or some other shape. Further, optimizing parameters of the grid (e.g. resolution) is not straightforward because as illustrated in Figure 1, the estimate is obtained by combining measurements from _all_ sensors. This makes it difficult to express its area or diameter in closed-form in order to optimize grid parameters. While there have been attempts to find the optimal solution [14], the problem of optimal placement for bearing sensors remains open.

In this paper, we make progress towards solving this fundamental problem. We focus on placement on a triangular grid and derive the relationship between uncertainty and grid resolution. We prove that the number of sensors required to achieve a desired uncertainty is only a constant times that of an optimal algorithm. Furthermore for a triangular grid, only a constant number of sensors can be queried to obtain performance comparable to querying _all_ sensors. This implies for our motivating example, the robot may query only a fixed number of nearby sensors to localize itself without losing much estimation quality.

The rest of the paper is organized as follows: We begin by presenting the related work in Section II. We describe the sensing model and formalize the problem in Section III. The analysis for lower bounds for an optimal placement, and upper bounds for a triangular grid placement is presented in Sections IV and V. Complete proofs for the analysis are presented in the accompanying technical report [13]. We conclude with a discussion of our results in Section VI.

## II. RELATED WORK

The problem of optimizing the placement of sensor nodes has received significant attention from the sensor networks community [15]. A large amount of research has focused on self-localization of networks, for example in the case of mobile, reconfigurable sensor networks [8] and for stationary sensor networks with reference anchor nodes [1]. In our present work, we assume that the locations of the sensors themselves are accurately known and focus on the complementary problem of placing sensors so as to localize targets.

For bearing sensors, the uncertainty in target’s estimate depends on the relative position of the sensors and the target. Motivated by this, Efrat et al. [5] studied the problem of minimizing the number of sensors to be placed in a polygon, such that each point in the polygon

> 1We randomly place additional sensors to the square grid, so that it has the same number of sensors as the triangular grid.

is visible from at least two sensors and their relative angle lies within a desired interval. They presented a log factor approximation, up to a fine discretization.

In addition to the relative angles, the uncertainty is also affected by the distance between the sensors and the target. Geometric Dilution of Precision (GDOP) is one measure relating the uncertainty with distance and relative angles. Tekdas and Isler [12] presented a placement scheme which guarantees that for any target location there are always two sensors whose GDOP is a constant factor of the GDOP achieved by any two sensors from an optimal placement. We do not restrict the estimator to use only two sensors, instead, allow combining all measurements. Ercan et al. [6] studied the problem of placing horizontal scan-line cameras along the boundary of a circular room to minimize leastsquares localization error for a target with a given prior. Their placement result shows that a uniform placement along the boundary is optimal. We allow sensors to be placed anywhere within a square workspace, without assuming any prior for the target’s location.

Isler and Magdon-Ismail [9] considered the problem of selecting a small subset of sensors from a given placement; each sensor’s output is a convex subset of the plane. They proved that irrespective of the total number of sensors, there is always a subset of four measurements that can be selected, which when combined yield an intersection area at most twice of that obtained by intersecting all measurements. In their problem, the placement of the sensors and the actual sensor measurements are already given. For the same placement of sensors, this subset would change if the measurement changes. This poses an interesting question whether there is some placement of sensors for which the same subset can be used to approximate the uncertainty region for different (but perhaps “nearby”) measurements. In this paper, we present a result in this direction for bearing measurements with bounded noise.

Bounded uncertainty models have previously been used in robotics problems. Detweiler et al. [4] and Spletzer and Taylor [11] studied the problem of selflocalization in passive beacon fields and robot networks respectively, using sensors yielding bounded uncertainty measurements. Song and O’Kane [10] studied the problem of maintaining approximation for robot’s possible locations obtained by intersecting pre-images from sensors yielding measurements with bounded noise. Set membership estimation [2] is an estimator designed for sensors yielding unknown but bounded noise, which has been applied for robot localization using bearing measurements [7]. We describe our bounded noise sensing

2

and uncertainty model in the next section.

III. PROBLEM FORMULATION

In this section, we first describe the notation, define the sensing and estimation models, and use them to formulate the problem studied in this paper.

_A. Notation and Sensing Model_


<!-- Start of picture text -->
si 2 x<br><!-- End of picture text -->

Fig. 2: The actual measurement θi<sup>mlies anywhere between θ</sup> i<sup>t±</sup> α. θi<sup>tisthetruebearing.Thewedgeforagivenmeasurement</sup> is guaranteed to contain the true target location x.

The workspace A is a d × d square. The target’s true location x can be anywhere within A. Consider a sensor placement S = {s1, . . . , sn} where each si ∈A denotes the sensor location. Each sensor measures the bearing towards the target as θi<sup>m= θ</sup> i<sup>t+ ni,whereθ</sup> i<sup>t∈[0, 2π)</sup> is the true bearing (Figure 2). ni ∈ [−α, +α] is the bounded sensor noise. α is the bound on the absolute noise in the sensor. The pre-image of a measurement θi<sup>m</sup> is a 2D wedge (denoted by W (si, θi<sup>m))asshownin</sup> Figure 2. This wedge is not the same as a fixed fieldof-view sensor; for the same target location, the sensor can receive any sensing wedge of angular width 2α so long as it contains the true target location.

The target estimate obtained by combining a set of measurements θ<sup>m</sup> = [θ1<sup>m, . . . , θ</sup> n<sup>m]Tfromnsensors,</sup> is defined as the intersection of the n sensing wedges W (si, θi<sup>m).Thatis,Pˆ(S, θm) ≜�n</sup> i=1<sup>W(si, θ</sup> i<sup>m).Here</sup> Pˆ is a convex polygonal region which can possibly be unbounded.

## _B. Adversarial Formulation of Uncertainty_

The size of P<sup>ˆ</sup> depends on the actual measurements. Figure 3 shows two instances where the size of P<sup>ˆ</sup> differs significantly for different measurements obtained from the same placement of sensors. The actual measurements obtained by the sensors cannot be controlled by the user. However, we will show that by carefully placing the sensors one can guarantee there always exists a good set of valid measurements.

We model the objective using an adversarial process: Given a placement of sensors, an adversary selects a target location within the square and a corresponding


<!-- Start of picture text -->
s3 s4<br>s2<br>s1<br><!-- End of picture text -->

Fig. 3: Two estimates for the same sensors and target location, but different measurements resulting in different uncertainty. We use worst-case intersection as the uncertainty measure.

set of measurements to maximize the uncertainty in the target estimate. We use two measures (area and diameter<sup>2</sup> of P<sup>ˆ</sup> ) to define the uncertainty. The diameter uncertainty of a placement S is defined as:


where θ(x) is the set of valid measurements that can be obtained from S for a target location x. The area uncertainty can be similarly defined.

## _C. Objective_

Broadly, there are two factors that affect the worstcase uncertainty: (i) the number of sensors, and (ii) the location of placed sensors. In this work, we take the approach that the user specifies a desired uncertainty and the objective is to minimize the number of sensors and find the corresponding placement to guarantee that the worst-case uncertainty is below the user-specified value. In particular, we address the following problem:

_Find the minimum number of sensors required and the corresponding placement to achieve a desired diameter uncertainty_ UD<sup>∗</sup><sup>_(orareauncertainty_U ∗</sup> A<sup>_)._</sup>

Our main result shows that by placing sensors on a triangular grid-like placement, 9 times as many sensors as an optimal algorithm are sufficient to guarantee 5.88 times the desired diameter uncertainty (respectively, 7.76 times the area uncertainty) when the maximum sensing noise is less than<sup><u>π</u></sup> 4<sup>.</sup>

_Theorem 1:_ Let the maximum absolute noise for bearing sensors be 0 < α ≤ <u>π4</u><sup>.Letthedesired</sup> diameter uncertainty for a d × d square environment be UD<sup>∗</sup> < 7 sind α<sup>(respectively,areauncertaintybe</sup> <u>π sin</u><sup>2</sup> <u>α</u> UA<sup>∗<</sup> 196 d<sup>2</sup> ). If an optimal placement algorithm achieves UD<sup>∗(respectively,U ∗</sup> A<sup>)withn∗sensors,thena</sup> triangular grid-like placement achieves at most 5.88UD<sup>∗</sup>

> 2The diameter of a polygon is the length of the largest segment contained completely within the polygon.

3

(respectively, at most 7.76UA<sup>∗) with at most 9n∗sensors.</sup>

The analysis for Theorem 1 is based on covering a d × d square with equilateral triangles of sensors. When the desired uncertainty is higher than the restriction in Theorem 1 and comparable to the size of A, an optimal placement may use very few sensors. Nevertheless, even for that case the total number of sensors for the grid-like placement is bounded (given by Lemma 6).

In the following sections, we analyze the number of sensors required for an optimal algorithm and for a triangular grid-like placement. In this paper, we state the key lemmas and sketch their proofs. The full proofs are included in the accompanying technical report [13].

## IV. LOWER BOUNDS FOR OPTIMAL PLACEMENT

In this section, we first present lower bounds on the uncertainty achieved by any placement of sensors in the plane. We apply this to bound the number of sensors placed within A by an optimal algorithm.

First consider the case when the maximum sensing noise α ≥<sup><u>π</u></sup> 2<sup>,i.e.,thesensingwedgesareatleasthalf-</sup> planes. We show that the adversary can always choose a valid measurement set for any placement, such that the sensing wedges have an unbounded intersection. _Lemma 1:_ For any placement S of n bearing sensors with maximum absolute noise α ≥ <u>π2</u><sup>,thereexistsa</sup> measurement set θ<sup>m</sup> such that the intersection of the wedges (<sup>�n</sup> i=1<sup>W(si, θ</sup> i<sup>m))isunbounded.</sup>

Lemma 1 implies that when α ≥<sup><u>π</u></sup> 2<sup>theuncertainty</sup> = can be as large as A, i.e., UA(S) Θ(d<sup>2</sup> ) and UD(S) = Θ(d) for any placement of sensors, including the optimal. The proof is based on constructing a simple instance when α =<sup><u>π</u></sup> 2<sup>,i.e.,thesensingwedgesarehalf-</sup> planes. We create a measurement set where the lines corresponding to all half-planes pass through the target location. We assign directions to all half-planes to ensure that their intersection is unbounded.

Lemma 1 is not surprising, since α ≥<sup><u>π</u></sup> 2<sup>corresponds</sup> to very high noise. In practice, bearing sensors are much more accurate. For the rest of the paper, we only focus on the case when the maximum sensing noise α <<sup><u>π</u></sup> 2<sup>.</sup>

In the following, we will lower bound the uncertainty for any placement parametrized by the distance of the target to the closest sensor. Recall from Equation 1, the uncertainty is defined as the max over all possible target locations, and all valid measurements. Hence, for a lower bound, it is sufficient to consider a particular target location and valid measurement set, as given next.

_Lemma 2:_ If there exists a circle C with radius r which doesn’t contain any sensor from a placement

S of n bearing sensors, then the diameter uncertainty is bounded as UD(S) ≥ 2r sin α (respectively, UA(S) ≥ πr<sup>2</sup> sin<sup>2</sup> α).

To prove Lemma 2, we show that when the target lies at the center of C and each sensor receives a measurement equal to the true bearing, a circle of radius r sin α centered at the target lies completely within the intersection of all sensing wedges. This instance gives a lower bound for the worst-case uncertainty.

When a desired uncertainty is given, we can apply Lemma 2 to find the radius of the largest such circle lying in the workspace A and not containing any sensor.

_Corollary 1:_ Let S<sup>∗</sup> be an optimal placement achieving a desired diameter uncertainty UD<sup>∗(respectively, area</sup> uncertainty UA<sup>∗) in a square workspace of side d. If r∗is</sup> the radius of the largest circle lying completely within A and not containing any sensor in its interior, then r<sup>∗</sup> ≤ 2 sinUD<sup>∗</sup> α<sup>(respectively,r∗≤</sup> � UπA<sup>∗</sup> sin1 α<sup>).</sup>

Corollary 1 implies an upper bound on how far each point in A can be from any sensor or the boundary of A. This allows us to bound the number of sensors required for an optimal algorithm as a function of r<sup>∗</sup> . Corollary 2 states that Ω(<sup><u>d</u></sup> r<sup>22)sensorsareneededto</sup> guarantee coverage of a d × d area.

_Corollary 2:_ Let r<sup>∗</sup> be the radius of the largest circle within a square of side d, not containing any sensor from an optimal placement in its interior. If the desired diameter uncertainty is UD<sup>∗</sup> < d sin α (respectively, UA<sup>∗<d2</sup><sup><u>π sin</u></sup> 4<sup>2 α</sup> ) then the number of sensors for an optimal algorithm n<sup>∗</sup> ≥<sup><u>(d−</u></sup> πr<sup>2∗r2∗)2</sup> .

When d ≤ 2r<sup>∗</sup> , the desired uncertainty is comparable to A, and the optimal algorithm would place very few sensors, yielding a trivial lower bound. The bound on the uncertainty implies that d > 2r<sup>∗</sup> is an interesting case: If d > 2r<sup>∗</sup> , then there is a smaller square within A where all points are more than r<sup>∗</sup> away from the boundary and hence require at least one sensor within r<sup>∗</sup> . We can show that the set of circles of radii r<sup>∗</sup> drawn about each sensor in the optimal placement, should form a cover of this smaller square, yielding the bound.

## V. PERFORMANCE OF THE TRIANGULAR GRID

Next, we analyze the number of sensors required and the uncertainty for a triangular grid-like placement. While for lower bounds it sufficed to consider specific instances, upper bounds require considering all possible target locations and sets of measurements.

## _A. Uncertainty with Triangular Grid_

Before the main analysis, first consider two special configurations of sensors: (i) three sensors placed on

4

the vertices of an equilateral triangle △s1s2s3 with side r, when 0 < α < <u>π6</u><sup>,and(ii)sixsensorsplacedon</sup> the vertices of a regular hexagon when <u>π6</u> ≤ α ≤ <u>π4</u><sup>.Forcase(i),thetargetmaylieanywherewithin</sup> △s1s2s3 (Figure 4(a)). We further divide the analysis into intervals based on α, given next.

_Lemma 3:_ Let △s1s2s3 be an equilateral triangle of side r with a bearing sensor placed at each vertex. If the target lies within △s1s2s3 and S = {s1, s2, s3} then


and,


The proof partitions the triangle into three regions, and assigns sensors for each region such that _any_ valid set of measurements results in bounded intersection. The sensing wedges corresponding to each partition are approximated to bound their intersection.

When α ≥<sup><u>π</u></sup> 6<sup>,thesensingwedgesbecometoolarge</sup> to result in bounded intersection with just three sensors. Instead we use six sensors, placed on a regular hexagon with center o and side r, to bound their intersection. The target can lie anywhere within a circle of radius <u>r</u> ~~√~~ 3<sup>centeredato.Wefindanupperboundtothe</sup> uncertainty, by finding the intersection of the union of all sensing wedges for each sensor, corresponding to all target locations within the circle.

_Lemma 4:_ Let s1 . . . s6 be a regular hexagon of side r and center o with a bearing sensor placed at each vertex, and maximum absolute noise<sup><u>π</u></sup> 6<sup>≤α≤</sup><sup><u>π</u></sup> 4<sup>.Ifthetarget</sup> lies inside a circle of radius ~~√~~ <u>r3</u><sup>centeredatothen,</sup>

UD({s1, . . . , s6}) ≤ r �sin<sup>2</sup> α + 3.76 sin α + 1.232�

and, UA({s1, . . . , s6}) ≤ 1.5rUD({s1, . . . , s6}.

Lemma 4 bounds the intersection when the sensing wedges are at most a quadrant (α ≤<sup><u>π</u></sup> 4<sup>),andthetarget</sup> lies within a circle of radius ~~√~~ <u>r3</u><sup>.Lemma1showsthat</sup> when sensing wedges are at least a half-plane (α ≥<sup><u>π</u></sup> 2<sup>),</sup> the resulting intersection can be unbounded in the worstcase. We can extend the result in Lemma 4 for α =<sup><u>π</u></sup> 2<sup>−ǫ</sup> with 0 < ǫ, to bound the number of sensors placed on a triangular grid, sufficient to guarantee that the intersection of all wedges is bounded.

_Lemma 5:_ Let the maximum absolute sensing noise be α =<sup><u>π</u></sup> <u>1</u> + <u>π</u> 2<sup>−ǫwith0<ǫ.Ifsin−1 �</sup> ~~√~~ 3k � 6(k−1)<sup><</sup>


<!-- Start of picture text -->
s1 s2<br>r<br>s1 r e<br>a<br>s6 s3<br>s3 r s2<br>s5 s4<br>(a) (b)<br><!-- End of picture text -->

Fig. 4: (a) Based on α, we upper bound the uncertainty when the target lies within an equilateral triangle or a circle contained within a regular hexagon of sensors. (b) We pad the three regions with additional sensors to ensure any point in A is enclosed by an equilateral triangle of sensors.

2ǫ then O(k<sup>2</sup> ) sensors placed on a triangular grid are sufficient for bounded intersection of sensing wedges when the target lies within a circle of radius ~~√~~ <u>r3</u><sup>.</sup>

## _B. Number of Sensors with Triangular Grid_

Lemma 3 gives an upper bound on the uncertainty for a placement of sensors in A, if there exists an equilateral triangle of sensors enclosing any point in A. Since the sensors cannot be placed outside of A, regions near the boundary of A may not have an enclosing equilateral triangle if sensors are placed only on a triangular grid. The three regions where this occurs are marked A1, A2, A3 in Figure 4(b). We place additional sensors within these regions to ensure that any point in A is enclosed by an equilateral triangle of sensors. Lemma 6 states that O(<sup><u>d</u></sup> r<sup>22)sensorsaresufficientto</sup> cover a square of area d × d.

_Lemma 6 (Upper Bound on Number of Sensors):_ If wr = ⌊d/r⌋+1,, wc = �d/√3r�+1, br = �(d − 2<sup><u>r</u>)/r</sup> �, bc = d− <u>√23r</u> + 1 are the number of sensors in odd ~~√~~ 3r � � and even rows and columns, respectively of a triangular grid with side r in a square of side d, then wrwc + brbc + 3(2wr + br) + 8 sensors are sufficient to cover the square with equilateral triangles of side r. The lower and upper bounds obtained can be applied to get the main result of this paper: Recall from Corollary 1, that an optimal algorithm has to place a sensor within distance r<sup>∗</sup> ≤ 2 sinUD<sup>∗</sup> α<sup>(equivalently,</sup> r<sup>∗</sup> ≤ � UπA<sup>∗</sup> sin1 α<sup>)ofeverypointAtoensurethedesired</sup> uncertainty. For the triangular grid placement, set the grid length as r = 2 sinUD<sup>∗</sup> α<sup>(respectively,r=</sup> � UπA<sup>∗</sup> sin1 α<sup>).</sup> Hence, r<sup>∗</sup> ≤ r. Corollary 2 gives a lower bound on the number of sensors required for an optimal algorithm in terms of r<sup>∗</sup> , and Lemma 6 gives an upper bound for the grid-like placement in terms of r. Lemma 3 and Lemma 4 bound the uncertainty of the grid-like

5

placement in terms of r. Using r<sup>∗</sup> ≤ r and substituting the value of r, the result in Theorem 1 can be obtained.

The upper bounds from Lemma 3 and Lemma 4 reveal that only a small number of sensors in our placement suffice to achieve an uncertainty comparable to that obtained by combining all measurements. This is useful when there is prior knowledge about the target location (e.g. a subset of A) and only those sensors corresponding to the enclosing triangle or hexagon need be queried for their measurements.

_Corollary 3:_ Given a target location x within a square and desired diameter uncertainty UD<sup>∗(respectively,area</sup> uncertainty UA<sup>∗),ifsensorsareplacedonatriangular</sup> grid with side r = 2 sinUD<sup>∗</sup> α<sup>(respectively,r=</sup> <u>�</u> UπA<sup>∗</sup> sin1 α<sup>),</sup> three sensors are sufficient when 0 < α <<sup><u>π</u></sup> 6<sup>andsix</sup> sensors are sufficient when<sup><u>π</u></sup> 6<sup>≤α ≤</sup><sup><u>π</u></sup> 4<sup>toensurediam-</sup> eter uncertainty at most 5.88UD<sup>∗(respectively,7.76U ∗</sup> A<sup>).</sup>

Corollary 3 provides a sensor selection method which may be useful in sensor network applications with energy or bandwidth constraints that require activating only a small number of sensors.

## VI. CONCLUDING REMARKS

In this paper, we studied a placement problem for bearing sensors. We used a bounded uncertainty formulation which allowed us to represent each measurement as a wedge containing the target’s location. The quality of the estimated target location was quantified by the diameter or the area of the intersection of wedges. In this setting, a fundamental question that arises is: What is the minimum number and placement of sensors that guarantees that no matter where the target is, or what the actual measurements are, the uncertainty in the estimate is below a desired level?

This basic question turned out to be surprisingly hard due to the fact that the quality of the estimation depends on the locations of all sensors as well as the actual measurements. Our results provided insights about the structure of this problem and yielded a placement scheme with constant-factor approximation guarantees. In particular, we showed that unless the sensor noise is too large, a placement of sensors on a triangular grid yields a good performance. Further, (excluding some extreme cases) we showed that for the triangular grid placement, if a rough estimate of the target location is available, one can obtain a good estimate by querying only a fixed number of sensors. This latter sensor selection scheme is particularly appealing for resource constrained sensor-network applications.

Can this result be improved, perhaps by showing that the triangular placement is optimal? This is a

question we pursue in our future work. Future work also includes addressing sensing limitations such as visibility constraints and placement in complex environments.

## ACKNOWLEDGEMENT

This material is based upon work supported by the National Science Foundation under Grant Nos. 1111638, 0916209, 0917676, 0936710.

## REFERENCES

- [1] F. Benbadis, K. Obraczka, J. Cort´es, and A. Brandwajn. Exploring landmark placement strategies for topology-based localization in wireless sensor networks. _EURASIP Journal on Advances in Signal Processing_ , 2008:138, 2008.

- [2] D. Bertsekas and I. Rhodes. Recursive state estimation for a set-membership description of uncertainty. _IEEE Transactions on Automatic Control_ , 16(2):117–128, 1971.

- [3] R. D’Andrea. Guest editorial: A revolution in the warehouse: a retrospective on Kiva systems and the grand challenges ahead. _IEEE Transactions on Automation Science and Engineering_ , 9(4):638–639, 2012.

- [4] C. Detweiler, J. Leonard, D. Rus, and S. Teller. Passive mobile robot localization within a fixed beacon field. _Algorithmic Foundation of Robotics VII_ , pages 425–440, 2008.

- [5] A. Efrat, S. Har-Peled, and J. Mitchell. Approximation algorithms for two optimal location problems in sensor networks. In _2nd International Conference on Broadband Networks_ , pages 714–723. IEEE, 2005.

- [6] A. Ercan, D. Yang, A. El Gamal, and L. Guibas. Optimal placement and selection of camera network nodes for target localization. In _International Conference on Distributed Computing in Sensor Systems_ , pages 389–404. Springer, 2006.

- [7] A. Garulli and A. Vicino. Set membership localization of mobile robots via angle measurements. _IEEE Transactions on Robotics and Automation_ , 17(4):450–463, 2001.

- [8] L. Hu and D. Evans. Localization for mobile sensor networks. In _Proceedings of the 10th annual international conference on Mobile computing and networking_ , pages 45–57. ACM, 2004.

- [9] V. Isler and M. Magdon-Ismail. Sensor selection in arbitrary dimensions. _IEEE Transactions on Automation Science and Engineering_ , 5(4):651–660, 2008.

- [10] Y. Song and J. M. O’Kane. Comparison of constrained geometric approximation strategies for planar information states. In _Proceedings of the IEEE International Conference on Robotics and Automation_ , 2012.

- [11] J. Spletzer and C. Taylor. A bounded uncertainty approach to multi-robot localization. In _Proceedings of the IEEE/RSJ International Conference on Intelligent Robots and Systems_ , volume 2, pages 1258–1265, 2003.

- [12] O. Tekdas and V. Isler. Sensor placement for triangulationbased localization. _IEEE Transactions on Automation Science and Engineering_ , 7(3):681–685, 2010.

- [13] P. Tokekar and V. Isler. Sensor placement and selection for bearing sensors with bounded uncertainty. Technical Report 12-006, Department of Computer Science & Engineering, University of Minnesota, February 2012. `http://www. cs.umn.edu/research/technical_reports.php? page=report&report_id=12-006` .

- [14] E. Yfantis, G. Flatman, and J. Behar. Efficiency of kriging estimation for square, triangular, and hexagonal grids. _Mathematical Geology_ , 19(3):183–205, 1987.

- [15] M. Younis and K. Akkaya. Strategies and techniques for node placement in wireless sensor networks: A survey. _Ad Hoc Networks_ , 6(4):621–655, 2008.

6
