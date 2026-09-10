1

# Optimization-based Control for Bearing-only Target Search with a Mobile Vehicle

Zhuo Li, Keyou You, Shiji Song, Anke Xue

**_Abstract_ —This work aims to design an optimization-based controller for a discrete-time Dubins vehicle to approach a target with unknown position as fast as possible by only using bearing measurements. To this end, we propose a bi-objective optimization problem, which jointly considers the performance of estimating the unknown target position and controlling the mobile vehicle to a known position, and then adopt a weighted sum method with normalization to solve it. The controller is given based on the solution of the optimization problem in ties with a least-square estimate of the target position. Moreover, the controller does not need the vehicle’s global position information. Finally, simulation results are included to validate the effectiveness of the proposed controller.**

**_Index Terms_ —target search, controller design, bi-objective optimization, Dubins vehicle, estimation, local.**

## I. INTRODUCTION

**T** ARGET search is a problem of steering single or multiplemobile vehicles to a target with unknown position. It has a broad range of applications, such as search and rescue in disaster response settings [1], planetary and undersea exploration [2], [3], search for lost targets [4], and environmental monitoring [5]. In these scenarios, it is significant and challenging for mobile vehicles to reach target positions as fast as possible, which is the motivation of this work.

If the target position is known, quite a few approaches have been proposed to minimize the searching time, see [6]–[9] and references therein. Clearly, these approaches cannot be directly applied here. To estimate unknown target positions, various sensor measurements have been utilized, such as bearing angles [10], [11], ranges [12], and time difference of arrivals [13], [14]. However, most of existing works only consider either controlling a mobile vehicle to a known target position as fast as possible [6]–[9] or maximizing the estimation performance of sensor measurements [10]–[17]. In this work, they are called the control objective and the estimation objective, respectively, and are both essential for the target search problem. Based on these observations, a naive idea is to separately study these two objectives [18]–[20], i.e., directly control the vehicle to the estimated target position.

Unfortunately, a reliable estimate cannot always be obtained, particularly in the initial stage of the target search

This work was supported by National Key Research and Development Program of China under Grant No.2016YFC0300801, and National Natural Science Foundation of China under Grant No.41576101.

Z. Li, K. You and S. Song are with Department of Automation and BNRist, Tsinghua University, Beijing 100084, China (youky@tsinghua.edu.cn). A. Xue is with the Key Laboratory for IOT and Information Fusion Technology of Zhejiang, Institute of Information and Control, Hangzhou Dianzi University, Hangzhou 310018, China (e-mail: akxue@hdu.edu.cn).

task where sensor measurements are limited. Clearly, it is not necessary to control the vehicle to such an unreliable estimated position. In fact, the controller should depend on the quality of the target position estimate, which is again significantly affected by the controlled trajectory of the mobile vehicle. That is, the control and the estimation objectives should be jointly considered. To achieve it, we propose a bi-objective optimization problem subject to the dynamical constraint of a discrete-time Dubins vehicle, where the first objective is to control the target as fast as possible to the target (assuming it is known) and the second objective is to optimize the estimation performance of the unknown target position.

Usually, the vehicle cannot achieve the control and the estimation objectives simultaneously. Note that the trajectory for the control objective is a line segment from its initial position pointing at the true target, which potentially leads to a poor estimate of the target position [21]. However, the trajectory for the estimation objective significantly deviates from the line segment. Thus, it is essential to balance the two objectives. This work adopts a weighted sum method [22] to transform the bi-objective optimization problem into a composite optimization problem with a weighting parameter representing the relative importance between the two objectives. Although this idea has been widely adopted in [23]–[26], it is still difficult to select an appropriate weighting parameter due to different physical meanings of the objective functions. For example, the objective functions in [26] represent the angle difference and the distance difference, which are also of different magnitudes. To this end, we rewrite the composite objective problem by normalizing the two objective functions and introducing a new weighting parameter. It proves to be much easier to select an appropriate value of the new weighting parameter, since both objective functions are normalized to be dimensionless and between zero and one.

However, the normalization always results in a complicated form of the composite objective function. Furthermore, the discrete-time Dubins vehicle [27] adopted in this work brings a challenging constraint in the composite optimization problem, which is different from the single integrators in [13], [14], [18], [19]. In the literature, evolutionary algorithms are commonly-used, such as the genetic algorithm in [23], pigeon inspired optimization method in [24], and value iterationlike algorithm in [28]. Moreover, the graph-based searching method is thoroughly investigated in [25], [26]. Different from the aforementioned approaches, we attack the complicated optimization problem by decomposing the forward velocity of the vehicle and then transforming the optimization problem into a solvable form. Particularly, an explicit solution can

2

be directly obtained for some weighting parameters with this approach.

Then, the controller for target search can be given in terms of the solution to the optimization problem and the vehicle’s global position information. Since the solution to the optimization problem depends on the unknown target position, the controller cannot be directly implemented. To solve this problem, we design a recursive nonlinear least-square estimate [29] of the target position for the optimization-based controller by utilizing the certainty-equivalence principle. This substantially distinguishes our controller from those in [18]–[20].

In addition, the vehicle’s global position is not always available in GPS-denied environments, although it is used in [13]–[20]. In this work, we further propose a controller without the vehicle’s global position. Observe that the vehicle only aims to reach the target position, for which the relative position information between the vehicle and the target is sufficient. Therefore, we utilize the bearing angles relative to the target in the vehicle’s own coordinate, and derive an optimizationbased controller for the global position system (GPS) -denied target search problem together with the vehicle’s orientation angles from a compass. Similarly, the GPS information is not required in [30], [31] to estimate the target position, whereas they employ a group of vehicles to measure the bearing angles relative to their neighbors and to communicate individual estimates with their neighbors. In particular, the communication graphs have to be connected.

The rest of this paper is organized as follows. In Section II, the target search problem is formulated as a bi-objective optimization problem for a discrete-time Dubins vehicle. In Section III, we adopt the weighted sum method to solve the biobjective optimization problem, which is rewritten by transformation and normalization. The optimization-based controller design is given in Section IV, with a recursive estimator and an optimization solver. Section V considers the target search problem in GPS-denied environments, where the controller is based on the bearing angles in the vehicle’s coordinate. Simulations are conducted in Section VI to illustrate the effectiveness of the proposed controllers. Finally, some conclusion remarks are drawn in Section VII.

## II. PROBLEM FORMULATION

## _A. The target search problem with a mobile vehicle_

Consider the scenario in Fig. 1, where a target is located at an unknown position **p** _T_ = [ _xT , yT_ ]<sup>_′_</sup> _∈_ R<sup>2</sup> and the vehicle’s position is **p** ( _k_ ) = [ _x_ ( _k_ ) _, y_ ( _k_ )]<sup>_′_</sup> _∈_ R<sup>2</sup> at the _k_ -th time step in the global coordinate **Σ** . We first assume that the GPS information **p** ( _k_ ) is available and then remove it in Section V. The vehicle measures a noisy bearing angle _m_ ( _k_ ) from itself to the target, i.e.,


where _φ_ ( _k_ ) = arctan �( _x_ ( _k_ ) _− xT_ ) _/_ ( _y_ ( _k_ ) _− yT_ )� denotes the true azimuth bearing angle, and _e_ ( _k_ ) denotes the measurement noise.


<!-- Start of picture text -->
North<br>Target<br>p T<br>feasible region<br>p c ( k   1)<br> ( k )<br>Σ<br>p ( k )  ( k )<br>vc<br>p e ( k   1)<br><!-- End of picture text -->

Fig. 1. The bearing-only target search problem with a mobile vehicle.

In this work, we adopt the following discrete-time Dubins vehicle [27]


to search the target, where _vc_ is the constant forward velocity, _ω_ ( _k_ ) is the angular velocity to be tuned, _θ_ ( _k_ ) is the orientation, and _h_ is the sampling period. Since the forward velocity _vc_ is finite, the vehicle can only move within a certain region in a sampling period, which is called the feasible region, see Fig. 1. The bearing-only target search problem is to sequentially design the angular velocity _ω_ ( _k_ ) only by the noisy bearing angles, such that the vehicle _approaches_ the _unknown_ target position as fast as possible.

Obviously, if **p** _T_ were known to the vehicle, the optimal angular velocity is the one that drives the vehicle to the closest waypoint to the target within the feasible region, i.e., **p** _c_ ( _k_ + 1), which is called the control objective. Whereas this waypoint is not achievable for **p** _T_ is unknown and needs to be estimated. In light of [10], the optimal next waypoint to optimize the estimation performance for the unknown position **p** _T_ is illustrated as **p** _e_ ( _k_ + 1) in the feasible region, which is called the estimation objective. However, this waypoint even cannot ensure the vehicle to approach the target.

Based on these observations, the optimal angular velocity _ω_<sup>_∗_</sup> ( _k_ ) should simultaneously consider both the estimation and the control objectives. To this end, we formulate the following bi-objective optimization problem


where the objective functions _fe_ ( **p** ( _k_ + 1)) and _fc_ ( **p** ( _k_ + 1)) represent the estimation and the control objectives, respectively. Notice that both objectives depend on the unknown position **p** _T_ and are essential to the target search problem.

3


<!-- Start of picture text -->
Sensor m ( k ) Least-square  Optimization   *( k ) The Dubins<br>estimator solver vehicle<br>Controller<br><!-- End of picture text -->

Fig. 2. The controller architecture for bearing-only target search.

## _B. The controller architecture_

To solve the bearing-only target search problem, we design a controller for the mobile vehicle including a recursive leastsquare estimator and an optimization solver. Fig. 2 shows the proposed controller architecture. Firstly, the online measurement _m_ ( _k_ ) is utilized to estimate the unknown target position by the recursive least-square approach. Then, we solve the biobjective optimization problem (3) in ties with the estimate and obtain the angular velocity _ω_<sup>_∗_</sup> ( _k_ ). The details of the controller design are elaborated in later sections.

III. SOLVING THE BI-OBJECTIVE OPTIMIZATION PROBLEM

To solve the bi-objective optimization problem (3), we adopt the weighted sum method [22] and combine the two objective functions of (3) into the following composite form


where the weighting parameter _α >_ 0 plays an important role in balancing the two objectives, but lacks physical meaning.

In this section, we first describe the concrete expressions of the two objective functions _fe_ ( **p** ( _k_ + 1)) and _fc_ ( **p** ( _k_ + 1)), and then solve the optimization problem.

## _A. The estimation and the control objective functions_

Assume the measurement noise _e_ ( _k_ ) in (1) is white Gaussian noise with zero mean and _σ_<sup>2</sup> variance, i.e., _e_ ( _k_ ) _∼ N_ (0 _, σ_<sup>2</sup> ). The estimation performance is commonly evaluated by the Cramer-Rao lower bound (CRLB) _C_ ( **p** _T_ ) [32]. We utilize the most recent _n_ measurements at the current time step _k_ ⩾ _n_ , denoted as **m** _n_ ( _k_ ) = [ _m_ ( _k − n_ + 1) _, m_ ( _k − n_ + 2) _, . . . , m_ ( _k_ )]<sup>_′_</sup> , to measure the CRLB, and we adopt the D- optimal design. In light of Theorem 1 in [10], the estimation objective at the time step _k_ is explicitly expressed as


where _i, j ∈{k − n_ +1 _, . . . , k_ +1 _}_ and _r_ ( _·_ ) = _∥_ **p** ( _·_ ) _−_ **p** _T ∥_ is the Euclidean distance from **p** ( _·_ ) to **p** _T_ , i.e., the range between the vehicle and the target.

For the control performance of the vehicle approaching the target, we consider to use the range difference within a sampling period, which evaluates the approaching speed of the vehicle to the target. We express the control objective by maximizing the sum of the difference of the squared range in _n_ sampling periods


<!-- Start of picture text -->
North North<br>Target<br>p T<br>r ( k )<br> ( k +1)<br> ( k )<br>v r ( k ) r ( k +1) Σ<br>p ( k )<br> ( k )<br>v c<br>v t ( k )<br> ( k +1)<br>p ( k   1)<br><!-- End of picture text -->

Fig. 3. The decomposition of the forward velocity and geometrical relationship of two sequential waypoints.

under the constraint _r_ ( _i_ ) ⩽ _r_ ( _i−_ 1), since the vehicle is always required to approach the target. Observe that we employ the difference of the squared range in (6) instead of the absolute range difference for the ease of solving the optimization problem.

For brevity, we only utilize the vehicle’s current position and measurements to design the angular velocity, i.e., _n_ = 1 in (5) and (6). Then the composite optimization problem in (3)-(6) is expressed as


where the first constraint ensures the vehicle to gradually approach the target, and the second constraint results from the dynamics of the Dubins vehicle.

**Remark 1.** _Both objective functions_ (5) _and_ (6) _depend on the measurements_ **m** _n_ ( _k_ ) _, which are utilized to estimate the bearing angles and the ranges. In fact, a small number of the measurements, i.e.,_ **m** _n_ ( _k_ ) _with a small n, are sufficient to evaluate both estimation and control performance at the k-th time step, since it has weak correlation with the measurement at the i-th time step for i ≪ k. In this work, we consider a simple case of n_ = 1 _._

In the rest of this section, we show how to solve the composite optimization problem (7).

_B. Transformation and normalization of the composite optimization problem (7)_

_1) Transformation:_ Observe that it is very difficult to directly solve the composite optimization problem (7). We transform it into a solvable form by decomposing the forward velocity _vc_ into _vr_ ( _k_ ) and _vt_ ( _k_ ), which denote the radial and tangential velocities of the vehicle relative to the target at the time step _k_ , respectively, see Fig. 3.

Then, the following relation is clear from Fig. 3 that


Assuming that _vr_ ( _k_ ) _, vt_ ( _k_ ) and _φ_ ( _k_ ) are constant within the sampling period from _kh_ to ( _k_ + 1) _h_ , we take Euler integral

4

with respect to the continuous dynamics on the right side of (8) and obtain that


Furthermore, dividing the two equalities in (9) leads to that

tan � _θ_ ( _k_ ) +<sup>_ω_</sup><sup><u>(</u></sup><sup>_k_</sup><sup><u>)</u></sup><sup>_h_</sup> � =<sup>_vr_</sup><sup><u>(</u></sup><sup>_k_</sup><sup><u>)cos(</u></sup><sup>_<u>φ</u>_</sup><sup><u>(</u></sup><sup>_k_</sup><sup><u>))</u></sup><sup>_−vt_</sup><sup><u>(</u></sup><sup>_k_</sup><sup><u>)sin(</u></sup><sup>_<u>φ</u>_</sup><sup><u>(</u></sup><sup>_k_</sup><sup><u>))</u></sup> 2 _vr_ ( _k_ )sin( _φ_ ( _k_ )) + _vt_ ( _k_ )cos( _φ_ ( _k_ ))<sup>_,_</sup>

which implies the relation between _ω_ ( _k_ ) and _vr_ ( _k_ ) _, vt_ ( _k_ ), i.e.


Moreover, the decomposition of _vc_ shows that _vr_ ( _k_ ) _h_ is exactly the projected distance of **p** ( _k_ + 1) _−_ **p** ( _k_ ) onto the direction of **p** _T −_ **p** ( _k_ ), i.e.,


which is denoted as the bold dashed segment on the direction of **p** _T −_ **p** ( _k_ ) in Fig. 3. Similarly, _vt_ ( _k_ ) _h_ can be represented as


which is denoted as the bold dashed segment on the direction perpendicular to **p** _T −_ **p** ( _k_ ) in Fig. 3. Jointly with (11), (12) and the triangular geometric relationship in Fig. 3, it follows that


Besides, it follows from (8) that


Substituting (13) and (14) into the composite optimization problem (7) yields that


where the dependence of _vr_ ( _k_ ) and _r_ ( _k_ ) on _k_ is dropped for simplifying notations and


_2) Normalization:_ Observe that _fe_ ( _vr_ ) and _fc_ ( _vr_ ) are used to quantify the objectives with different physical meanings, which results in the lack of physical understanding of the weighting parameter _α_ . Consequently, it is unclear how to provide an appropriate _α_ to balance the estimation and the control objectives. To overcome this difficulty, we normalize the two objective functions in (16) to be dimensionless and with values in [0 _,_ 1]. Then, the composite optimization problem (15) is rewritten in the following normalized form


where the normalized objective function


introduces a new weighting parameter _β ∈_ [0 _,_ + _∞_ ). See Appendix A for the detailed normalization process.

In contrast with the weighting parameter _α_ in (15), the new weighting parameter _β_ in (18) can directly quantify the relative importance of the control objective to the estimation objective, which is also an advantage of the normalized optimization problem (17) over those in [23]–[26] with simple weighted sums as the objective functions. To be more specific, _β_ = 1 in (18) means the control objective has the same importance as the estimation objective, while the physical meaning of _α_ = 1 is unclear. Therefore, the new weighting parameter _β_ facilitates designers to emphasize the importance between the estimation and the control objectives.

Furthermore, solutions to the normalized optimization problems with different values of _β_ lead the vehicle to move in different trajectories. It is interesting to note that if _β_ ⩾ 4, the solution of (17) results in the heading direction of the vehicle directly toward the estimate of the target position. In this case, the controller design ignores the estimation objective as in [18]–[20].

**Remark 2.** _We set a constant β in this work. In fact, it can be seen as an optimization variable to be adjusted during the target search task, which, however, is beyond of the scope of this work. A heuristic idea is to design β_ ( _k_ ) _∝_ 1 _/r_ ( _k_ ) _, since the target position may have already been well estimated when the vehicle is close to the target. Another idea is to measure estimation progress by using the following ratio_


_and increase β_ ( _k_ ) _if this ratio is close to unity, and decrease it otherwise._

## _C. Solution to the normalized optimization problem_ (17)

Before providing the solution, we introduce an auxiliary variable


to denote the level of completing the target search task. Specifically, _ρ >_ 1, i.e., _vch > r_ , means that the vehicle’s

5

traveling distance in a sampling period is strictly larger than its distance to the target. This implies that the vehicle is sufficiently close to the target. Hence, we only focus on the nontrivial case that 0 _< ρ_ ⩽ 1.

**Lemma 1.** _The equation dvdr_<sup>_f_(</sup><sup>_vr_)=0</sup><sup>_hasatleastoneroot_</sup> _in the interval_ [ _vs, vc_ ] _, where vs_ = 2 _rvc_<sup>2</sup><sup>_h/_(</sup><sup>_r_2 +</sup><sup>_v_</sup> _c_<sup>2</sup><sup>_h_2)</sup><sup>_._</sup>

_Proof._ See Appendix B. ■

Let _ρc_ = (2 _−_ �4 _β − β_<sup>2</sup> ) _/_ ( _β −_ 2) and _vz_ denote the largest root of the equation d _v_ <u>d</u> _r_<sup>_f_(</sup><sup>_vr_)=0,</sup><sup>_vr∈_[</sup><sup>_vs, vc_]</sup> by Lemma 1. Then, we provide the solution of (17) in the following theorem.

**Theorem 1.** _The optimal solution vr_<sup>_∗ofthenormalizedopti-_</sup> _mization problem_ (17) _is given as follows._

(a) _If β ∈_ [4 _, ∞_ ) _, then vr_<sup>_∗_=</sup><sup>_vc._</sup> (b) _If β ∈_ [2 _,_ 4) _, then_


(c) _If β ∈_ [1 _,_ 2) _, then vr_<sup>_∗_=</sup><sup>_vz._</sup>

(d) _If β ∈_ [0 _,_ 1) _, then_


_Proof._ See Appendix C. ■

Note that _vs_ ⩽ _vz_ ⩽ _vc_ . Theorem 1 shows that a larger _β_ results in a larger _vr_<sup>_∗_.AswediscussedinSectionIII-B</sup> that a larger _β_ emphasizes more the importance of the control objective, a larger radial velocity _vr_ is derived to approach the target faster. This is also consistent with our intuition. Specifically, if _β ∈_ [4 _, ∞_ ), then _vr_<sup>_∗_directly takes its maximum</sup> value _vc_ , which implies that the vehicle almost ignores the estimation objective.

In addition, observe that finding _vz_ is not needed in all cases in Theorem 1. This potentially saves computational cost, compared to the works in [23]–[26], [28].

## IV. THE OPTIMIZATION-BASED CONTROLLER

It should be noted from Theorem 1 and (10) that the vehicle’s optimal angular velocity depends on the range _r_ ( _k_ ) and the bearing angle _φ_ ( _k_ ), both of which are unknown and need to be estimated. Accordingly, we design a recursive least-square estimator, and utilize the certainty-equivalence principle for the controller design.

## _A. The recursive least-square estimator_

Observing that the unknown _r_ ( _k_ ) and _φ_ ( _k_ ) are both originated from the unknown position **p** _T_ , we only need to obtain an optimal estimate of **p** _T_ , which is the solution of the following nonlinear least-square minimization problem


Similar to Stansfield estimator in [29], we also assume the measurement noise _e_ ( _k_ ) is sufficiently small to justify the

replacement of _m_ ( _i_ ) _−_ arctan(( _x_ ( _i_ ) _− xT_ ) _/_ ( _y_ ( _i_ ) _− yT_ )) with sin� _m_ ( _i_ ) _−_ arctan(( _x_ ( _i_ ) _− xT_ ) _/_ ( _y_ ( _i_ ) _− yT_ ))� _._ Using the relation that


we approximate the optimization problem (19) as


where we ignore the rather weak effect of 1 _/r_ ( _i_ ) in (20).

Since the optimization problem (21) is a standard leastsquare problem, we design a recursive algorithm to solve it, see Algorithm 1. In practice, the initial estimate of the target position **p** � _T_ (1) in Algorithm 1 is given as a solution of the following equations


**Algorithm 1** Least-square estimate

- 1: At time _k_ = 1, set **p** � _T_ (1) as the solution of (22), and **Q** (1) = I2 _._

- 2: At time _k_ ⩾ 2, the vehicle takes a bearing angle _m_ ( _k_ ) and computes


Note that Algorithm 1 is developed under the assumption of small _e_ ( _k_ ) and ignorance of 1 _/r_ ( _k_ ), and might be biased. Nonetheless, it is verified by the simulation results in [33] to perform well with a small estimation error and to be of practical significance.

## _B. The controller for bearing-only target search_

Now, the detailed controller providing the angular velocity is shown in Algorithm 2.

## V. CONTROL FOR TARGET SEARCH WITHOUT GPS INFORMATION

Observe that the controller in Algorithm 2 requires the vehicle’s position **p** ( _k_ ) in the global coordinate, which is unavailable in GPS-denied environments. In this section, we consider the target search problem without the vehicle’s global position, and utilize the local bearing angles defined in the vehicle’s coordinate to solve it.

6

**Algorithm 2** The angular velocity for the vehicle

- 1: At time _k_ = 0, the vehicle takes a bearing angle _m_ ( _k_ ), and randomly selects _ω_ ( _k_ ).

- 2: At time _k_ ⩾ 1, the vehicle takes a bearing angle _m_ ( _k_ ) and completes the following steps:

   - (a) runs Algorithm 1 to obtain

      - **p** � _T_ ( _k_ ) = [ _x_ � _T_ ( _k_ ) _,_ � _yT_ ( _k_ )]<sup>_′_</sup> _,_

   - (b) computes both the bearing and range estimates _φ_ �( _k_ ) = arctan �( _x_ ( _k_ ) _− x_ � _T_ ( _k_ )) _/_ ( _y_ ( _k_ ) _− y_ � _T_ ( _k_ ))� _, r_ �( _k_ ) = _∥_ **p** ( _k_ ) _−_ **p** � _T_ ( _k_ ) _∥,_

   - (c) uses Theorem 1 to compute _vr_<sup>_∗_(</sup><sup>_k_)where</sup><sup>_r_(</sup><sup>_k_)is</sup> replaced by its estimate _r_ �( _k_ ),

   - (d) computes the angular velocity in (10) by replacing _φ_ ( _k_ ) and _vr_ ( _k_ ) by _φ_<sup>�</sup> ( _k_ ) and _vr_<sup>_∗_(</sup><sup>_k_),respectively.</sup>


<!-- Start of picture text -->
North<br>r ( k ) p Tl<br> ( k ) Target<br> l ( k ) Σ<br> ( k ) v c Σ l<br><!-- End of picture text -->

Fig. 4. The bearing-only target search problem in the vehicle’s coordinate.

## _A. The target search problem without GPS information_

Without the vehicle’s global position **p** ( _k_ ), we consider the target search problem in the vehicle’s coordinate **Σ**<sup>_l_</sup> . As Fig. 4 shows, this coordinate is attached to the vehicle with its positive x-axis coincident with the heading of the vehicle. The target’s position in this coordinate is denoted as **p**<sup>_l_</sup> _T_<sup>(</sup><sup>_k_)=[</sup><sup>_xl_</sup> _T_<sup>(</sup><sup>_k_)</sup><sup>_, y_</sup> _T_<sup>_l_(</sup><sup>_k_)]</sup><sup>_′_atthetimestep</sup><sup>_k_,whichis</sup> time-varying due to the moving vehicle’s coordinate. The orientation _θ_ ( _k_ ) is still accessible by a compass. Moreover, the vehicle measures a local bearing angle _m_<sup>_l_</sup> ( _k_ ) in the vehicle’s coordinate relative to the target, i.e.,


where _φ_<sup>_l_</sup> ( _k_ ) = arctan( _yT_<sup>_l_(</sup><sup>_k_)</sup><sup>_/xl_</sup> _T_<sup>(</sup><sup>_k_))denotesthetruelocal</sup> bearing angle, and _e_<sup>_l_</sup> ( _k_ ) _∼N_ (0 _, σ_<sup>2</sup> ) denotes the local measurement noise.

Then, the bearing-only target search problem becomes to sequentially design the angular velocity _ω_ ( _k_ ) for the vehicle (2) to approach the unknwon target position as fast as possible only by local noisy bearing angles. To solve this problem, we still design the controller depending on the solution to the bi-objective optimization problem (3).

_B. The optimization-based controller without GPS information_

Similar to Section IV, a recursive least-square algorithm is designed in the proposed controller to estimate the target position **p**<sup>_l_</sup> _T_<sup>(</sup><sup>_k_).Weapproximatelysolvethenonlinearleast-</sup> square optimization problem


by a linear least-square form, i.e.,


The difference from Section IV lies in the time-varying target position in the vehicle’s coordinate due to the moving vehicle. Thus, the state equation of the target position **p**<sup>_l_</sup> _T_<sup>(</sup><sup>_k_)</sup> is to be derived. According to the relation between global coordinate and the vehicle’s coordinate, it holds that


Combining with the vehicle dynamics, we further obtain that


where


Jointly with (24) and (26), the recursive least-square estimator with only local bearing angles is given in Algorithm 3, where the initial estimate of the target position in the vehicle’s coordinate **p** �<sup>_l_</sup> _T_<sup>(1)isselectedasasolutionofthefollowing</sup> equations


**Algorithm 3** Least-square estimation algorithm with local bearing angles

- 1: At time _k_ = 1, set **p** �<sup>_l_</sup> _T_<sup>(1)asthesolutionof(27),and</sup> **Q** (1) = I2 _._

- 2: At time _k_ ⩾ 2, the vehicle takes a local bearing angle _m_<sup>_l_</sup> ( _k_ ) and computes


The angular velocity for the vehicle is also given in Algorithm 2 where we use Algorithm 3 to replace Algorithm 1 and the bearing angle and the range estimates are computed as


7


<!-- Start of picture text -->
101<br>140<br>120 100<br>100<br>99<br>99 99.5 100 100.5<br>80<br>60<br>40<br>the vehicle<br>20 the estimated target<br>the target<br>0 the initial position of the vehicle<br>the initial guess of the target<br>-20<br>0 50 100 150<br>X(m)<br>Y(m)<br><!-- End of picture text -->

Fig. 5. The trajectory of the vehicle and the estimated positions of the target. The error between the vehicle and the target is around 0.41m.

and the rest of Algorithm 2 remain unchanged. Thus, we obtain the controller for the target search problem without GPS information.

## VI. SIMULATIONS

In this section, we illustrate the effectiveness of the proposed optimization-based controllers for the bearing-only target search problem. The initial state of the vehicle is set as **p** (0) = [0 _,_ 0]<sup>_′_</sup> , _θ_ (0) = 0, the constant forward velocity _vc_ = 4m/s, the target position **p** _T_ = [100 _,_ 100]<sup>_′_</sup> m, and its initial estimate **p** � _T_ (0) = [40 _,_ 80]<sup>_′_</sup> m. We take the weighting parameter _β_ = 1 unless particular specification, which means the control objective has the same importance as the estimation objective. Moreover, the sampling period is set as _h_ = 0 _._ 25s.


<!-- Start of picture text -->
β=0 β=2<br>250 120<br>200 100<br>80<br>150<br>60<br>100<br>40<br>50<br>20<br>0 0<br>-50 -20<br>-100 0 100 200 300 0 50 100 150<br>X(m) X(m)<br>Y(m) Y(m)<br><!-- End of picture text -->

Fig. 6. The trajectories of the vehicle and the estimated positions of the target with _β_ = 0 and _β_ = 2.


<!-- Start of picture text -->
140<br>102<br>120 100<br>100 98<br>98 100 102<br>80<br>60<br>40<br>the vehicle<br>20 the estimated target<br>the target<br>0 the initial position of the vehicle<br>the initial guess of the target<br>-20<br>0 50 100 150<br>X(m)<br>Y(m)<br><!-- End of picture text -->

Fig. 7. The trajectory of the vehicle and the estimated positions of the target with local bearing angles. The final error between the vehicle and the target is around 0.43m.

## _A. Simulation results with GPS information_

With GPS information, the controller in Algorithm 1 is implemented in a target search task to approach an unknown target position. Fig. 5 shows the vehicle’s trajectory and the estimated target positions, where the small square in the upper left corner is the magnification of the results in the target’s neighbor. Clearly, the vehicle moves in a spiral curve and approaches the true target gradually, while the estimated target positions converges to its true position. It reveals that the vehicle achieves the estimation and the control objectives simultaneously with the weighting parameter _β_ = 1.

The cases of _β_ = 0 and _β_ = 2 are depicted in Fig. 6, which shows that the vehicle tends to circle the target for the estimation objective and to directly approach the target for the control objective, respectively. This also explains the rationality of the spiral trajectory in Fig. 5, as _β_ = 1 is between these two cases. The videos of the vehicle’s motions under the proposed controller in the cases of _β_ = 0, _β_ = 1, and _β_ = 2 are uploaded to https://www.dropbox.com/s/9dtpijap65gup50/ video <u>motion.mp4?dl=0.</u>

## _B. Simulation results without GPS information_

For the target search problem without the vehicle’s global position **p** ( _k_ ), we apply the controller in Algorithm 3 with local bearing angles. The results are shown in Fig. 7, where both

of the vehicle’s trajectory and the estimated target positions gradually converge to the true target position. It is consistent with our results in Section V. Since the true target position is time-varying in the vehicle’s coordinate, the estimated target positions have larger fluctuation than those in Section VI-A.

In addition, we compare the two recursive least-square estimators of Algorithm 1 and 3 by denoting the estimation error as _e_ est( _k_ ) = _∥_ **p** _T_ ( _k_ ) _−_ **p** � _T_ ( _k_ ) _∥._ We observe that the _e_ est( _k_ ) of Algorithm 3 converges to zero as that of Algorithm 1, although its value is larger in the initial stage and the convergence rate is slower due to lack of the vehicle’s GPS information. It implies that the GPS information is not necessary, but might improve the search performance, which is not studied in previous works [10]–[14].

## _C. The role of the weighting parameter β_

In this subsection, we investigate the role of the weighting parameter _β_ in balancing the estimation and the control objectives, and provide some guidelines for choosing an appropriate _β_ .

In Fig. 9, the time for the estimation error less than 1m are _t_ = 51s, _t_ = 64s, and _t_ = 145s for the cases of _β_ = 1, _β_ = 2, and _β_ = 3. From Fig. 10, the time of estimated

8


<!-- Start of picture text -->
140<br>with global measurements<br>120 with local measurements<br>100<br>80<br>60<br>40<br>20<br>0<br>0 50 100 150 200 250 300 350 400 450 500<br>time(s)<br>estimation error(m)<br><!-- End of picture text -->


<!-- Start of picture text -->
61<br>140<br>120 60<br>100<br>59<br>59 59.2 59.4 59.6<br>80<br>60<br>40<br>the vehicle<br>20 the estimated target<br>the target<br>0 the initial position of the vehicle<br>the initial guess of the target<br>-20<br>0 50 100 150<br>X(m)<br>Y(m)<br><!-- End of picture text -->

Fig. 11. The trajectory of the vehicle and the estimated positions of the target with _β_ = 3.

Fig. 8. The estimation errors of the target position with global and local bearing angles.


<!-- Start of picture text -->
60<br>50<br>40<br>30<br>20<br>β=1<br>10 β=2<br>β=3<br>0 50 100 150 200 250 300 350 400 450 500<br>time(s)<br>estimation error(m)<br><!-- End of picture text -->

Fig. 9. The estimation errors of the target position with different values of _β_ .


<!-- Start of picture text -->
80<br>70<br>60<br>50<br>40<br>30<br>20<br>β=1<br>β=2<br>10<br>β=3<br>0 50 100 150 200 250 300 350 400 450 500<br>time(s)<br>range(m)<br><!-- End of picture text -->

Fig. 10. The ranges between the vehicle and the estimated target with different values of _β_ .


<!-- Start of picture text -->
500<br>450<br>400<br>350<br>300<br>250<br>200<br>150<br>100<br>50<br>0 1 2 3 4 5 6<br>the weight parameter  β<br>time(s)<br><!-- End of picture text -->

Fig. 12. The time for target search with different values of _β_ .

range in Algorithm 2 less than 1m are _t_ = 90s, _t_ = 71s, and _t_ = 28s. That is, the larger the value of _β_ , the slower the estimation convergence and the faster the vehicle approaching the estimated target position. In particular, we can observe from Fig. 10 that the estimated range easily tends to zero for a large _β_ , i.e., the vehicle tends to approach the estimated target position. This is consistent with Section III-B that a larger _β_ emphasizes more the importance of the control objective. However, the estimate of the target position may be far from the true target position in the case of a larger _β_ . Figure 11 further shows that the vehicle approaches a “wrong” target due to the large estimation error. Thus, the weighting parameter _β_ must be chosen carefully to balance the estimation and the control objectives.

To further explore the search performance with different values of _β_ , we set a terminal condition of Algorithm 2 as _r_ ( _k_ ) _< vch_ , indicating the completeness of the target search task. The times for completing the target search task with different values of _β_ are given in Fig. 12, where the search time initially decreases with a larger _β_ , and then increases as _β_ become much larger. Finally, it keeps constant when _β_ ⩾ 4 _._ 5. This implies that neither too small or too large value of _β_ is preferable in the target search problem.

9

## VII. CONCLUSION

We have derived an optimization-based controller for the discrete-time Dubins vehicle to address the bearing-only target search problem, where the vehicle was to be steered to the unknown target position as fast as possible and the estimation performance for the unknown target position was considered. In the proposed scheme, we estimated the unknown target position via the recursive estimator with bearing angles in global and the vehicle’s coordinate. Using the estimated target position, we formulated and solved a bi-objective optimization problem with the estimation and the control objectives. In particular, the solution was in terms of the predefined importance of the control objective relative to the estimation objective. Then, an optimization-based controller was obtained and drove the vehicle to approach the target as fast as possible while optimizing the estimation performance. Finally, simulations were given to verify the effectiveness of the proposed controller.

## APPENDIX B

## PROOF OF LEMMA 1

The derivative of _f_ ( _vr_ ) in (17) is computed as


Let _f_<sup>˙</sup> ( _vr_ ) = 0, and we have three solutions denoted as _z_ 1 _, z_ 2, and _z_ 3. Since we only focus on the interval _vr ∈_ [ _vs, vc_ ], the first derivatives of _f_ ( _vr_ ) at _vs_ and _vc_ are computed as follows


Thus, _vs_ is one of the roots of _f_<sup>˙</sup> ( _vr_ ) = 0, which implies that _f_ ˙( _vr_ ) = 0 has at least one root in the interval _vr ∈_ [ _vs, vc_ ].

## APPENDIX C

## APPENDIX A

## NORMALIZATION OF THE OPTIMIZATION PROBLEM (15)

In the appendix, we denote _f_<sup>˙</sup> ( _·_ ) _, f_<sup>¨</sup> ( _·_ ) as the derivative and second derivative of the function _f_ ( _·_ ) with respect to the variable in the bracket.

To normalize the objective function in (15), we take the derivative of _fe_ ( _vr_ ) and _fc_ ( _vr_ ) in (16) as


Let _f_<sup>˙</sup> _e_ ( _vr_ ) = 0, and we obtain a stationary point of _fe_ ( _vr_ ) denoted as _vs_ = 2 _rvc_<sup>2</sup><sup>_h/_(</sup><sup>_r_2 +</sup><sup>_v_</sup> _c_<sup>2</sup><sup>_h_2).Thus,theincreasing</sup> interval and decreasing interval of _fe_ ( _vr_ ) are [ _vc_<sup>2</sup><sup>_h/_2</sup><sup>_r, vs_) and</sup> [ _vs, vc_ ], respectively, and _fc_ ( _vr_ ) is always increasing in the feasible set [ _vc_<sup>2</sup><sup>_h/_2</sup><sup>_r, vc_].ItfollowsthatthePareto-optimalset</sup> of the composite optimization problem (15) is [ _vs, vc_ ] _._

Instituting _vr_ = _vs_ into _fe_ ( _vr_ ) and _fc_ ( _vr_ ), we obtain the ideal value of _fe_ ( _vr_ ) and the nadir value of _fc_ ( _vr_ ) below


Similarly, taking _vr_ = _vc_ , we obtain the nadir value of _fe_ ( _vr_ ) and the ideal value of _fc_ ( _vr_ ) below


Jointly with (16), (28) and (29), we can normalize the objective functions as


Then the normalized objective function is given as


with a new weighting parameter _β ∈_ [0 _,_ + _∞_ ).

## PROOF OF THEOREM 1

Obviously, solutions of the normalized optimization problem (17) exist in the Pareto-optimal set, thus we only need to focus on _f_ ( _vr_ ) for _vr ∈_ [ _vs, vc_ ]. Based on the proof of Lemma 1, the first derivative of _f_<sup>˙</sup> ( _vc_ ) is indefinite, the sign of which is to be analyzed in the following.

To this end, we firstly consider the continuity of _f_<sup>˙</sup> ( _vr_ ) and observe that there exists and only exists a discontinuity point, i.e., _vr_ = ( _r_<sup>2</sup> + _vc_<sup>2</sup><sup>_h_2)</sup><sup>_/_2</sup><sup>_rh_,whichmakesthedenominatorof</sup> _f_ ˙( _vr_ ) equal to zero. Furthermore, this discontinuity point is larger than _vc_ , implying that the function _f_<sup>˙</sup> ( _vr_ ) is continuous in the Pareto set [ _vs, vc_ ].

Then, we take the second derivative of _f_ ( _vr_ ) in _vr ∈_ [ _vs, vc_ ] and obtain that


where Θ = _r_<sup>2</sup> _− vc_<sup>2</sup><sup>_h_2andΞ =</sup><sup>_r_2</sup><sup>_−_2</sup><sup>_vrhr_+</sup><sup>_v_</sup> _c_<sup>2</sup><sup>_h_2.Inserting</sup> the bounds of the Pareto-optimal set _vs, vc_ into the second derivative yields that


implying that the function _f_<sup>˙</sup> ( _vr_ ) is increasing at _vs_ and _vc_ . Now, we focus on the sign of _f_<sup>˙</sup> ( _vc_ ). Since the denominator is positive in [ _vs, vc_ ], we only needs to analyze the sign of the numerator (2 _− β_ )( _vc_<sup>2</sup><sup>_h_2 +</sup><sup>_r_2) + 4</sup><sup>_rvch_.</sup>

In light of the fundamental inequality _a_<sup>2</sup> + _b_<sup>2</sup> ⩾ 2 _ab, ∀a, b,_ we obtain that _β_ ⩾ 4 is a sufficient condition of _f_<sup>˙</sup> ( _vc_ ) ⩽ 0. The upper subfigure in Fig.13 approximately depicts _f_<sup>˙</sup> ( _vr_ ) in this case, where _f_<sup>˙</sup> ( _vr_ ) is continuous in [ _vs, vc_ ], _f_<sup>˙</sup> ( _vs_ ) = 0, _f_ ˙( _vc_ ) ⩽ 0, and (33) holds. Then the function curve of _f_ ( _vr_ ) can be approximated corresponding to that of _f_<sup>˙</sup> ( _vr_ ), where _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1 _>_ 0 and _f_ ( _vc_ ) = 1. Therefore, the minimum of _f_ ( _vr_ ) is _f_ ( _vc_ ).

Similarly, we have that _β_ ⩽ 2 is a sufficient condition of _f_ ˙( _vc_ ) ⩾ 0. There are two cases depicted in the upper subfigures in Fig. 14 and Fig. 15. In the first case, the other two zero points besides _vs_ exist in ( _vs, vc_ ), and we denote the largest zero point as _vz_ . Since _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1,

10


<!-- Start of picture text -->
f ( vr )<br>v s ( z 1) z 2 v c v r<br>f ( vr )<br><br>1<br>v s ( z 1) z 2 v c v r<br><!-- End of picture text -->

Fig. 13. A possible case of _f_<sup>˙</sup> ( _vr_ ) and _f_ ( _vr_ ) curves.

it holds that _f_ ( _vz_ ) is the minimum if _β_ ⩾ 1. For _β <_ 1, the minimum is the smaller one of _f_ ( _vs_ ) and _f_ ( _vz_ ). Fig. 14 depicts the function curves of _f_ ˙( _vr_ ) and _f_ ( _vr_ ), where _f_ ˙( _vs_ ) = 0, the other two zero points of _f_ ˙( _vr_ ) are in [ _vs, vc_ ], and the corresponding _f_ ( _vr_ ) are marked with _β_ ⩾ 1 and _β <_ 1, respectively. In the second case, the function _f_<sup>˙</sup> ( _vr_ ) remains positive in ( _vs, vc_ ), since there is no zero points. It implies that _f_ ( _vr_ ) always increases and _β <_ 1, as Fig. 15 shows. Therefore, the minimum of _f_ ( _vr_ ) is _f_ ( _vs_ ).

For the case of _β ∈_ (2 _,_ 4), it clearly holds that _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1 _>_ 0. Let (2 _− β_ )( _vc_<sup>2</sup><sup>_h_2 +</sup><sup>_r_2) + 4</sup><sup>_rvch_= 0,and</sup> we obtain the following relation that


It follows that if _ρ ∈_ �0 _,_ (2 _−_ ~~�~~ 4 _β − β_<sup>2</sup> ) _/_ ( _β −_ 2)�, then _f_ ˙( _vc_ ) ⩽ 0. The function curves are shown in Fig.13. Otherwise, the function _f_<sup>˙</sup> ( _vc_ ) _>_ 0, and the function curves are similar to that in Fig. 14 marked by _β ≥_ 1.

To summarize, we have following conclusions with different values of _β_ .

- (a) If _β ∈_ [4 _, ∞_ ), then _f_<sup>˙</sup> ( _vc_ ) ⩽ 0. It follows from _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1 _>_ 0 that the minimum of _f_ ( _vr_ ) is _f_ ( _vc_ ). The function curves are shown in Fig. 13.

- (b) If _β ∈_ [2 _,_ 4), together with _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1 _>_ 0, there are two conditions that i) If _ρ ∈_ �0 _,_ (2 _−_ ~~�~~ 4 _β − β_<sup>2</sup> ) _/_ ( _β −_ 2)�, then _f_<sup>˙</sup> ( _vc_ ) ⩽ 0. Thus, the minimum of _f_ ( _vr_ ) is _f_ ( _vc_ ). The function curves are shown in Fig. 13. ii) If _ρ ∈_ �(2 _−_ �4 _β − β_<sup>2</sup> ) _/_ ( _β −_ 2) _,_ 1�, then _f_<sup>˙</sup> ( _vc_ ) _>_ 0. Thus, the minimum of _f_ ( _vr_ ) is _f_ ( _vz_ ), where _vz_ is the largest root of _f_<sup>˙</sup> ( _vr_ ) = 0 _, vr ∈_ [ _vs, vc_ ]. The function curves are shown in Fig. 14.

- (c) If _β ∈_ [1 _,_ 2), then _f_<sup>˙</sup> ( _vc_ ) _>_ 0. It follows from _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1 ⩾ 0 that the minimum of _f_ ( _vr_ ) is _f_ ( _vz_ ). The function curves are shown in Fig. 14.

- (d) If _β ∈_ [0 _,_ 1), then _f_<sup>˙</sup> ( _vc_ ) _>_ 0. Together with _f_ ( _vs_ ) _− f_ ( _vc_ ) = _β −_ 1 _<_ 0, there are two conditions that i) If there is any root of _f_<sup>˙</sup> ( _vr_ ) = 0 in the interval ( _vs, vc_ ],


<!-- Start of picture text -->
f ( vr )<br>v s ( z 1) z 2 v z v c v r<br>( z 3 )<br>f ( vr )<br> 1<br><br>1<br> 1<br><br>v s ( z 1) z 2 v z v c v r<br>( z 3 )<br><!-- End of picture text -->

Fig. 14. A possible case of _f_<sup>˙</sup> ( _vr_ ) and _f_ ( _vr_ ) curves.


<!-- Start of picture text -->
f ( vr )<br>v s v c v r<br>f ( vr )<br>1<br><br>v s v c v r<br><!-- End of picture text -->

Fig. 15. A possible case of _f_<sup>˙</sup> ( _vr_ ) and _f_ ( _vr_ ) curves.

then the minimum of _f_ ( _vr_ ) is the smaller one of _f_ ( _vz_ ) and _f_ ( _vs_ ). The function curves are shown in Fig. 14. ii) If there is no root of _f_<sup>˙</sup> ( _vr_ ) = 0 in the interval ( _vs, vc_ ], then the minimum of _f_ ( _vr_ ) is _f_ ( _vs_ ). The function curves are shown in Fig. 15.

The optimal solution _vr_<sup>_∗_ofthenormalizedoptimization</sup> problem (17) can be selected as in Theorem 1.

## REFERENCES

- [1] L. W. Chen, J. H. Cheng, and Y. C. Tseng, “Optimal path planning with spatial-temporal mobility modeling for individual-based emergency guiding,” _IEEE Transactions on Systems Man & Cybernetics: Systems_ , vol. 45, no. 12, pp. 1491–1501, 2015.

- [2] R. Raja, A. Dutta, and K. Venkatesh, “New potential field method for rough terrain path planning using genetic algorithm for a 6-wheel rover,” _Robotics and Autonomous Systems_ , vol. 72, pp. 295–306, 2015.

- [3] G. Best, W. Martens, and R. Fitch, “Path planning with spatiotemporal optimal stopping for stochastic mission monitoring,” _IEEE Transactions on Robotics_ , vol. 33, no. 3, pp. 629–646, 2017.

- [4] P. Lanillos, E. Besada-Portas, G. Pajares, and J. J. Ruz, “Minimum time search for lost targets using cross entropy optimization,” in _International Conference on Intelligent Robots and Systems_ . IEEE, 2012, pp. 602– 609.

11

- [5] J. Song and S. Gupta, “ _ε_<sup>_⋆_</sup> : An online coverage path planning algorithm,” _IEEE Transactions on Robotics_ , vol. 34, no. 2, pp. 526–533, 2018.

- [6] X. C. Ding, A. R. Rahmani, and M. Egerstedt, “Multi-UAV convoy protection: An optimal approach to path planning and coordination,” _IEEE Transactions on Robotics_ , vol. 26, no. 2, pp. 256–268, 2010.

- [7] B. Zhang and S. Liu, “Planning expected-time optimal paths for target search by robot,” in _World Congress on Intelligent Control and Automation_ . IEEE, 2012, pp. 3881–3886.

- [8] M. Otte and N. Correll, “C-FOREST: Parallel shortest path planning with superlinear speedup,” _IEEE Transactions on Robotics_ , vol. 29, no. 3, pp. 798–806, 2013.

- [9] S. Koziol, R. Wunderlich, J. Hasler, and M. Stilman, “Single-objective path planning for autonomous robots using reconfigurable analog VLSI,” _IEEE Transactions on Systems Man & Cybernetics: Systems_ , vol. 47, no. 7, pp. 1301–1314, 2017.

- [10] A. N. Bishop, B. Fidan, B. D. Anderson, K. Dogancay, and P. N. Pathirana, “Optimality analysis of sensor-target geometries in passive localization: Part 1 Bearing-only localization,” in _International Conference on Intelligent Sensors, Sensor Networks and Information_ . IEEE, 2007, pp. 7–12.

- [11] A. Mavrommati, E. Tzorakoleftherakis, I. Abraham, and T. D. Murphey, “Real-time area coverage and target localization using receding-horizon ergodic exploration,” _IEEE Transactions on Robotics_ , vol. 34, no. 1, pp. 62–80, 2018.

- [12] D. Moreno-Salinas, A. M. Pascoal, and J. Aranda, “Optimal sensor placement for multiple target positioning with range-only measurements in two-dimensional scenarios,” _Sensors_ , vol. 13, no. 8, p. 10674, 2013.

- [13] K. Dogancay, “UAV path planning for passive emitter localization,” _IEEE Transactions on Aerospace and Electronic systems_ , vol. 48, no. 2, pp. 1150–1166, 2012.

- [14] W. Meng, L. Xie, and W. Xiao, “Communication aware optimal sensor motion coordination for source localization,” _IEEE Transactions on Instrumentation and Measurement_ , vol. 65, no. 11, pp. 2505–2514, 2016.

- [15] F. Lorussi, A. Marigo, and A. Bicchi, “Optimal exploratory paths for a mobile rover,” in _International Conference on Robotics and Automation_ . IEEE, 2001, pp. 2078–2083.

- [16] B. T. Hinson, M. K. Binder, and K. A. Morgansen, “Path planning to optimize observability in a planar uniform flow field,” in _American Control Conference_ . IEEE, 2013, pp. 1392–1399.

- [17] M. Cognetti, P. Salaris, and P. R. Giordano, “Optimal active sensing with process and measurement noise,” in _International Conference on Robotics and Automation_ . IEEE, 2018, pp. 2118–2125.

- [18] M. Deghat, I. Shames, B. D. Anderson, and C. Yu, “Localization and circumnavigation of a slowly moving target using bearing measurements,” _IEEE Transactions on Automatic Control_ , vol. 59, no. 8, pp. 2182–2188, 2014.

- [19] S. G¨uler, s¸FidanBar, S. Dasgupta, B. D. Anderson, and I. Shames, “Adaptive source localization based station keeping of autonomous vehicles,” _IEEE Transactions on Automatic Control_ , vol. 62, no. 7, pp. 3122–3135, 2017.

- [20] Y. Liu, Q. Wang, H. Hu, and Y. He, “A novel real-time moving target tracking and path planning system for a quadrotor UAV in unknown unstructured outdoor scenes,” _IEEE Transactions on Systems Man & Cybernetics: Systems_ , no. 99, pp. 1–11, 2018.

- [21] A. N. Bishop, B. Fidan, B. D. Anderson, K. Do˘ganc¸ay, and P. N. Pathirana, “Optimality analysis of sensor-target localization geometries,” _Automatica_ , vol. 46, no. 3, pp. 479–492, 2010.

- [22] R. T. Marler and J. S. Arora, “The weighted sum method for multiobjective optimization: new insights,” _Structural and multidisciplinary optimization_ , vol. 41, no. 6, pp. 853–862, 2010.

- [27] S. J. Liu and P. P. Zhang, “Discrete-time stochastic source seeking via tuning of forward velocity,” _IFAC-PapersOnLine_ , vol. 48, no. 28, pp. 927–932, 2015.

- [28] S. Candido and S. Hutchinson, “Minimum uncertainty robot navigation using information-guided pomdp planning,” in _International Conference on Robotics and Automation_ . IEEE, 2011, pp. 6102–6108.

- [29] M. Gavish and A. J. Weiss, “Performance analysis of bearing-only target location algorithms,” _IEEE Transactions on Aerospace and Electronic Systems_ , vol. 28, no. 3, pp. 817–828, 1992.

- [30] C. Lin, Z. Lin, R. Zheng, G. Yan, and G. Mao, “Distributed source localization of multi-agent systems with bearing angle measurements,” _IEEE Transactions on Automatic Control_ , vol. 61, no. 4, pp. 1105–1110, 2016.

- [31] R. Zheng, Y. Liu, and D. Sun, “Enclosing a target by nonholonomic mobile robots with bearing-only measurements,” _Automatica_ , vol. 53, pp. 400–407, 2015.

- [32] H. L. V. Trees, _Detection, Estimation, and Modulation Theory: Detection, Estimation, and Linear Modulation Theory_ . Publishing House of Electronics Industry, 2003.

- [33] K. Do˘ganc¸ay, “On the bias of linear least squares algorithms for passive target localization,” _Signal Processing_ , vol. 84, no. 3, pp. 475–486, 2004.

**Zhuo Li** received the B.S. degree from the Department of Automation, Harbin Institute of Technology, Harbin, China, in 2016. She is currently pursuing the Ph.D. degree at the Department of Automation, Tsinghua University, Beijing, China. Her research interests include nonlinear control, distributed optimization, source seeking and learning.


**Keyou You** (SM’17) received the B.S. degree in Statistical Science from Sun Yat-sen University, Guangzhou, China, in 2007 and the Ph.D. degree in Electrical and Electronic Engineering from Nanyang Technological University (NTU), Singapore, in 2012. After briefly working as a Research Fellow at NTU, he joined Tsinghua University in Beijing, China where he is now a tenured Associate Professor in the Department of Automation. He held visiting positions at Politecnico di Torino, The Hong Kong University of Science and Technology, The University of Melbourne and etc. His current research interests include networked control systems, distributed optimization and learning, and their applications.

Dr. You received the Guan Zhaozhi award at the 29th Chinese Control Conference in 2010, the CSC-IBM China Faculty Award in 2014 and the ACA (Asian Control Association) Temasek Young Educator Award in 2019. He was selected to the National 1000-Youth Talent Program of China in 2014 and received the National Science Fund for Excellent Young Scholars in 2017.

- [23] H. Ergezer and K. Leblebicioglu, “Path planning for UAVs for maximum information collection,” _IEEE Transactions on Aerospace & Electronic Systems_ , vol. 49, no. 5, pp. 502–520, 2013.

- [24] H. Duan and P. Qiao, “Pigeon-inspired optimization: a new swarm intelligence optimizer for air robot path planning,” _International Journal of Intelligent Computing and Cybernetics_ , vol. 7, no. 1, pp. 24–37, 2014.

- [25] D. Sidoti, G. V. Avvari, M. Mishra, L. Zhang, B. K. Nadella, J. E. Peak, J. A. Hansen, and K. R. Pattipati, “A multiobjective pathplanning algorithm with time windows for asset routing in a dynamic weather-impacted environment,” _IEEE Transactions on Systems Man & Cybernetics: Systems_ , vol. 47, no. 12, pp. 3256–3271, 2017.

- [26] I. Maurovi´c, M. Seder, K. Lenac, and I. Petrovi´c, “Path planning for active SLAM based on the D* algorithm with negative edge weights,” _IEEE Transactions on Systems Man & Cybernetics: Systems_ , vol. 48, no. 8, pp. 1321–1331, 2018.


**Shiji Song** received the Ph.D. degree in the Department of Mathematics from Harbin Institute of Technology in 1996. He is a professor in the Department of Automation, Tsinghua University. His research interests include system modeling, control and optimization, computational intelligence and pattern recognition.

12


**Anke Xue** received the Ph.D. degree from Zhejiang University, in 1997. He is a professor in Hangzhou Dianzi University. His current research interests include robust control theory and applications.
