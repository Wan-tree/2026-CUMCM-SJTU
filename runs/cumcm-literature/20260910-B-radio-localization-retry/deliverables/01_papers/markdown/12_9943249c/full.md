# **Real-Time Area Coverage and Target Localization using Receding-Horizon Ergodic Exploration**

Anastasia Mavrommati, Emmanouil Tzorakoleftherakis, Ian Abraham and Todd D. Murphey

**_Abstract_ —Although a number of solutions exist for the problems of coverage, search and target localization—commonly addressed separately—whether there exists a unified strategy that addresses these objectives in a coherent manner without being application-specific remains a largely open research question. In this paper, we develop a receding-horizon ergodic control approach, based on hybrid systems theory, that has the potential to fill this gap. The nonlinear model predictive control algorithm plans real-time motions that optimally improve ergodicity with respect to a distribution defined by the expected information density across the sensing domain. We establish a theoretical framework for global stability guarantees with respect to a distribution. Moreover, the approach is distributable across multiple agents, so that each agent can independently compute its own control while sharing statistics of its coverage across a communication network. We demonstrate the method in both simulation and in experiment in the context of target localization, illustrating that the algorithm is independent of the number of targets being tracked and can be run in real-time on computationally limited hardware platforms.**

## I. INTRODUCTION

This paper considers the problem of real-time motion planning for area search/coverage and target localization. Although the above operations are often considered separately, they essentially all share a common objective: tracking a specified distribution of information across the terrain. Our approach differs from common solutions of space grid decomposition in area coverage [1]–[5] and/or information maximization in target localization [6]–[13] by employing the metric of _ergodicity_ to plan trajectories with spatial statistics that match the terrain spatial distribution in a continuous manner. By following this approach, we can establish a unified framework that achieves simultaneous search and localization of multiple targets (e.g., localizing detected targets while searching for new targets when the number of total targets is unknown) without added complexity. Previous work [14]–[16] has suggested using ergodic control for the purpose of motion planning for search and localization (albeit separately). However, due to its roots to optimal control theory, ergodic control has been associated with high computational cost that makes it impractical for real-time operations with varying information distribution.

Anastasia Mavrommati, Emmanouil Tzorakoleftherakis, Ian Abraham and Todd D. Murphey are with the Department of Mechanical Engineering, Northwestern University, 2145 Sheridan Road Evanston, IL 60208, USA `Email: stacymav@u.northwestern.edu; man7therakis@u.northwestern.edu; ianabraham2015@u.northwestern.edu; t-murphey@northwestern.edu`

This material is based upon work supported by Army Research Office grant W911NF-14-1-0461 and by the National Science Foundation under awards CMMI-1200321 and IIS-1426961. Any opinions, findings, and conclusions or recommendations expressed in this material are those of the author(s) and do not necessarily reflect the views of the National Science Foundation.

The contribution of this work is a model predictive ergodic control algorithm that exhibits low execution times even for high-dimensional systems with complex nonlinear dynamics while providing stability guarantees over both dynamic states and information evolution. To the best of our knowledge, this paper includes the first application of an online ergodic control approach in real-time experimentation—here, using the `sphero SPRK` robot [17].

Ergodic theory relates the time-averaged behavior of a system to the set of all possible states of the system and is primarily used in the study of fluid mixing and communication. We use ergodicity to compare the statistics of a search trajectory to a terrain spatial distribution—the distribution may represent probability of detection for area search, regions of interest for area coverage and/or expected information density for target localization. To formulate the ergodic control algorithm, we employ hybrid systems theory to analytically compute the next control action that optimally improves ergodicity, in a receding-horizon manner. The algorithm—successfully applied to autonomous visual rendering in [18]—is shown to be particularly efficient in terms of execution time and capable of handling high-dimensional systems. The overall contribution of this paper combines the following features in a coherent manner.

_Real-time execution_ :

In Sections VI-A and VI-B, we demonstrate in simulation real-time reactive control for a quadrotor model in SE(3). In Section VII, we show in experimentation how an ergodically controlled `sphero SPRK` robot can localize projected targets in real time using bearing-only measurements.

_Adaptive performance_ : The proposed algorithm reactively adapts to a changing distribution of information across the workspace. We show how a UAV can adapt to new target estimates as well as to increasing numbers of targets.

_Nonlinear agent dynamics_ : As opposed to geometric pointto-point approaches [4], [19], [20], the proposed algorithm controls agents with complex nonlinear dynamics, such as robotic fish [21], [22], 12-dimensional unmanned aerial vehicles (UAVs) [23], [24], etc., taking advantage of their dynamical features to achieve efficient area exploration.

_Stability of information states_ : We establish requirements for ergodic stability of the closed-loop system resulting from the receding-horizon strategy in Section IV-B.

_Multi-objective control capacity_ : The proposed algorithm can work in a shared control scenario by wrapping around controllers that implement other objectives. This dual control problem solution is achieved by encoding the non-information related (secondary mission) control signal as the nominal control input _u_<sup>_nom_</sup> _i_ in the algorithm (see Algorithm 1). In the simulation examples, we show how this works by wrapping

the ergodic control algorithm around a PD controller for height regulation in order to control a quadrotor to explore a terrain.

_Multi-agent distributability_ : We show how ergodic control is distributable to _N_ > 1 agents with no added computational complexity. Each agent computes control actions _locally_ using their own processing unit but still shares information _globally_ with the other agents after each algorithm iteration.

_Generalizability and robustness in multiple-targets localization_ : The complexity of sensor motion planning strategies usually scales with respect to the total number of targets, because a separate motion needs to be planned for each target [25], [26]. As opposed to this, the proposed ergodic control approach controls the robotic agents to track a non-parameterized information distribution across the terrain instead of individual targets independently, thus being completely decoupled from the estimation process and independent of the number of targets. Through a series of simulation examples and Monte Carlo experimental trials, we show that ergodically controlled agents with limited sensor ranges can reliably detect and localize static and moving targets in challenging situations where a) the total number of targets is unknown; b) a model of prior target behavior is not available; c) agents acquire bearing-only measurements; d) a standard Extended Kalman Filter (EKF) is used for bearing-only estimation.

_Joint area coverage and target localization_ : Planning routes that simultaneously optimize the conflicting objectives of search and tracking is particularly challenging [27]–[29]. Here, we propose an ergodic control approach where the combined dual objective is encoded in the spatial information distribution that the statistics of the robotic agents trajectories must match.

## II. Related Work

## _A. Area Search and Coverage_

An area search function is required by many operations, including search-and-rescue [30], [31], hazard detection [20], agricultural spraying [32], solar radiation tracking [33] and monitoring of environmental phenomena, such as water quality in lakes [34]. In addition, complete area coverage navigation that requires the agent to pass through every region of the workspace [35] is an essential issue for cleaning robots [36], [37], autonomous underwater covering vehicles [38], [39], demining robots [40], automated harvesters [41], etc. Although slightly different in concept, both applications—search and coverage—involve motion planning for tracking a distribution of information across the terrain. For purposes of area search, this terrain spatial distribution indicates probability of detection and usually exhibits high variability in both space and time as it dynamically responds to new information about the target’s state. In area coverage applications, on the other hand, the terrain distribution shows regions of interest and is normally near-uniform with possible occlusions.

A number of contributions in the area of robotic search and coverage decompose the exploration space to reduce problem complexity. Grid division methods of various geometries, such as Voronoi divisions [1]–[5], are commonly employed to accomplish this. While these methods work well, their scalability to more complex and larger terrains where

the number of discrete divisions increases, is a concern. In addition, existing methods plan paths that do not satisfy the robotic agents’ dynamics and thus are not feasible system trajectories. This raises the need for an additional step where the path is treated as a series of waypoints and the agent is separately controlled to visit them all [4], [19], [20]. This double-step process—first, path planning and then, robot control—might result in hard-to-accomplish maneuvers for the robotic system. Finally, decomposition methods often do not respond well to dynamically changing environments—for example when probability of detection across the workspace changes in response to incoming data—because grid updates can be computationally intensive. Therefore, most existing solutions only perform non-adaptive path planning for search and coverage offline—i.e., when the distribution of information is known and constant<sup>1</sup> . As opposed to this, the algorithm described in this paper does not require decomposition of the workspace, by representing probability of detection as a continuous function over the terrain. Furthermore, it performs online motion planning by reactively responding to changes in the terrain spatial distribution in real time, while taking into account the agent’s dynamics.

_Multi-agent Coordinated Coverage:_

The objective of multi-agent coverage control is to control the agents motion in order to collectively track a spatial probability-of-detection density function [43] across the terrain. Shared information is a necessary condition for coordination [44]. Several promising coverage control algorithms for mobile sensor networks have been proposed. In most cases, the objective is to control the agents to move to a static position that optimizes detection probability Φ, i.e., to compute and track the final states _x_ ζ( _t f_ ) that maximize the sum of � S(∥ _x_ − _x_ ζ( _t f_ )∥)Φ( _x_ ) _dx_ over all agents ζ where S indicates sensor performance. Voronoi-based gradient descent [45], [46] is a popular approach but it can converge to local maxima. Other approaches employ cellular decomposition [47], simulated annealing [48], game theory [49], [50] and ergodic dynamics [51] to achieve distributed coverage. The main drawback is that existing algorithms do not consider timedependent density functions Φ, so they are not suitable for realistic applications where probability of detection varies. Ergodic multi-agent coverage described in this paper differs from common coverage solutions in that it aims to control the agents so that the spatial statistics of their full trajectories—instead of solely their final states—optimize detection probability, i.e., the time-averaged integral _C_ ( _x_ ) = _t f_ −1 _t_ 0 � _t_ 0 _t f_<sup>δ[</sup><sup>_x_−</sup><sup>_x_ζ(</sup><sup>_t_)]</sup><sup>_dt_, where</sup> δ is the Dirac delta, matches the spatial distribution Φ( _x_ ) as _t f_ →∞. This means that if we capture a single snapshot of the agents’ ergodic motion, there is no guarantee that their current configuration will be maximizing the probability density. However, as time progresses the network of agents is bound to explore the terrain as extensively as possible by being ergodic with respect to the terrain distribution. An advantage of this approach compared to other coordinated coverage solutions, is that it can be performed online in order

> 1To overcome this issue when monitoring environments with changing distributions, an alternative solution is to control only the speed of the robotic agents over a predefined path [42].

to cover terrains with time-dependent (or sensed in real time) density functions.

## _B. Motion Planning for Target Localization_

Target localization<sup>2</sup> refers to the process of acquiring and using sensor measurements to estimate the state of a single or multiple targets. One of the main challenges involved with target localization is developing a sensor trajectory such that high information measurements are acquired. To achieve this, some methods perform information maximization (IM) [6]– [12], [52] usually by compressing an information metric (such as Fisher Information Matrix (FIM) [24], [53] and Bayesian utility functions [10]) to a scalar cost function (e.g., using the determinant [12], trace [11], or eigenvalue [54], [55] of the information matrix) and then generating trajectories that optimize this cost. The most general approaches to solving these problems involve numerical techniques [56], classical optimal control theory [6], and dynamic programming [34], [57], which tend to be either computationally intensive or application specific (e.g., consider only static and/or constant velocity targets). Compared to IM techniques [6]–[12], [52], the proposed algorithm explores an expected information density map by optimally improving ergodicity, thus being more time-efficient and more robust to the existence of local maxima in information. In addition, it allows tracking multiple moving targets without added complexity as opposed to most IM techniques that would need to plan a motion for each target separately. To overcome this issue with IM techniques, Dames et al. [58], [59] propose an estimation filter that estimates the targets’ density—instead of individual labeled targets—over time, thus rendering IM complexity independent of the number of targets. However, the proposed trajectory generation methodology relies on exhaustive search requiring discretization of the controls space.

Because IM techniques tend to exhibit prohibitive execution times for moving targets, alternative methods of diverse nature have been proposed for use in real-world applications. A noncontinuous grid decomposition strategy for planning parameterized paths for UAVs is proposed in [60] with the objective to localize a single target by maximizing the probability of detection when the target motion is modeled as a Markov process. Standoff tracking techniques are commonly used to control the agent to achieve a desired standoff configuration from the target usually by orbiting around it [26], [61], [62]. A probabilistic planning approach for localizing a group of targets using vision sensors is detailed in [63]. In [64], a UAV is used to track a target in constant wind considering control input constrains, but the planned path is predefined to converge to a desired circular orbit around the target. A rule-based guidance strategy for localizing moving targets is introduced in [65]. In [66], the problem of real-time path planning for tracking a single target while avoiding obstacles is addressed through a combination of methodologies. In general, as opposed to ergodic exploration, the above approaches focus

> 2While often “localization” refers to static targets and “tracking” is used for moving targets, here for consistency we will use the term “localization” to describe estimation of both static and moving targets.

on and are only applicable in special real-world situations and do not generalize directly to general multiple-target tracking situations. For a complete and extensive comparison of ergodic localization to other motion planning approaches, the reader is referred to [14].

In this paper, we use as an example the problem of bearingonly localization. Many real-world systems use angle-only sensors for target localization, such as submarines with passive sonar, mobile robots with directional radio antenna [67], and unmanned aerial vehicles (UAVs) using images from an optical sensor [68]. Bearing-only systems require some amount of maneuver to measure range with minimum uncertainty [6]. The majority of existing solutions for UAV bearings-only target motion planning, produce circular trajectories above the target’s estimated position [23], [69]. However, this solution is only viable if there is low uncertainty over the target’s position. In addition, if the target is moving, the operator may not know what the best vehicle path is. In this paper, this drawback is overcome by exploring an expected information density that is updated in real time while the targets are moving based on the current targets’ estimate.

_Cooperative Target Localization:_ The greatest body of work in the area of cooperative target localization is comprised by standoff tracking techniques. Vector fields [26], nonlinear feedback [70] and nonlinear model predictive control [61] are some of the control methodologies that have been used for achieving the desired standoff configuration for a target. The motion of the robotic agents is coordinated in a geometrical manner: two robotic agents orbit the target at a nominal standoff distance and maintain a specified angular separation; when more agents are considered, they are controlled to achieve a uniform angular separation on a circle around the target. A dynamic programming technique that minimizes geolocation error covariance is proposed in [71]. However, the solution is not generalizable to multiple robotic agents and targets. The robots are controlled to seek informative observations by moving along the gradient of mutual information in [52]. The main concern in using these strategies is scalability to multiple targets, as the robots are separately controlled to fly around each single target [72]. To overcome this issue, we propose an algorithm that tracks a non-parameterized information density across the terrain instead of individual targets independently, thus being completely decoupled from the estimation process and the number of targets.

## _C. Ergodic Control Algorithms_

There are a few other algorithms that perform ergodic control in the sense that they optimize the ergodicity metric in (5). Mathew and Mezi´c in [73] derive analytic ergodic control formulas for simple linear dynamics (single and double integrator) by minimizing the Hamiltonian [74] in the limit as the receding time horizon goes to zero. Although closed-form, their solution is not generalizable to arbitrary nonlinear system dynamics and it also augments the state vector to include the coefficients difference so that the final system dimensionality is nominally infinite. Miller et al. [75] propose an open-loop trajectory optimization technique using a finite-time horizon.

TABLE I

List of Variables

|**Symbol**|**Description**|**Symbol**|**Description**|**Symbol**|**Description**|
|---|---|---|---|---|---|
|_x_|system dynamic states|_J_E|receding-horizon ergodic cost|_u_<sup>∗</sup><br>_s_|schedule of candidate infinitesimal actions|
|_u_|system inputs|_t_<sup>_erg_</sup><br>0|initial time of ergodic exploration|_Merg_|ergodic memory|
|_n_|number of dynamic states|_ts_|algorithm sampling time|_N_|number of agents on the field|
|_m_|number of system inputs|_Q_|weight on ergodic cost|ζ|agents performing exploration|
|ν|number of ergodically explored states (ν≤_n_)|_R_|weight on control effort|_M_|number of single-target coordinates|
|_Li_|_i_-th dimension of search domain|ρE|ergodic costate/adjoint|α|single-target parameters to be estimated|
|Φ(·)|spatial distribution on the search domain|α_d_|desired rate of change|_z_|sensor measurement|
|φ_k_|Fourier coefficients of Φ(·)|_u_<sup>_nom_</sup>|nominal control|µ|number of sensor measured quantities|
|_c_<sup>_i_</sup><br>_k_|Parameterized trajectory spatial statistics at time step _ti_|_u_<sup>∗</sup><br>_i_ <sup>(</sup><sup>_t_),</sup><sup>_x_∗</sup><br>_i_ <sup>(</sup><sup>_t_)</sup>|open-loop control and state trajectories at time step _ti_|Υ(·)|deterministic sensor measurement model|
|_K_|highest order of Fourier coefficients|_u_<sup>_def_ </sup>(_t_),_x_<sup>_def_ </sup>(_t_)|default control and resulting state trajectory|I|Fisher Information matrix|
|_k_|set of ν coefficient indices {_k_1,_k_2, ...,_k_ν}|¯_xcl_|closed-loop state trajectory|Σ|covariance of measurement model|
|_Fk_|_k_-th Fourier basis function|_uA_, λ_A_, τ_A_|magnitude, duration and application time of action _A_|Φ(·)|expected information matrix|
|_T_|open-loop time horizon|CE|cost contractive constraint|F(·)|target dynamics|


This algorithm is ideal for generating optimal ergodic solutions with a prescribed time window. However, it exhibits relatively high computational cost that does not favor real-time algorithm application in a receding-horizon format. This approach has been used for offline receding-horizon exploration of unknown environments [15] and localization of a single static target [14], [16] in cases where real-time control is not imperative. De La Torre et al. [76] propose a stochastic differential dynamic programming algorithm for ergodic exploration in the presence of stochastic sensor dynamics. The ergodic control algorithm in this paper differs from these existing approaches in that it employs hybrid systems theory to perform ergodic exploration fast, in real time, while adaptively responding to changes in the information distribution as required for tracking moving targets.

## III. Ergodicity metric

For area coverage and target localization using ergodic theory, the objective is to control an agent so that the amount of time spent in any given area of a specified search domain is proportional to the integral of a spatial distribution over that same domain. This section describes an ergodicity metric that satisfies this objective.

Consider a search domain that is a bounded ν-dimensional workspace Xν ⊂ R<sup>ν</sup> defined as [0, _L_ 1] × [0, _L_ 2] × ... × [0, _L_ ν] with ν ≤ _n_ , where _n_ is the total number of the system dynamic states. If _s_ ∈X<sup>ν</sup> denotes a point in the search domain, the spatial distribution over the search domain is denoted as Φ( _s_ ) : X<sup>ν</sup> → R, and it can represent probability of detection in search area coverage operations, such as search-and-rescue, surveillance, inspection etc. or expected information density in target localization tasks as in Section V. The spatial statistics of a trajectory _x_ ν( _t_ ) are quantified by the percentage of time spent in each region of the workspace as


the distribution Φ( _s_ ), we need to choose a norm on the difference between the distributions Φ( _s_ ) and _C_ ( _s_ ). As in [14], we quantify the difference between the distributions, i.e., the _distance from ergodicity_ , using the sum of the weighted squared distance between the Fourier coefficients φ _k_ of Φ( _s_ ), and the coefficients _ck_ of the distribution _C_ ( _s_ ) representing the time-averaged trajectory. In particular, the Fourier coefficients φ _k_ and _ck_ are calculated respectively as


and


where _Fk_ is a Fourier basis function, as derived in [73], and _T_ is the open-loop time horizon. Here, we use the following choice of basis function:


where _k_ ∈K is a set of ν coefficient indices { _k_ 1, _k_ 2, ..., _k_ ν} with _ki_ ∈ N so that K = { _k_ ∈ N<sup>ν</sup> : 0 ≤ _ki_ ≤ _K_ }, _K_ ∈ N is the highest order of coefficients calculated along each of the ν dimensions, and _hk_ is a normalizing factor [73]. It should be noted, however, that any set of basis functions that is differentiable in the state and can be evaluated along the trajectory can be used in the derivation of the ergodic metric. Using the above, the ergodic metric on _x_ ν ∈X<sup>ν</sup> is defined as in [14], [73], [75]


with Λ _k_ = (1+||1 _k_ ||<sup>2</sup> )<sup>_s_and</sup><sup>_s_=</sup><sup><u>ν+</u></sup> 2<sup><u>1</u>,whichplaceslargerweighton</sup> lower frequency information so that when _K_ →∞ the series converges.

where δ is the Dirac delta. We use the distance from ergodicity between the spatial statistics of the time-averaged trajectory and the terrain spatial distribution as a metric. To drive the spatial statistics of a trajectory _x_ ν( _t_ ) to match those of

IV. Receding-horizon ergodic exploration

## _A. Algorithm Derivation_

We shall consider nonlinear control affine systems with input constraints such that


i.e., systems that can be nonlinear with respect to the state vector, _x_ : R →X, but are assumed to be linear (or linearized) with respect to the control vector, _u_ : R →U. The state will sometimes be denoted as _t_ �→ _x_<sup>�</sup> _t_ ; _x_ ( _ti_ ), _u_ (·)<sup>�</sup> when we want to make explicit the dependence on the initial state (and time), and corresponding control signal. Using the metric (5), receding-horizon ergodic control must optimally improve the following cost at each time step _ti_ :


where _t_ 0<sup>_erg_</sup> is the user-defined initial time of ergodic exploration, _x_ ∈X<sup>ν</sup> and _Q_ ∈ R weights the ergodic cost against control effort weighted by _R_ in (13). Henceforth, for brevity we refer to the trajectory of the set of states to be ergodically explored as _x_ ( _t_ ) instead of _x_ ν( _t_ ), although it should be clear that the ergodically explored states might or might not be all the states of the system dynamics (i.e., ν ≤ _n_ ).

To understand the challenges of optimizing (7), we distinguish between the dynamic states of the controlled system, _x_ ∈ R<sup>_n_</sup> —e.g., the 12 states denoting position and heading, and their velocities, in quadrotor dynamics—and the information states _ck_ ( _x_ (·)) in (3), i.e., the parameterized time-averaged statistics of the followed trajectory over a finite time duration. The main difficulty in optimizing ergodicity is that the ergodic cost functional in (7) is non-quadratic and does not follow the Bolza form—consisting of a running and terminal cost [77]—with respect to the dynamic states. To address this, infinite-dimensional trajectory optimization methods that are independent of the cost functional form have been employed [14] to optimize ergodicity. However, the computational cost of such iterative methods is prohibitive for real-time control in a receding-horizon approach. Another method involves change of coordinates so that the cost functional is rendered quadratic with respect to the information states parameterized by Fourier coefficients. This allows the use of traditional optimal control approaches e.g., LQR, DDP, SQP etc. (see for example [76]). However, this approach entails optimization over an extended set of states (the number of parameterized information states is usually significantly larger than the dynamic states) which inhibits real-time execution. In addition, and perhaps more importantly, defining a running cost on the information states results in unnecessarily repetitive integration of the dynamic state trajectories. To avoid this, an option would be to optimize a terminal cost only, but this proves problematic in establishing

stability of Model Predictive Control (MPC) algorithms (see [78]).

To overcome the aforementioned issues, we seek to formulate an algorithm that a) computes control actions that guarantee contraction of the ergodic cost at each time step b) naturally uses current sensor feedback to compute controls fast, in real time. For these reasons, we choose to frame the control problem as a hybrid control problem, similarly to Sequential Action Control (SAC) in [79], [80]. By doing this, we are able to formulate an ergodic control algorithm that is rendered fast enough for real time operation—as opposed to traditional model predictive control algorithms that are usually computationally expensive [81]—for two main reasons: a) a single control action is calculated at every time step using a closed-form algebraic expression and b) this control action aims to optimally improve ergodicity (instead of optimizing it) by an amount that guarantees stability with respect to _x_ and _ci_ .

**Algorithm 1** Receding-horizon ergodic exploration (RHEE)

**_Inputs:_** initial time _t_ 0, initial state _x_ 0, terrain spatial distribution Φ( _x_ ), ergodic initial time _t_ 0<sup>_erg_,finaltime</sup><sup>_t f_</sup> **_Output:_** closed-loop ergodic trajectory _x_ ¯ _<u>cl</u>_ : [ _t_ <u>0,</u> _t f_ <u>] →X</u>

**Define** ergodic cost weight _Q_ , highest order of coefficients _K_ , control weight _R_ , search domain bounds { _L_ 1, ..., _L_ ν}, sampling time _ts_ , desired rate of change α _d_ , time horizon _T_ .

**Initialize** nominal control _u_<sup>_nom_</sup> , step _i_ = 0.

■ Calculate φ _k_ using (2).

- While _ti_ < _t f_

- Solve open-loop problem PE( _ti_ , _xi_ , _T_ ) to get _u_<sup>∗</sup> _i_<sup>:</sup>

   - 1) Simulate system (6) for _t_ ∈ [ _ti_ , _ti_ + _T_ ] under _u_<sup>_de f_</sup> _i_ to get _x_ ( _t_ ).

   - 2) Simulate (12) for _t_ ∈ [ _ti_ , _ti_ + _T_ ].

   - 3) Compute _u_<sup>∗</sup> _s_<sup>using(14).</sup>

   - 4) Determine action application time _tA_ and value _uA_ by minimizing (15).

   - 5) Determine action duration λ _A_ using the line search process in Section IV-A4 and the condition in (9) with CE in (19).

- Apply _u_<sup>∗</sup> _i_<sup>to(6)for</sup><sup>_t_∈[</sup><sup>_ti_,</sup><sup>_ti_+</sup><sup>_ts_]toget</sup><sup>_x_¯</sup><sup>_cl_∀</sup><sup>_t_∈[</sup><sup>_ti_,</sup><sup>_ti_+</sup><sup>_ts_].</sup>

- □ Define _ti_ +1 = _ti_ + _ts_ , _xi_ +1 = _x_ ¯ _cl_ ( _ti_ +1).

□ _i_ ← _i_ + 1

end while

An overview of the algorithm is given in Algorithm 1. Once the Fourier coefficients φ _k_ of the spatial distribution Φ( _x_ ) have been calculated, the algorithm follows a recedinghorizon approach; controls are obtained by repeatedly solving online an open-loop ergodic control problem PE every _ts_ seconds (with sampling frequency 1/ _ts_ ), every time using the current measure of the system dynamic state _x_ . The following definitions are necessary before introducing the open-loop problem.

**Definition 1.** _An action A is defined by the triplet consisting of a control’s value, uA_ ∈U _, application duration,_ λ _A_ ∈ R<sup>+</sup> _and application time,_ τ _A_ ∈ R _, such that A_ := { _uA_ , λ _A_ , τ _A_ } _._


<!-- Start of picture text -->
Compute optimal<br>action schedule<br>Feedback Predict Open-loop Determine<br>problem and<br>System<br>Determine action<br>duration<br><!-- End of picture text -->

constraint on sequential open-loop costs, as in (20), in order to show stability.

The following proposition is necessary before going though the steps for solving PE.

**Proposition 1.** _Consider the case where the system_ (6) _evolves according to default control dynamics f_<sup>�</sup> _t_ , _x_ ( _t_ ), _u_<sup>def</sup> _i_<sup>(</sup><sup>_t_)�</sup><sup>_,and_</sup> _action uA is applied at time_ τ _(dynamics switch to f_<sup>�</sup> _t_ , _x_ ( _t_ ), _uA_ ) _) for an infinitesimal duration_ λ → 0 _before switching back to default control. In this case, the ergodic mode insertion gradient_ ∂∂λ _J_ <u>E</u> _evaluated at t_ = τ _measures the first-order sensitivity of the ergodic cost_ (7) _to infinitesimal application of control action uA and is calculated as_

Fig. 1. An overview of the ergodic control process. One major difference between the proposed ergodic control algorithm and traditional MPC approaches is that the open-loop problem can be solved without employing nonlinear programming solvers [82] by using hybrid systems theory. In order to solve (8), the algorithm follows four steps as illustrated above.


**Definition 2.** _Nominal control u_<sup>nom</sup> : R →U _, provides a nominal trajectory around which the algorithm provides feedback. When applying ergodic control as a standalone controller, u_<sup>nom</sup> (·) _is either zero or constant. Alternatively, u_<sup>nom</sup> (·) _may be an optimized feedforward or state-feedback controller._

_with_


The open-loop problem PE that is solved in each iteration of the receding horizon strategy can now be defined as follows<sup>3</sup> .

Note that the open loop problem PE in (8) only requires that the cost _J_ E is decreased by a specific amount CE (at minimum), instead of maximizing the cost contraction. This allows us to quickly compute a solution, while still achieving stability, following the steps listed in the following.


_2) Compute optimal action schedule u_<sup>∗</sup> _s_<sup>(·)</sup><sup>_:_Inthisstep,</sup> we compute a schedule _u_<sup>∗</sup> _s_<sup>: [</sup><sup>_ti_,</sup><sup>_ti_+</sup><sup>_T_] →R</sup><sup>_m_whichcontains</sup> candidate infinitesimal actions. Specifically, _u_<sup>∗</sup> _s_<sup>(·) contains can-</sup> didate action values and their corresponding application times, but assumes λ → 0<sup>+</sup> for all. The final _uA_ and τ _A_ will be selected from these candidates in step three of the solution process such that _uA_ = _u_<sup>∗</sup> _s_<sup>(τ</sup><sup>_A_),whileafinitedurationλ</sup><sup>_A_will</sup> be selected in the final step. The optimal action schedule _u_<sup>∗</sup> _s_<sup>(·)</sup> is calculated by minimizing

where CE is a quantity that guarantees stability (see Section IV-B) and _u_<sup>_de f_</sup> _i_ and _xi_<sup>_def_</sup> are defined below.

**Definition 3.** _Default control u_<sup>def</sup> _i_ : [ _ti_ , _ti_ + _T_ ] →U _, is defined as_


with _u_<sup>_de f_</sup> 0<sup>(·) ≡</sup><sup>_u_</sup> 0<sup>_nom_</sup> (·), _u_<sup>∗</sup> _i_ −1 : [ _ti_ −1, _ti_ −1 + _T_ ] →U the output of PE( _ti_ −1, _xi_ −1, _T_ ) from the previous time step _i_ − 1— corresponding to _xi_<sup>∗</sup> −1<sup>(·)—and</sup><sup>_ts_=</sup><sup>_ti_−</sup><sup>_ti_−1thesampling period</sup> (Fig. 1). The system trajectory corresponding to application of default control will be denoted as _x_<sup>�</sup> _t_ ; _x_ ( _ti_ ), _u_<sup>_def_</sup> (·)<sup>�</sup> or _x_<sup>_def_</sup> (·) for brevity.


where the quantity<sup>∂</sup> ∂λ<sup>_J_</sup><sup><u>E</u>(·)(seeProposition1),calledthemode</sup> insertion gradient [83], denotes the rate of change of the cost with respect to a switch of infinitesimal duration λ in the dynamics of the system. In this case, _dJd_ λE<sup>(·)showshowthe</sup> cost will change if we introduce a single infinitesimal switch from _f_<sup>�</sup> _t_ , _xi_<sup>_def_</sup> ( _t_ ), _u_<sup>_def_</sup> _i_ ( _t_ )<sup>�</sup> to _f_<sup>�</sup> _t_ , _xi_<sup>_def_</sup> ( _t_ ), _us_ ( _t_ )<sup>�</sup> at some point in the time window [ _ti_ , _ti_ + _T_ ]. The parameter α _d_ ∈ R<sup>−</sup> is user specified and allows the designer to influence how aggressively each action value in the schedule _u_<sup>∗</sup> _s_<sup>(</sup><sup>_t_)improvesthecost.</sup>

The structure of _u_<sup>∗</sup> _i_<sup>(</sup><sup>_t_)in(8)isadesignchoicethatallows</sup> us to compute a single control action _A_ , since _u_<sup>_def_</sup> _i_ ( _t_ ) is known at each time step _ti_ . As pointed out in the second paragraph of Section IV-A, this single-action control problem renders the algorithm fast enough for real-time execution. Moreover, the structure of default control _u_<sup>_def_</sup> _i_ ( _t_ ) in (10) indicates that the algorithm stores actions calculated in the previous time steps (included in _u_<sup>∗</sup> _i_ −1<sup>(</sup><sup>_t_)). By defining default control this way,</sup> and thus storing past actions, we are able to rewrite (9) as a

Based on the evaluation of the dynamics (6), and (12) completed in the prediction step (Section IV-A1), minimization

> 3From now on, subscript _i_ will denote the _i_ -th time step, starting from _i_ = 0.

of (13) leads to the following closed-form expression for the optimal action schedule:

_u_<sup>∗</sup> _s_<sup>(</sup><sup>_t_) = (Λ +</sup><sup>_RT_)−1 �Λ</sup><sup>_udef_</sup> _i_ ( _t_ ) + _h_<sup>�</sup> _t_ , _xi_<sup>_def_</sup> ( _t_ )<sup>�</sup><sup>_T_</sup> ρE( _t_ ) α _d_ �, (14) where Λ ≜ _h_<sup>�</sup> _t_ , _xi_<sup>_def_</sup> ( _t_ )<sup>�</sup><sup>_T_</sup> ρE( _t_ )ρE( _t_ )<sup>_T_</sup> _h_<sup>�</sup> _t_ , _xi_<sup>_def_</sup> ( _t_ )<sup>�</sup> . The infinitesimal action schedule can then be directly saturated to satisfy any min/max control constraints of the form _umin,k_ < 0 < _umax,k_ ∀ _k_ ∈{1, . . . , _m_ } such that _u_<sup>∗</sup> _s_<sup>∈Uwithout</sup> additional computational overhead (see [79] for proof).

_3) Determine application time_ τ _A (and thus uA value):_ Recall that the curve _u_<sup>∗</sup> _s_<sup>(·)providesthevaluesandapplication</sup> times of possible infinitesimal actions that the algorithm could take at different times to optimally improve system performance from that time. In this step the algorithm chooses one of these actions to apply, i.e., chooses the application time τ _A_ and thus an action value _uA_ such that _uA_ = _u_<sup>∗</sup> _s_<sup>(τ</sup><sup>_A_).Todothat,</sup> _u_<sup>∗</sup> _s_<sup>(·)issearchedforatimeτ</sup><sup>_A_thatminimizes</sup>


Notice that the cost (15) is actually the ergodic mode insertion gradient evaluated at the optimal schedule _u_<sup>∗</sup> _s_<sup>(·).Thus,mini-</sup> mization of (15) is equivalent to selecting the infinitesimal action from _u_<sup>∗</sup> _s_<sup>(·)thatwillgeneratethegreatestcostreduction</sup> relative to only applying default control.

_4) Determine control duration_ λ _A:_ The final step in synthesizing an ergodic control action is to choose how long to act, i.e., a finite control duration λ _A_ , such that condition (9) is satisfied. From [83], [84], there is a non-zero neighborhood around λ → 0<sup>+</sup> where the mode insertion gradient models the change in cost in (9) to first order, and thus, a finite duration λ _A_ exists that guarantees descent. In particular, for _finite_ durations λ in this neighborhood we can write


Then, a finite action duration λ _A_ can be calculated by employing a _line search_ process [84].

After computing the duration λ _A_ , the control action _A_ is fully specified (it has a value, an application time and a duration) and thus the solution _u_<sup>∗</sup> _i_<sup>(</sup><sup>_t_)ofproblemPEhasbeen</sup> determined. By iterating on this process (Section IV-A1 until Section IV-A4), we rapidly synthesize piecewise continuous, input-constrained ergodic control laws for nonlinear systems.

The Receding-Horizon Ergodic Exploration (RHEE) process for a dynamically varying Φ( _x_ ) is given in Algorithm 2. The re-initialization of RHEE when a new Φ( _x_ ) is available serves two purposes: first, it allows for the new coefficients φ _k_ to be calculated<sup>4</sup> and second, it allows the update of the

> 4This corresponds to the general case when the distribution time evolution is unknown. If, however, Φ( _x_ ) is a time-varying distribution with known evolution in time, we can pre-calculate the coefficients φ _k_ offline to reduce the computational cost further.

## **Algorithm 2** Reactive RHEE for varying Φ( _x_ )

|**Define** ergodic memory _Merg_, distribution sampling time _t_φ.|
|---|
|**Initialize** current time _tcurr_, current state _xcurr_.|
|While _tcurr_ <∞|
|1) Receive/compute current Φ_curr_(_x_).<br>2) _t_<sup>_erg_</sup><br>0<br>←_tcurr_−_Merg_|
|3) _t final_ ←_tcurr_+_t_φ|
|4) ¯_xcl_ =_RHEE_(_tcurr_,_xcurr_,_t_<sup>_erg_</sup><br>0 <sup>,</sup><sup>_tfinal_, Φ</sup><sup>_curr_(</sup><sup>_x_))</sup>|
|5) _tcurr_ ←_tcurr_+_t_φ|
|6) _xcurr_ = ¯_xcl_(_t final_)|
|end while|


ergodic initial time _t_ 0<sup>_erg_.</sup>

The ergodic initial time _t_ 0<sup>_erg_</sup> is particularly important for the algorithm performance because it regulates how far back in the past the algorithm should look when comparing the spatial statistics of the trajectory (parameterized by _ck_ ) to the input spatial distribution (parameterized by φ _k_ ). If the spatial distribution is regularly changing to incorporate new data (for example in the case that the distribution represents expected information density in target localization as we will see in Section V), it is undesirable for the algorithm to use state trajectory data all the way since the beginning of exploration. At the same time, “recently” visited states must be known to the algorithm so that it avoids visiting them multiple times during a short time frame. To specify our notion of “recently” depending on the application, we use the parameter _Merg_ in Algorithm 2 which we call “ergodic memory” and simply indicates how many time units in the past the algorithm has access to, so that it is _t_ 0<sup>_erg_</sup> = _t_ 0 − _Merg_ every time RHEE is re-initialized at time _t_ 0.

The C++ code for both Algorithms 1 and 2 is available online at github.com/MurpheyLab.

_a) Remarks on computing c_<sup>_i_</sup> _k_<sup>_:_The cost</sup><sup>_J_Ein (7) depends</sup> on the full state trajectory from a defined initial time _t_ = _t_ 0<sup>_erg_</sup> ≤ _ti_ in the past (instead of _ti_ as in common tracking objectives) to _t_ = _ti_ + _T_ , which could arise concerns with regard to execution time and computational cost. Here, we show how to compute _c_<sup>_i_</sup> _k_<sup>in a way that avoids integration over an infinitely increasing</sup> time duration as _ti_ →∞. To calculate trajectory coefficients _c_<sup>_i_</sup> _k_<sup>attimestep</sup><sup>_ti_with</sup><sup>_k_∈K,andthuscost</sup><sup>_J_E,noticethat:</sup>


<!-- Start of picture text -->
ti + T<br>1<br>c i k = Fk ( x ( t )) dt  = (17)<br>ti  +  T − t 0 erg �<br>t 0 erg<br>ti ti + T<br>1 1<br>= Fk ( x ( t )) dt + Fk ( x ( t )) dt<br>ti  +  T − t 0 erg � ti  +  T − t 0 erg �<br>t 0 erg ti<br>����������������������������������������������������������<br>c ¯ ( k i )<br>where recursively<br>ti<br>0 1<br>c ¯ k ( i ) = ti −1 +  T − terg c ¯ k ( i −1) + Fk ( x ( t )) dt<br>ti  +  T − t 0 erg ti  +  T − t 0 erg �<br>ti −1<br>∀ i  ≥ 1, k  ∈K with c ¯ (0) k = 0.<br><!-- End of picture text -->

Therefore, only the current open-loop trajectory _x_ ( _t_ ) for all _t_ ∈ [ _ti_ , _ti_ + _T_ ] and a set of ( _K_ + 1)<sup>ν</sup> coefficients _c_ ¯<sup>(</sup> _k_<sup>_i_)</sup> ∈ R are needed for calculation of _c_<sup>_i_</sup> _k_<sup>andthus</sup><sup>_J_Eatthe</sup><sup>_ith_time</sup> step. Coefficients _c_ ¯<sup>(</sup> _k_<sup>_i_)∈Rcanbeupdatedattheendofthe</sup><sup>_ith_</sup> time step and stored for use in the next time step at _ti_ +1. This provides the advantage that although the cost depends on an integral over time with an increasing upper limit, the amount of stored data needed for cost calculation does not increase but remains constant as time progresses.

## _B. Stability analysis_

In this section, we establish the requirements for ergodic stability of the closed-loop system resulting from the recedinghorizon strategy in Algorithm 1. To achieve closed-loop stability for Algorithm 1, we apply a contractive constraint [85]– [88] on the cost. For this reason, we define CE from the openloop problem (8) as follows.

**Definition 4.** _Let_ Q _be the set of trajectories x_ (·) : R →X _in_ (6) _and_ Q _d_ ⊂Q _the subset that satisfies ck_ ( _x_ (·)) − φ _k_ = 0 _for all k. Suppose L_ ( _x_ (·), _u_ , _t_ ) : Q × R<sup>_m_</sup> × R → R _is defined as follows:_


_where ck_ ( _x_ (·), _t_ ) = _t_ −1 _t_ 0<sup>_<u>erg</u>_</sup> � _t_ 0<sup>_erg_</sup> _t_<sup>_Fk_(</sup><sup>_x_(</sup><sup>_s_))</sup><sup>_dsdenotetheFourier-_</sup> _parameterized spatial statistics of the state trajectory up to time t. Through simple computation, we can verify that L_ ( _xd_ (·), 0, ·) = 0 _when xd_ (·) ∈Q _d. Then, the ergodic openloop problem improves the ergodic cost at each time step by an amount specified by the condition_ (9) _with_ CE _defined as_


This choice of CE allows us to rewrite expression (9) of the open-loop problem, as a contractive constraint used later in the Proof of Theorem 1. Contractive constraints have been widely used in the MPC literature to show closed-loop stability as an alternative to methods relying on a terminal (region) constraint [81], [89], [90]. Conditions similar to the contractive constraint used here (see (20)) also appear in terminal region methods [81], [89], [90], either in continuous or in discrete time, as an intermediate step used to prove closed-loop stability.

Next, we define stability in the ergodic sense<sup>5</sup> .

**Definition 5.** _Let_ X<sup>ν</sup> ⊂ R<sup>ν</sup> _be the set of states to be ergodically explored. The closed-loop solution x_ ν( _t_ ) : R →X<sup>ν</sup> _resulting from an ergodic control strategy applied on_ (6) _is ergodically stable if the di_ ff _erence C_ ( _x_ )−Φ( _x_ ) _for all x with C_ ( _x_ ) _defined in_ (1) _(see Section III) converges to a zero density function_ 0( _x_ ) _._

> 5Note how this definition differs from the definition of asymptotic stability about an equilibrium point as we now refer to stability of a motion instead of stability of a single point.

_Using Fourier parameterization as shown in equations_ (2) _and_ (3) _, this requirement is equivalent to ck_ ( _x_ ν) − φ _k_ ( _x_ ν) → 0 _for all k as t_ →∞ _._

The following assumptions will be necessary in proving stability.

**Assumption 1.** _The dynamics f in_ (6) _are continuous in u, piecewise-continuous in t, and continuously di_ ff _erentiable in x. Also, f is compact, and thus bounded, on any given compact sets_ X _and_ U _. Finally, f_ (·, 0, 0) = 0 _._

**Assumption 2.** _There is a continuous positive definite—with respect to the set_ Q _d—and radially unbounded function_ M : Q × R → R+ _such that L_ ( _x_ (·), _u_ , _t_ ) ≥M( _x_ (·), _t_ ) _for all u_ ∈ R<sup>_m_</sup> _._

Assumption 2 is necessary to show that the integral � _t_ 0<sup>_erg_</sup> _t_<sup>M(</sup><sup>_x_(·),</sup><sup>_s_)</sup><sup>_ds_isboundedfor</sup><sup>_t_→∞.Thisresultcanbe</sup> then used in conjunction with a well known lemma in [91]– [93] to prove convergence in the proof of the stability theorem that follows.

**Theorem 1.** _Let assumptions 1-2 hold for all time steps i. Then, the closed-loop system resulting from the recedinghorizon ergodic control strategy is ergodically stable in the sense that ck_ ( _x_ ν) − φ _k_ ( _x_ ν) → 0 _for all k as t_ →∞ _._

## _Proof._ Note that the ergodic metric (7) can be written as _J_ E =

B( _ti_ + _T_ , _x_ (·)) with B( _t_ , _x_ (·)) := _Q_<sup>�</sup> _k_ ∈K<sup>Λ</sup> _k ck_ ( _x_ (·), _t_ ) − φ _k_ � �2 with _ck_ ( _x_ (·), _t_ ) defined in Definition 4. Using this definition and converting _J_ E from Mayer to Lagrange form yields _J_ E = � _t_ 0<sup>_erg_</sup> _ti_ + _T L_ ( _x_ (·), _u_ , _t_ ) _dt_ with _L_ ( _x_ (·), _u_ , _t_ ) = _dtd_<sup>B(</sup><sup>_t_,</sup><sup>_x_(·))resultingin</sup> the expression in (18). Going back to Definition 4 and the ergodic open-loop problem (8) in Section IV-A, we note that condition (9) with CE in (19) is a contractive constraint applied in order to generate actions that sufficiently improve the cost between time steps. To see that this is true, one can rewrite (9) as


since from (10), _u_<sup>_de f_</sup> _i_ ( _t_ ) ≡ _u_<sup>∗</sup> _i_ −1<sup>(</sup><sup>_t_)in[</sup><sup>_ti_,</sup><sup>_ti_−1 +</sup><sup>_T_].Thiscontrac-</sup> tive constraint directly proves that the integral � _t_ 0<sup>_erg_</sup> _t_<sup>M(</sup><sup>_x_(·),</sup><sup>_s_)</sup><sup>_ds_</sup> is bounded for _t_ →∞, which, according to Barbalat’s lemma found, e.g., in [91]–[93], guarantees asymptotic convergence, i.e., that _x_ (·) →Q _d_ or equivalently that _ck_ ( _x_ (·)) − φ _k_ → 0 as _t_ →∞. □

## _C. Multi-agent ergodic exploration_

Assume we have _N_ number of agents ζ = 1, ..., _N_ , each with its own computation, collectively exploring a terrain to track an assigned spatial distribution Φ( _x_ ). Each agent ζ performs RHEE as described in Algorithm 1. At the end of each algorithm iteration _i_ (and thus every _ts_ seconds), each agent ζ communicates the Fourier-parameterized statistics of their exploration trajectories _c_<sup>_i_</sup> _k_ ,ζ<sup>uptotime</sup><sup>_ti_toalltheother</sup>

agents. By communicating this information, the agents have knowledge of the collective coverage up to time _ti_ and can use this to avoid exploring areas that have already been explored by other agents. This ensures that the exploration process is coordinated so that the spatial statistics of the combined agent trajectories collectively match the distribution.

To use this information, each agent ζ updates its trajectory coefficients _c_<sup>_i_</sup> _k_ ,ζ<sup>attime</sup><sup>_ti_toincludethereceivedcoefficients</sup> _c_<sup>_i_</sup> _k_<sup>−</sup> , _j_<sup>1from the previous algorithm iteration</sup><sup>_i_−1 so that now the</sup> collective agent coefficients **c**<sup>_i_</sup> _k_ ,ζ<sup>aredefinedtobe:</sup>


where _c_<sup>_i_</sup> _k_ ,ζ<sup>arethecoefficientsoftheagentζstatetrajectoryat</sup> time step _ti_ calculated as in (17), and _c_<sup>_i_</sup> _k_<sup>−</sup> , _j_<sup>1are the coefficients of</sup> the remaining agents state trajectories at the previous time step _ti_ −1 also calculated as in (17). So now, agent ζ computes the ergodic cost (7) at _ti_ based on all the agents’ past trajectories and Algorithm 1 is guaranteed to compute a control action that will optimally improve it. Note that expression (21) expands to:


with **c**<sup>0</sup> _k_ ,ζ<sup>=</sup> _ti_ + _T_ <u>1−</u> _t_ 0<sup>_<u>erg</u>_</sup> � _t_ 0<sup>_erg_</sup> _t_ 0+ _T Fk_ ( _x_ ζ( _t_ )) _dt_ where _x_ ζ( _t_ ) with ζ = 1, ..., _N_ is the agent ζ state trajectory. Therefore expression (21) calculates the combined statistics of the current agent’s trajectory _x_ ζ( _t_ ), ∀ _t_ ∈ [ _t_ 0<sup>_erg_,</sup><sup>_ti_+</sup><sup>_T_]andofthestatetrajectories</sup> that all the other agents have executed up to current time _ti_ and temporarily intend to execute from _ti_ (now) to _ti_ −1 + _T_ based on their open-loop trajectories at the previous time step _ti_ −1.

Note that if the states of two or more agents are identical, the matching agents motion degenerates to a single agent motion and the multi-ergodic control approach fails to take advantage of all agents’ control authority.

_Computational complexity and communication requirements:_ This multi-agent ergodic control process exhibits time complexity O(1) (i.e., the amount of time required for one algorithm cycle does not scale with _N_ ) because Algorithm 1 is executed by each agent in _parallel_ in a distributed manner. Computational complexity also remains constant for each agent (O(1), i.e., the total number of computer operations does not scale with _N_ ). However, each agent’s computational unit needs to communicate with a central transmitter/receiver through a (deterministic) communication channel with receiving capacity that scales linearly in _N_ (O( _N_ )) and with constant transmitting capacity (O(1)). In particular, at every time step _ti_ , each agent needs to receive ( _K_ + 1)<sup>ν</sup> coefficients corresponding to _c_<sup>_i_</sup> _k_<sup>−</sup> , _j_<sup>1,byeachoftheremaining</sup><sup>_N_−1agents.</sup>


<!-- Start of picture text -->
Agent 1<br>(N-1)(K+1) ν (K+1) ν<br>d.p. numbers per cycle d. p. numbers per cycle<br>HUB<br>Agent  N<br>Agent 2<br>Agent 3<br><!-- End of picture text -->

Fig. 2. Communication network for multi-agent ergodic exploration using a hub configuration. Agents are equipped with independent computational units for local control calculation but exchange information that may influence each other’s subsequent actions. The HUB is simply a network component and has no computational capacity. Assuming that a double precision (d.p.) number has 64 bits and an algorithm cycle completes in _ts_ seconds, the transmitting bit rate of each individual communication channel should be at least<sup><u>(</u></sup><sup>_K_+1)ν·64</sup> _ts_ bits/s and receiving bit rate equal or higher than ( _N_ − 1)<sup><u>(</u></sup><sup>_K_+1</sup> _ts_<sup><u>)ν·64</u></sup> bits/s.

In addition, each agent is responsible to transmit their own ( _K_ +1)<sup>ν</sup> coefficients to the rest of the robot network (see Fig. 2). Thus, assuming a constant highest order of coefficients _K_ and number of ergodic variables ν, transmitting capacity of each agent’s communication channel is constant while its receiving capacity scales linearly with _N_ . While, in this communication paradigm, we assumed a star network configuration (Fig. 2), note that a fully connected network can also be employed. In any case, the minimum amount of information needed by the team of agents for coordinated exploration is _N_ sets of ( _K_ +1)<sup>ν</sup> coefficients per algorithm cycle. Because of this requirement of collective data exchange between agents at each time step, multi-agent ergodic exploration can be characterized as semidistributed in that each agent executes RHEE (Algorithm 1) independently but shares information with the other agents after each algorithm cycle.

## V. Receding-horizon ergodic target localization

## _A. Expected Information Density_

Ergodic control for localization of static or moving targets is essentially an application of reactive RHEE in Algorithm 2 with the following specifics: 1) the agent takes sensor measurements every _tm_ seconds while exploring the distribution in Step 4, and 2) belief of targets’ state is updated online and used for computation of Φ( _x_ ) in Step 1.

We focus on the part of calculating Φ( _x_ ) (for now on referred to as Expected Information Density, EID) given the current targets belief and a known measurement model. It is important to point out that the following process for computing the EID depends only on the measurement model; the methodology for belief state representation and update can be arbitrary (e.g., Bayesian methods, Kalman filter, particle filter etc.) and does not alter the ergodic target localization process. The objective is to estimate the unknown parameters α ∈ R<sup>_M_</sup> describing the _M_ coordinates of a target. We assume

that a measurement **z** ∈ R<sup>µ</sup> is made according to a known measurement model


where Υ(·) is a function of sensor configuration and parameters, and δ represents zero mean Gaussian noise with covariance Σ, i.e., δ ∼N(0, Σ).

As in [14], we will use the Fisher Information Matrix (FIM) [94], [95] to calculate the EID. Often used in maximum likelihood estimation, Fisher information I( _x_ , α) is the amount of information a measurement provides at location _x_ for a given estimate of α. It quantifies the ability of a set of random variables, in our case measurements, to estimate the unknown parameters. For estimation of parameters α ∈ R<sup>_M_</sup> , the Fisher information is represented as a _M_ × _M_ matrix. Assuming Gaussian noise, the ( _i_ , _j_ )th FIM element is calculated as


where Υ(α, **x** ) : R<sup>_M_</sup> ×R<sup>_n_</sup> → R<sup>µ</sup> is the measurement model with Gaussian noise of covariance Σ ∈ R<sup>µ</sup> . Since the estimate of the target position α is represented as a probability distribution function _p_ (α), we take the expected value of each element of I( _x_ , α) with respect to the joint distribution _p_ (α) to calculate the expected information matrix, Φ _i_ , _j_ ( _x_ ). The ( _i_ , _j_ )th element of Φ _i_ , _j_ ( _x_ ) is then


To reduce computational cost, this integration is performed numerically by discretization of the estimated parameters on a grid and a double nested summation. Note that target belief _p_ (α) might incorporate estimates of multiple targets depending on the application. For that reason, this EID derivation process is independent of the number of targets and method of targets belief update.

In order to build a density map using the information matrix (25), we need a metric so that each state _x_ is assigned a single information value. We will use the following mapping:


The FIM determinant (D-optimality) is widely used in the literature, as it is invariant under re-parameterization and linear transformation [96]. A drawback of D-optimality is that it might result in local minima and maxima in the objective function, which makes optimization difficult when maximizing information. In our case though, local maxima do not pose an issue as our purpose is to approximate the expected information density using ergodic trajectories instead of maximizing it.

## _B. Remarks on Localization with Limited Sensor Range_

The efficiency of planning sensor trajectories by maximizing information metrics like the Fisher Information Matrix in (24) is highly dependent on the true target location [96]: if the true target location is known, the optimized trajectories

are guaranteed to acquire the most useful measurements for estimation; if not, the estimation and optimization problems must be solved simultaneously and there is no guarantee that useful measurements will be acquired especially when the sensor exhibits limited range.

A limited sensor range serves as an occlusion during localization, in that large regions are naturally occluded while taking measurements. Because of this, how we plan the motion of the agent according to the current target estimate is critical; if, at one point, the current target belief largely deviates from the true target position, the sensor might completely miss the actual target (out of range), never acquiring new measurements in order to update the target’s estimate. This would be a possible outcome if we controlled the agent to move towards maximum information (IM). In this section, we explain how receding-horizon ergodic target localization (Algorithm 2) with limited sensor range can overcome this drawback under a single assumption.

**Assumption 3.** _Let r_ ∈ R<sup>+</sup> _be the radius defining sensor range so that a sensor positioned at_ **_x_** _s_ ∈Xν _can only take measurements of targets whose true target location_ α _true_ ∈ R<sup>ν</sup> _satisfies_ ∥ **_x_** _s_ − α _true_ ∥ν < _r. An occlusion_ O _is defined as the region where no sensing occurs i.e.,_ O = { _xs_ ∈Xν : ∥ **_x_** _s_ − α _true_ ∥ν > _r_ } _. At all times tcurr_ < ∞ _in Algorithm 2, there is xq_ ∈Xν _that simultaneously satisfies_ ∥ **_x_** _q_ − α _true_ ∥ν < _r and_ Φ _curr_ ( _xq_ ) > 0 _, where_ Φ _curr_ ( _x_ )∀ _x_ ∈Xν _is the expected information density computed as in_ (26) _at time tcurr._

**Proposition 2.** _Let Assumption 3 hold. Also, let x_ ν(·) : [ _tcurr_ , ∞) →Xν _denote the exploration trajectory of an agent performing ergodic target localization (Algorithms 1 and 2) with expected information density_ Φ _curr_ ( _x_ )∀ _x_ ∈Xν _, equipped with a sensor of range r_ ∈ R _. Then, there will be time ts_ ∈ [ _tcurr_ , ∞) _where the agent’s state satisfies x_ ν( _ts_ ) ∈Xν\O _, so that new measurements are acquired and_ Φ _curr_ ( _x_ ) _is updated._

_Proof._ Due to Assumption 3, at time _tcurr_ there is _xq_ ∈Xν \ O that satisfies Φ _curr_ ( _xq_ ) > 0. According to Theorem 2 and Definition 5, it is _C_ ( _x_ ) − Φ _curr_ ( _x_ ) → 0 for all _x_ ∈Xν as _t_ →∞. Therefore, at some time _t_ ∈ [ _tcurr_ , ∞), we know that _C_ ( _xq_ ) = Φ _curr_ ( _xq_ ) > 0 that is equivalent to _t_ − _t_ <u>1</u> _curr_ � _tcurrt_<sup>δ[</sup><sup>_xq_−</sup><sup>_x_ν(τ)]</sup><sup>_d_τ > 0fromEq.(1).Thisleadstothe</sup> conclusion that _xq_ ∈ _x_ ν(·) which directly proves the proposition. □

Assumption 4—stating that information density is always non-zero in an arbitrarily small region around the true target— can be satisfied in various ways. For example, we can adjust the parameters of the estimation filter to achieve a sufficiently low convergence rate. Alternatively, in cases of high noise and variability, we can artificially introduce nonzero information values across the terrain so as to promote exploration as in the simulation and experimental examples.

## VI. Simulation Results

## _A. Ergodic Exploration and Coverage_

_1) Motivating example - Uniform area coverage with occlusions:_ In this first example, we control an agent to explore an

occluded environment in order to achieve a uniform probability of detection across a square terrain, using Algorithm 1. The shaded regions (occlusions) O comprise a circle and a rectangle in Fig. 3 and they exhibit zero probability of detection i.e., Φ( _x_ ) = 0∀ _x_ ∈O. Such situations can arise in vision-based UAV exploration with occlusions corresponding to shaded areas that limit visibility, or in surveillance by mobile sensors where the shaded regions can be thought of as areas where no sensor measurements can be made due to foliage. It is assumed that the agent has second-order dynamics with _n_ = 4 states _x_ = [ _x_ 1, _x_ 2, _x_ 3, _x_ 4], _m_ = 2 inputs _u_ = [ _u_ 1, _u_ 2], and _f_ ( _x_ , _u_ ) = [ _x_ 2, _u_ 1, _x_ 4, _u_ 2] in (6). Forcing saturation levels are set as _umin_ = −50 and _umax_ = 50.

Snapshots of the agent exploration trajectory is shown in Fig. 3. As time progresses from _t_ = 0 to _t_ = 60 the spacing between the trajectory lines is decreasing, meaning that the agent successfully and completely covers the square terrain by the end of the simulation. This is also reflected in the spatial statistics of the performed trajectory that eventually closely match the desired probability of detection. A similar example was used by Mathew and Mezi´c in [73] for evaluation of their ergodic control method that was specific to double integrator systems. Our results serve as proof of concept, showing that Algorithm 1—although designed to control complex nonlinear systems—can still handle simple systems efficiently and achieve full area coverage, as expected.

_2) Multi-agent aerial exploration:_ The previous example showed how RHEE can perform area coverage using the simple double-integrator dynamic model. Here and for the rest of this section, we will utilize a 12-dimensional quadrotor model to demonstrate the algorithm’s efficiency in planning trajectories for agents governed by higher-dimensional nonlinear dynamics. The search domain is two-dimensional with


<!-- Start of picture text -->
Ergodic trajectory on approximated Φ(x)<br>Receding-horizon<br>ergodic cost<br>10 4<br>10 3<br>Trajectory spatial statistics<br>10 2<br>10<br>0 20 40 60<br>0 - 20s 0 - 40s 0 - 60s Time (s)<br>0 1<br><!-- End of picture text -->

Fig. 3. Ergodic area coverage in an occluded environment (Algorithm 1 with time horizon _T_ = 0.1 _s_ and sampling time _ts_ = 0.02 _s_ ). White regions in Φ( _x_ ) (top row) indicate low to no probability of detection (occlusions), for example due to sensor failure or physical entities obscuring visibility. Note that occlusions are not obstacles that should be completely avoided. Bottom row shows the spatial statistics Φ<sup>_i_</sup> _x_<sup>(</sup><sup>_x_)ofthefollowedtrajectoryfrom</sup><sup>_t_=0</sup> to _t_ = _ti_ calculated as Φ<sup>_i_</sup> _x_<sup>(</sup><sup>_x_)=�</sup> _k_ ∈K �Λ _kcik_<sup>_Fk_(</sup><sup>_x_)�withν=2and</sup><sup>_K_=20.</sup> By the end of the simulation at _t_ = 60, the trajectory spatial statistics Φ<sup>60</sup> _x_<sup>(</sup><sup>_x_)</sup> closely match the initial terrain spatial distribution Φ( _x_ ), accomplishing the objective of ergodicity as expected. The ergodic cost (7) is shown to decrease on logarithmic scale over time. Small cost fluctuations result from numerical errors.

ν = 2. The quadrotor model [97]–[99] has 12 states ( _n_ = 12 in system (6)), consisting of the position [ _xq_ , _yq_ , _zq_ ] and velocity [˙ _xq_ , ˙ _yq_ , ˙ _zq_ ] of its center of mass in the inertial frame, and the roll, pitch, yaw angles [φ _q_ , θ _q_ , ψ _q_ ] and corresponding angular velocities [φ<sup>˙</sup> _q_ , θ<sup>˙</sup> _q_ , ψ<sup>˙</sup> _q_ ] in the body frame. Each of the 4 motors produces the force _ui_ , _i_ = 1, ..., 4 ( _m_ = 4 in (6)), which is proportional to the square of the angular speed, that is, _ui_ = _k_ ω<sup>2</sup> . Saturation levels are set as _umin_ = 0 and _umax_ = 12 in (6). Nominal control _u_<sup>_nom_</sup> _i_ from equation (10) in Algorithm 1 is a PD (proportional-derivative) controller that regulates the agent’s height to maintain a constant value.

We use five aerial vehicles to collectively explore a terrain based on a constant distribution of information. The resulting agent trajectories and corresponding spatial statistics are shown in Fig. 4. It is important to notice here that each agent is not separately assigned to explore a single distribution peak (as a heuristic approach would entail) but rather all agents are provided with the same spatial distribution as a whole and their motion is planned simultaneously in real time to achieve best exploration on the areas with highest probability of detection.

This simulation example was coded in C++ and executed at a Linux-based laptop with an Intel Core i7 chipset. Assuming that each quadrotor executes Algorithm 1 in parallel, the execution time of the 120 _s_ simulation is approximately ∼ 70 _s_ per quadrotor, running about two times faster than real time.

## _B. Ergodic Coverage and Target Localization_

In the following examples, we will use the 12-dimensional nonlinear quadrotor model from the previous section to perform motion planning for vision-based static and moving target localization with bearing-only sensing through a gimbaled camera that always faces in the direction of gravity. Representing the estimate of target’s position as a Gaussian probability distribution function, we use an Extended Kalman Filter (EKF) [100], [101] to update the targets’ position belief based on the sensor measurements. We use EKF because it is fast, easy to implement and regularly used in real-world applications but any other estimator (e.g., the Bayesian approaches in [102]) can be used instead with no change to the process of Algorithm 2. Note for example that reliable bearingsonly estimation with EKF cannot be guaranteed as previous results indicate [103], so it might be desirable to use a more specialized estimator.

It is assumed that the camera uses image processing techniques (e.g., [104]) to take bearing-only measurements, measuring the azimuth and elevation angles from current UAV position [ _xq_ , _yq_ , _zq_ ] to the detected target’s position [ _x_ τ, _y_ τ, _z_ τ]. The corresponding measurement model is **z** in (23) with


The measurement noise covariance is Σ = _diag_ {[0.1, 0.1]} in radians. As in the previous examples, a PD controller serves as nominal control, regulating UAV height _zq_ . The target transition model for EKF is expressed as α _i_ = F (α _i_ −1) + ϵ with ϵ representing zero mean Gaussian noise with covariance


<!-- Start of picture text -->
Ergodic trajectories on approximated Φ(x)<br><!-- End of picture text -->


<!-- Start of picture text -->
Ergodicity<br>240<br>220 Agent 1<br>Agent 2<br>200 Agent 3<br>180 Agent 4<br>Agent 5<br>160 Total<br>140<br>Trajectories spatial statistics 120<br>100<br>80<br>60<br>40<br>0 20 40 60 80 100 120<br>t=6s t=30s t=60s t=120s 0 1<br><!-- End of picture text -->


<!-- Start of picture text -->
Fig. 4. Multi-agent UAV exploration (each agent executes Algorithm 1 with trajectory coefficients calculated as in (21) with N = 2, time horizon T = 1.3 s<br>and sampling time ts = 0.1 s ). Five quadrotor models collectively explore a terrain to track a spatial distribution Φ( x ) (top row). Highest order of coefficients<br>is K = 12. Note that agents naturally avoid exploring the same region simultaneously and only return back to already visited areas when sufficient time<br>has passed. Bottom row shows the spatial statistics of the combined agent trajectories calculated as described in Fig. 3 caption. As expected, by the end<br>of simulation, the collective spatial statistics match closely the initial spatial distribution. Plot on the right shows the ergodicity measure of trajectories as<br>they evolve in time. Ergodicity of each agent’s trajectory at time t is calculated as � k {Λ k [ t − t 10 erg � t 0 erg t Fk ( x ζ ( s )) ds  − φ k ] 2 } for the ergodic trajectories x ζ ( t ) with<br>ζ = 1, ...,  N . Total ergodicity of the collective trajectories is calculated as � k {Λ k [ t − t 10 erg � t 0 erg t � Nj =1 Fk ( x j ( s )) ds  − φ k ]2}. A video representation of this exploration<br>process is available in the supporting multimedia files.<br>1<br>t=2s<br>t=4s t=15s t=25s t=35s t=45s<br>0<br>1 1 1<br>X<br>Y Z<br>0 0 -0.5<br>0 Time 45 0 Time 45 0 Time 45<br>Estimated X-Y-Z position over time<br>EID<br><!-- End of picture text -->

Fig. 5. Bearing-only localization of a moving target. Top: Top-view snapshots of the UAV trajectory (red curve) where the true target position (blue X-mark) and path (blue curve), and the estimated target position (green X-mark) are also illustrated. The quadrotor can acquire vision-based measurements with a limited range of view that is illustrated as a light red circle around the current UAV position. No prior behavior model of the target motion is available for estimation using EKF. The limited sensor range serves as an occlusion as it naturally occludes large regions while taking measurements. The highest order of coefficients is _K_ = 10. The quadrotor explores the areas with highest information to acquire useful measurements. Although the geometry of the paths is not predefined, the resulting trajectories follow a cyclic, swirling pattern around the true target position, as one would naturally expect — like in standoff tracking solutions for example [26]. Bottom: The target estimate (solid blue curve) is compared to the real target position (dashed blue curve) along with an illustration of the belief covariance (light blue area around estimated position) over time. The target belief converges to a normal spatial distribution with the mean at the true target position and low covariance. A video representation of this exploration process is available in the supporting multimedia files.

_C_ , i.e., ϵ ∼N(0, _C_ ). We assume that no prior behavior model of the target motion is available and thus the transition model is F (α _i_ −1) ≡ α _i_ −1. Importantly, the camera sensor has limited range of view, completely disregarding targets that are outside of a circle centered at the UAV position with constant radius (as depicted in Fig. 5).

_1) Bearing-only localization of a moving target with limited sensor range:_ Here, we demonstrate an example where a quadrotor is ergodically controlled to localize a moving target, with frequency of measurements _fm_ = 20Hz and frequency of EID update at _f_ φ = 10Hz. The 3D target position [ _x_ τ, _y_ τ, _z_ τ] is localized so that _M_ = 3. We assume that no


<!-- Start of picture text -->
1<br>0<br>t=1 t=2 t=3 t=5 t=7 t=10 t=14 t=26<br>UAV 1 1 target  2 targets  3 targets  2 targets  4 targets  5 targets<br>UAV 2 detected detected detected appear detected detected<br>EID<br><!-- End of picture text -->

Fig. 6. Multi-agent simultaneous exploration and targets localization. The problem of exploration vs exploitation is addressed by controlling two agents to localize detected targets while exploring for new undetected targets. The algorithm scales to multiple target localization without any modification, as it tracks a universal non-parametric information distribution instead of each target independently. For cleaner representation, only the UAV trajectories of the past 5 _s_ are shown in each snapshot. Highest order of coefficients is _K_ = 10. Mean and standard deviation of targets belief (not shown here) fluctuate in a pattern similar to the experimental results in Fig. 10. Light green and red circles around the current UAV positions indicate the camera range of view. Notice that the EID value is set at a middle level (gray color) in areas where no high information measurements can be taken from the already detected targets. This serves to promote exploration for more targets.

prior behavior model of the target motion is available and thus the transition model is _F_ (α _k_ −1) ≡ α _k_ −1 with covariance _C_ = _diag_ {[0.001, 0.001, 0.001]} (i.e modeled as a diffusion process). Top-view snapshots of the UAV motion are shown in Fig. 5. The agent detects the target without prior knowledge of its position, whereafter it closely tracks the target by applying Algorithm 2 to adaptively explore a varying expected information density Φ( _x_ ). Although the geometry of the paths is not predefined, the resulting trajectories follow a cyclic, swirling pattern around the true target position, as one might expect.

This simulation example was coded in C++ and executed at a Linux-based laptop with an Intel Core i7 chipset. The execution time of the 45 _s_ simulation is approximately ∼ 25 _s_ . This result is representative of the algorithm’s computational cost and execution time, because it involves a high-dimensional, nonlinear system. Localization is slower than pure exploration, mainly because it requires calculation of the expected information density every _t_ φ seconds using the expressions (24), (25) and (26).

_2) Multi-agent simultaneous terrain exploration and target localization:_ This simulation example is designed to demonstrate search for undetected targets (exploration) and localization of detected moving targets simultaneously, using two agents. A random number of targets must be detected (exploration) and tracked (target localization) by two UAVs. Note that here we do not address the issue of cooperative sensing filters [105] for multiple sensor platforms: instead, we use a centralized Extended Kalman Filter for simplicity but any filter that provides an estimate of the target’s state can be employed instead.

Top-view snapshots of the multi-agent exploration trajectories are given in Fig. 6. At _t_ = 0 when 3 targets are present in the terrain but none of them have been detected by the agents, the EID is a uniform distribution across the workspace. Information density is set at Φ( _x_ ) = 0.5 for all _x_ (gray coloring). By _t_ = 5 all present (three) targets have been detected and the EID map is computed based on Fisher Information using expressions (24), (25) and (26). Information density is still set at a middle level (instead of zero) in areas


Fig. 7. (a) The `sphero SPRK` robot is shown in the experimental setup. The internal mechanism shifts the center of mass by rolling and rotating within the spherical enclosure. RGB LEDs on the top of the `sphero SPRK` are utilized to track the odometry of the robot through a webcam using OpenCV for motion capture. The Robot Operating System (ROS, available online [106]) is used to transmit and collect data at 20 Hz. A projection (b) is used to project the targets onto the experimental floor shown in (c).

where information of target measurements is zero. This serves to promote exploration in addition to localization. In this special case, the terrain spatial distribution Φ( _x_ ) is defined to encode both probability of detection (for the undetected targets) and expected information density (for the detected targets). At _t_ = 7 two more targets appear and by _t_ = 14 five targets have been detected. Here, we assume that no more than five targets are to be detected and thus, after the fifth target detection, the spatial distribution only encodes expected information density (note that Φ( _x_ ) = 0 for all _x_ where information from measurements is zero).

This simulation example was coded in C++ and executed at a Linux-based laptop with an Intel Core i7 chipset. Assuming that each quadrotor executes Algorithm 1 in parallel, the execution time is approximately ∼ 30 _s_ per quadrotor.

## VII. Experimental Results

We perform two bearing-only target localization experiments using a `sphero SPRK` robot [17] in order to verify realtime execution of Algorithm 1 and showcase the robustness of the algorithm in bearing-only localization. In addition to the robot, the experimental setup involves an overhead projector and a camera, and is further explained in Fig. 7. The overhead camera is used to acquire sensor measurements


<!-- Start of picture text -->
Time to localization of first target Robot trajectories across trials<br>80<br>60 1 2 3 4 5<br>40<br>20 6 7 8 9 10<br>Time to localization of second target 11 12 13 14 15<br>80<br>60 16 17 18 19 20<br>40 a<br>20 Distance from<br>true target position<br>0.6<br>Relative time between<br>first- and second-target localizations<br>80<br>60<br>40 0 criterionSuccess<br>20<br>0 Time (s) 50<br>c b<br>% of trials 0s-20s 20s-40s<br>% of trials 20s-40s 80s-100s<br>0s-20s 40s-60s 60s-80s<br>% of trials<br>0s-20s 20s-40s 40s-60s 60s-80s 80s-100s<br><!-- End of picture text -->

Fig. 8. Twenty trials of localizing 2 random targets using the `sphero SPRK` robot at a 1m×1m terrain with simulated limited sensor range of 0.2m. a) Top-view snapshots of the robot trajectories (black) across trials. The algorithm robustly localizes random pairs of static targets (shown in red) by performing cyclic trajectories around the targets (as required for useful bearing-only measurements), without path specification—the behavior results naturally from the objective of improving ergodicity with respect to the expected information density. b) The distance of the mean target estimate from true target position over time across all trials that were complete by the first 50 seconds. Distance remains constant for as long as the target is outside of the sensor range or it has not be detected yet. c) Bar graphs showing time to localization of first target (top), of second target (center) and relative time that the second target was localized after the first target (bottom), across trials. The localization of a target is defined to be successful when the ℓ<sup>2</sup> -norm of the difference between the target’s position belief and the real target position falls below 0.05, i.e., ∥α _belief_ − α _true_ ∥2 < 0.05. In 100% of the trials, the first target is localized within 40 seconds. In 80% of the trials, both targets are localized by the first 40 seconds. In 75% of the trials, the waiting time between localizing the first and second target is less than 20 seconds. Even when target detection is delayed or the EKF fails to converge in a few iterations, the robot is successful in localizing all the targets by 100 seconds.


<!-- Start of picture text -->
t = 0s 40s 80s 120s 160s 200s 240s 280s<br>0 1<br>1 target<br>2 targets<br>3 targets<br><!-- End of picture text -->

Fig. 9. The `sphero SPRK` robot robustly localizes increasing number of moving targets with bearing-only measurements. The targets’ belief— represented as a black-and-white spatial distribution—remains close to the actual targets’ location for all 280 seconds. The robot trajectories of a 40second time window are also shown in red.

of current robot and target positions that are subsequently transformed to bearing-only measurements as in (27). We

additionally simulate a limited sensor range as a circle of 0.2 m radius around the current robot position. As in the quadrotor simulation examples, we use an Extended Kalman Filter for bearing-only estimation. In all the following experiments, the ergodic controller runs at approaximately 10Hz frequency, i.e., _ts_ = 0.1 _s_ in Algorithm 1.

## _A. Experiment 1_

In this Monte Carlo experiment, we perform twenty trials of localizing two static targets randomly positioned in the terrain. For each trial, we consider the localization of a target successful when the ℓ<sup>2</sup> -norm of the difference between the target’s position belief and the real target position falls below 0.05, i.e., ∥α _belie f_ −α _true_ ∥2 < 0.05. To promote variability, initial mean estimates of target positions are also randomly selected for each trial. Initial distribution Φ( _x_ ) is uniform inside the terrain boundaries.

The robot simultaneously explores the terrain for undetected targets and localizes detected targets. As in the simulation example of Section VI-B2, we achieve simultaneous exploration and localization by setting the probability of detection (i.e., distribution Φ( _x_ )) across the terrain at a nonzero value. For most trials, targets are successfully localized in less than 60 seconds. We see that even in the few cases when target detection is delayed due to limited sensor range or when the EKF fails to converge (as expected for bearing-only models [103]) (see trials with time to second-target localization higher than 60s in Fig. 8c), the robot manages to eventually localize both targets by fully exploring the EID instead of moving towards the EID maximum as in information maximization techniques. This result validates Proposition 2 that provides convergence guarantees even with poor target estimates and limited sensor range.

## _B. Experiment 2_

With this experiment, we aim to demonstrate the robustness of the algorithm in localizing increasing number of moving targets. The resulting robot trajectories for localizing 1, 2 and 3 targets are shown in Fig. 9, while Fig. 10 shows the results for localizing 3 targets moving at a different pattern. As in the simulation examples, the motion of each target is modeled as a diffusion process. Note that because the targets are constantly moving and the sensor range is limited, the standard deviation of the targets belief fluctuates as time progresses (see Fig. 10). The agent localizes each target alternately; once variance on one target estimate is sufficiently low, the agent moves to the next target. Importantly, this behavior is completely autonomous, resulting naturally from the objective of improving ergodicity.

## VIII. Discussion

## _A. Number of Fourier coe_ ffi _cients_

In this subsection, we briefly discuss the effect of _K_ , the highest order of coefficients φ _k_ in (2) and _ck_ in (3), on the algorithm’s performance. First, note that, because both the trajectory statistics and the desired search density are


<!-- Start of picture text -->
1 Target 1<br>X<br>0<br>1<br>Y<br>0<br>Target 2<br>1<br>X<br>0<br>1<br>Y<br>0<br>Target 3<br>1<br>X<br>0<br>1<br>Y<br>0<br>Time (s) 68<br><!-- End of picture text -->


Fig. 10. Localization of 3 moving targets using the `sphero SPRK` robot. The target estimates (solid curves) are compared to the real target locations (dashed curves) along with an illustration of the belief covariance (shaded area around estimated position) over time. Because the targets are constantly moving and the sensor range is limited, the standard deviation of the targets belief fluctuates as time progresses. The agent localizes each target alternately; once variance on one target estimate is sufficiently low, the agent moves to the next target. Importantly, this behavior is completely autonomous, resulting naturally from the objective of improving ergodicity. Note that we can only decompose the targets belief into separate target estimates because of our choice to use EKF where each target’s belief is modeled as a normal distribution. This would not be necessarily true, had we used a different estimation filter (e.g., particle filter). Bottom row shows top-view snapshots of the robot and target’s motion. A video of this experiment is available in the supporting multimedia files.

parameterized by the same number of Fourier coefficients _K_ , all choices of _K_ lead to stability as defined in Definition 5. However, since convergence only concerns the trajectory statistics, i.e., _ck_ ( _x_ ν) − φ _k_ ( _x_ ν) → 0, and not the trajectory itself, different choices of _K_ can affect the computed trajectories.

Figure 11 shows the spatial statistics of a semi-circular trajectory with constant velocity, represented with an increasing number of Fourier coefficients. The representation of the agent’s trajectory becomes more diffuse, as _K_ decreases. If the search density has fine-scale details, small _K_ might mean that the agent will disregard the details despite meeting the ergodicity requirement. In addition, as expected, there is a diminishing returns property: the rate of change in the algorithm output decreases as _K_ is increased (because the coefficients in the ergodic metric become small as K becomes large). We can see this in Fig. 11 where the trajectory spatial statistics for _K_ = 30 have nearly converged to the original


<!-- Start of picture text -->
Agent<br>trajectory Trajectory spatial statistics<br>K=3 K=5 K=10 K=30<br><!-- End of picture text -->

Fig. 11. The Fourier-parameterized spatial statistics of the semi-circular trajectory shown on the left, calculated for different values of the highest order of coefficients _K_ . Yellow indicates high statistical coverage and blue is low to no coverage.

## agent trajectory shape.

To sum up, our choice of _K_ depends on how refined the given search density is. In the simulation and experimental results presented here, we found that a minimum _K_ = 5 is sufficient in completing the assigned tasks.

## _B. Convergence Rate_

Note from the stability analysis in Section IV-B that Algorithm 1 is formulated so that an upper bound on the convergence rate is satisfied in equation (20), determined by M( _x_ (·), _t_ ). Although M is state-dependent, we may assume an additional constraint D( _t_ ) in Assumption 2 so that _L_ ( _x_ (·), _u_ , _t_ ) ≥ M( _x_ (·), _t_ ) ≥ D( _t_ ). This imposes a timedependent convergence rate of the form _J_ E� _xi_ ∗<sup>(·)�−</sup><sup>_J_E</sup> � _xi_ ∗−1<sup>(·)�≤</sup> − � _tit_ − _i_ 1<sup>D(</sup><sup>_t_)</sup><sup>_dt_in(20).Anupper-boundonconvergencerateis</sup> then the highest rate, determined by D( _t_ ), for which there always exists a single control action of finite duration that satisfies the constraint requirement, so that open-loop problem (8) attains a solution at each time step.

One way to satisfy this requirement is by manipulating the sampling time _tS_ . Our theoretic results in [93] show that— at least, for Bolza form control objectives—as long as the contractive constraint depends on _ts_ , there exists _ts_ as _ts_ → 0 that guarantees that there is always a finite-duration single control action to satisfy the constraint requirement.

## IX. Conclusions

In this paper, we exploited the advantages of hybrid systems theory to formulate a receding-horizon ergodic control algorithm that can perform real-time coverage and target localization, adaptively using sensor feedback to update the expected information density. In target localization, this ergodic motion planning strategy controls the robots to track a non-parameterized information distribution across the terrain instead of individual targets independently, thus being completely decoupled from the estimation process and the number of targets. We demonstrated—in simulation with a 12dimensional UAV model and in experiment using the `sphero SPRK` robot—that ergodically controlled robotic agents can reliably track moving targets in real time based on bearingonly measurements even when the number of targets is not known a priori and the targets’ motion is only modeled as a diffusion process. Finally, the simulation and experiment examples served to highlight the importance of and to verify stability of the ergodic controls with respect to the expected information density, as proved in our theoretical results.


The proof of Proposition 1 is as follows. To make explicit the dependence on action _A_ , we write inputs _u_ : R × R<sup>+</sup> × R × _U_ → _U_ of the form of _u_<sup>∗</sup> _i_<sup>(</sup><sup>_t_)in(8)as</sup>


When λ _A_ = 0, it is _u_ ( _t_ ; 0, ·, ·) ≡ _u_<sup>_def_</sup> _i_ , i.e., no action is applied. Accordingly, we define _J_ ¯E(λ _A_ , τ _A_ , _uA_ ) := _J_ E( _x_ ( _t_ ; _t_ 0, _x_ 0, _u_ ( _t_ ; λ _A_ , τ _A_ , _uA_ ))) so that the performance cost depends directly on the application parameters of an action _A_ . _ti_ + _T_ Assuming _t_ 0<sup>_erg_</sup> = _t_ 0 and defining β := _ti_ + _T_ <u>1−</u> _t_ 0 � _Fk_ ( _x_ ( _t_ )) _dt_ − φ _k_ , _t_ 0 it is ∂ _J_ E ∂β (28) ∂λ<sup>=∂</sup> ∂β<sup>_J_E</sup> ∂λ

where


and


where the integral boundary changed from _t_ 0 to τ because the derivative of _x_ ( _t_ ) with respect to λ is zero when _t_ < τ. Then, expression (28) can be rearranged, pulling<sup>∂</sup> ∂β<sup>_J_</sup><sup><u>E</u>into the integral</sup> over _t_ , and switching the order of the integral and summation,

to the following:


with<sup>6</sup>


_ti_ + _T_ Finally, notice that � ℓ( _t_ , _x_ ) · Φ( _t_ , τ) _dt_ is the convolution τ equation for the system


where ℓ is defined in (31). Therefore, we end up with the expression for the mode insertion gradient of the ergodic cost at time τ:


## References

- [1] G. E. Jan, C. Luo, L. P. Hung, and S. T. Shih, “A computationally efficient complete area coverage algorithm for intelligent mobile robot navigation,” in _2014 International Joint Conference on Neural Networks_ , July 2014, pp. 961–966.

- [2] Y. Stergiopoulos and A. Tzes, “Spatially distributed area coverage optimisation in mobile robotic networks with arbitrary convex anisotropic patterns,” _Automatica_ , vol. 49, no. 1, pp. 232–237, 2013.

- [3] D. E. Soltero, M. Schwager, and D. Rus, “Decentralized path planning for coverage tasks using gradient descent adaptive control,” _The International Journal of Robotics Research_ , vol. 33, no. 3, pp. 401–425, 2014.

- [4] R. J. Meuth, E. W. Saad, D. C. Wunsch, and J. Vian, “Adaptive task allocation for search area coverage,” in _IEEE International Conference on Technologies for Practical Robot Applications_ , 2009, pp. 67–74.

- [5] M. Schwager, D. Rus, and J.-J. Slotine, “Decentralized, adaptive coverage control for networked robots,” _The International Journal of Robotics Research_ , vol. 28, no. 3, pp. 357–375, 2009.

- [6] J.-M. Passerieux and D. Van Cappel, “Optimal observer maneuver for bearings-only tracking,” _Aerospace and Electronic Systems, IEEE Transactions on_ , vol. 34, no. 3, pp. 777–788, 1998.

- [7] P. Skoglar, U. Orguner, and F. Gustafsson, “On information measures based on particle mixture for optimal bearings-only tracking,” in _IEEE Aerospace conference_ , 2009, pp. 1–14.

- [8] A. N. Bishop and P. N. Pathirana, “Optimal trajectories for homing navigation with bearing measurements,” in _Proceedings of the 2008 International Federation of Automatic Control Congress_ .

- [9] X. Liao and L. Carin, “Application of the theory of optimal experiments to adaptive electromagnetic-induction sensing of buried targets,” _IEEE Transactions on Pattern Analysis and Machine Intelligence_ , vol. 26, no. 8, pp. 961–972, 2004.

- [10] F. Bourgault, A. G¨oktogan, T. Furukawa, and H. F. Durrant-Whyte, “Coordinated search for a lost target in a Bayesian world,” _Advanced Robotics_ , vol. 18, no. 10, pp. 979–1000, 2004.

> 6Expression (32) is a direct result of applying the fundamental theorem of calculus on the system equations (6).

- [11] S. S. Ponda, R. M. Kolacinski, and E. Frazzoli, “Trajectory optimization for target localization using small unmanned aerial vehicles,” in _AIAA Guidance, Navigation, and Control Conference_ , 2009, pp. 10–13.

- [12] Y. Oshman and P. Davidson, “Optimization of observer trajectories for bearings-only target localization,” _IEEE Transactions on Aerospace and Electronic Systems_ , vol. 35, no. 3, pp. 892–902, 1999.

- [13] B. Grocholsky, A. Makarenko, and H. Durrant-Whyte, “Informationtheoretic coordinated control of multiple sensor platforms,” in _IEEE International Conference on Robotics and Automation_ , vol. 1, 2003, pp. 1521–1526.

- [14] L. M. Miller, Y. Silverman, M. A. MacIver, and T. D. Murphey, “Ergodic exploration of distributed information,” _IEEE Transactions on Robotics_ , vol. 32, no. 1, pp. 36–52, 2015.

- [15] R. O’Flaherty and M. Egerstedt, “Optimal exploration in unknown environments,” in _IEEE International Conference on Intelligent Robots and Systems_ , 2015, pp. 5796–5801.

- [16] L. M. Miller and T. D. Murphey, “Optimal planning for target localization and coverage using range sensing,” in _IEEE International Conference on Automation Science and Engineering_ , 2015, pp. 501– 508.

- [17] “ `sphero` robot,” http://www.sphero.com/, designed by Sphero. [18] A. Prabhakar, A. Mavrommati, J. Schultz, and T. D. Murphey, “Autonomous visual rendering using physical motion,” in _Workshop on the Algorithmic Foundations of Robotics_ , 2016.

- [19] J. A. Broderick, D. M. Tilbury, and E. M. Atkins, “Optimal coverage trajectories for a UGV with tradeoffs for energy and time,” _Autonomous Robots_ , vol. 36, no. 3, pp. 257–271, 2014.

- [20] M. Garz´on, J. Valente, J. J. Rold´an, L. Cancar, A. Barrientos, and J. Del Cerro, “A multirobot system for distributed area coverage and signal searching in large outdoor scenarios,” _Journal of Field Robotics_ , vol. 33, no. 8, pp. 1087–1106, 2016.

- [21] X. Tan, “Autonomous robotic fish as mobile sensor platforms: Challenges and potential solutions,” _Marine Technology Society Journal_ , vol. 45, no. 4, pp. 31–40, 2011.

- [22] M. Castano, A. Mavrommati, T. D. Murphey, and X. Tan, “Trajectory planning and tracking of robotic fish using ergodic exploration,” in _American Control Conference_ , 2017, pp. 5476–5481.

- [23] M. Quigley, M. A. Goodrich, S. Griffiths, A. Eldredge, and R. W. Beard, “Target acquisition, localization, and surveillance using a fixedwing mini-UAV and gimbaled camera,” in _IEEE international conference on robotics and automation_ , 2005, pp. 2600–2605.

- [24] K. Dogancay, “UAV path planning for passive emitter localization,” _IEEE Transactions on Aerospace and Electronic Systems_ , vol. 48, no. 2, 2012.

- [25] Z. Tang and U. Ozguner, “Motion planning for multitarget surveillance with mobile sensor agents,” _IEEE Transactions on Robotics_ , vol. 21, no. 5, pp. 898–908, 2005.

- [26] T. H. Summers, M. R. Akella, and M. J. Mears, “Coordinated standoff tracking of moving targets: Control laws and information architectures,” _Journal of Guidance, Control, and Dynamics_ , vol. 32, no. 1, pp. 56–69, 2009.

- [27] V. P. Jilkov and X. R. Li, “On fusion of multiple objectives for UAV search & track path optimization.” _Journal of Advances in Information Fusion_ , vol. 4, no. 1, pp. 27–39, 2009.

- [28] R. R. Pitre, X. R. Li, and R. Delbalzo, “UAV route planning for joint search and track missions – An information-value approach,” _IEEE Transactions on Aerospace and Electronic Systems_ , vol. 48, no. 3, pp. 2551–2565, 2012.

- [29] L. C. Pimenta, M. Schwager, Q. Lindsey, V. Kumar, D. Rus, R. C. Mesquita, and G. A. Pereira, “Simultaneous coverage and tracking (SCAT) of moving targets with robot networks,” in _Algorithmic foundation of robotics VIII_ . Springer, 2009, pp. 85–99.

- [30] C. Y. Wong, G. Seet, and S. K. Sim, “Multiple-robot systems for USAR: key design attributes and deployment issues,” _International Journal of Advanced Robotic Systems_ , vol. 8, no. 1, pp. 85–101, 2011.

- [31] Y. Liu and G. Nejat, “Robotic urban search and rescue: A survey from the control perspective,” _Journal of Intelligent_ & _Robotic Systems_ , vol. 72, no. 2, pp. 147–165, 2013.

- [32] A. Barrientos, J. Colorado, J. d. Cerro, A. Martinez, C. Rossi, D. Sanz, and J. Valente, “Aerial remote sensing in agriculture: A practical approach to area coverage and path planning for fleets of mini aerial robots,” _Journal of Field Robotics_ , vol. 28, no. 5, pp. 667–689, 2011.

- [33] P. A. Plonski, P. Tokekar, and V. Isler, “Energy-efficient path planning for solar-powered mobile robots,” _Journal of Field Robotics_ , vol. 30, no. 4, pp. 583–601, 2013.

- [34] A. Singh, A. Krause, C. Guestrin, and W. J. Kaiser, “Efficient informative sensing using multiple robots,” _Journal of Artificial Intelligence Research_ , vol. 34, pp. 707–755, 2009.

- [35] E. Galceran and M. Carreras, “A survey on coverage path planning for robotics,” _Robotics and Autonomous Systems_ , vol. 61, no. 12, pp. 1258–1276, 2013.

- [36] C. Luo and S. X. Yang, “A bioinspired neural network for realtime concurrent map building and complete coverage robot navigation in unknown environments,” _IEEE Transactions on Neural Networks_ , vol. 19, no. 7, pp. 1279–1298, 2008.

- [37] H. H. Viet, V.-H. Dang, M. N. U. Laskar, and T. Chung, “BA*: An online complete coverage algorithm for cleaning robots,” _Applied intelligence_ , vol. 39, no. 2, pp. 217–235, 2013.

- [38] N. K. Yilmaz, C. Evangelinos, P. F. Lermusiaux, and N. M. Patrikalakis, “Path planning of autonomous underwater vehicles for adaptive sampling using mixed integer linear programming,” _IEEE Journal of Oceanic Engineering_ , vol. 33, no. 4, pp. 522–537, 2008.

- [39] L. Paull, S. Saeedi, M. Seto, and H. Li, “Sensor-driven online coverage planning for autonomous underwater vehicles,” _IEEE_ / _ASME Transactions on Mechatronics_ , vol. 18, no. 6, pp. 1827–1838, 2013.

- [40] E. U. Acar, H. Choset, Y. Zhang, and M. Schervish, “Path planning for robotic demining: Robust sensor-based coverage of unstructured environments and probabilistic methods,” _The International Journal of Robotics Research_ , vol. 22, no. 7-8, pp. 441–466, 2003.

- [41] C. W. Bac, E. J. Henten, J. Hemming, and Y. Edan, “Harvesting robots for high-value crops: State-of-the-art review and challenges ahead,” _Journal of Field Robotics_ , vol. 31, no. 6, pp. 888–911, 2014.

- [42] S. L. Smith, M. Schwager, and D. Rus, “Persistent robotic tasks: Monitoring and sweeping in changing environments,” _IEEE Transactions on Robotics_ , vol. 28, no. 2, pp. 410–426, 2012.

- [43] Y. Cao, W. Yu, W. Ren, and G. Chen, “An overview of recent progress in the study of distributed multi-agent coordination,” _IEEE Transactions on Industrial informatics_ , vol. 9, no. 1, pp. 427–438, 2013.

- [44] W. Ren, R. W. Beard, and T. W. McLain, “Coordination variables and consensus building in multiple vehicle systems,” in _Lecture Notes in Control and Information Sciences_ . New York: Springer-Verlag, 2004, vol. 309, pp. 171–188.

- [45] J. Cortes, S. Martinez, and F. Bullo, “Spatially-distributed coverage optimization and control with limited-range interactions,” _ESAIM: Control, Optimisation and Calculus of Variations_ , vol. 11, no. 4, pp. 691–719, 2005.

- [46] Y. Kantaros, M. Thanou, and A. Tzes, “Distributed coverage control for concave areas by a heterogeneous Robot–Swarm with visibility sensing constraints,” _Automatica_ , vol. 53, pp. 195–207, 2015.

- [47] S. Rutishauser, N. Correll, and A. Martinoli, “Collaborative coverage using a swarm of networked miniature robots,” _Robotics and Autonomous Systems_ , vol. 57, no. 5, pp. 517–525, 2009.

- [48] A. Kwok and S. Mart´ınez, “A distributed deterministic annealing algorithm for limited-range sensor coverage,” _IEEE Transactions on Control Systems Technology_ , vol. 19, no. 4, pp. 792–804, 2011.

- [49] M. Zhu and S. Mart´ınez, “Distributed coverage games for energy-aware mobile sensor networks,” _SIAM Journal on Control and Optimization_ , vol. 51, no. 1, pp. 1–27, 2013.

- [50] A. Y. Yazicioglu, M. Egerstedt, and J. S. Shamma, “Communicationfree distributed coverage for networked systems,” _IEEE Transactions on Control of Network Systems_ , vol. PP, no. 99, pp. 1–1, 2016.

- [51] D. A. Shell and M. J. Matari´c, “Ergodic dynamics for large-scale distributed robot systems,” in _International Conference on Unconventional Computation_ . Springer, 2006, pp. 254–266.

- [52] B. J. Julian, M. Angermann, M. Schwager, and D. Rus, “Distributed robotic sensor networks: An information-theoretic approach,” _The International Journal of Robotics Research_ , vol. 31, no. 10, pp. 1134– 1154, 2012.

- [53] A. D. Wilson, J. A. Schultz, A. R. Ansari, and T. D. Murphey, “Dynamic task execution using active parameter identification with the BAXTER research robot,” _IEEE Transactions on Automation Science and Engineering_ , vol. 14, no. 1, pp. 391–397, 2017.

- [54] C. Leung, S. Huang, G. Dissanayake, and T. Furukawa, “Trajectory planning for multiple robots in bearing-only target localisation,” in _IEEE_ / _RSJ International Conference on Intelligent Robots and Systems_ , 2005, pp. 3978–3983.

- [55] X. Lan and M. Schwager, “Rapidly exploring random cycles: Persistent estimation of spatiotemporal fields with multiple sensing robots,” _IEEE Transactions on Robotics_ , vol. 32, no. 5, pp. 1230–1244, 2016.

- [56] J. P. Helferty and D. R. Mudgett, “Optimal observer trajectories for bearings only tracking by minimizing the trace of the cramer-rao lower

bound,” in _IEEE Conference on Decision and Control_ , 1993, pp. 936– 939.

- [57] N. Cao, K. H. Low, and J. M. Dolan, “Multi-robot informative path planning for active sensing of environmental phenomena: A tale of two algorithms,” in _International Conference on Autonomous Agents and Multi-Agent Systems_ . International Foundation for Autonomous Agents and Multiagent Systems, 2013, pp. 7–14.

- [58] P. Dames, P. Tokekar, and V. Kumar, “Detecting, localizing, and tracking an unknown number of moving targets using a team of mobile robots,” _International Symposium on Robotics Research_ , 2015.

- [59] P. Dames and V. Kumar, “Autonomous localization of an unknown number of targets without data association using teams of mobile sensors,” _IEEE Transactions on Automation Science and Engineering_ , vol. 12, no. 3, pp. 850–864, 2015.

- [60] H. Yu, K. Meier, M. Argyle, and R. W. Beard, “Cooperative path planning for target tracking in urban environments using unmanned air and ground vehicles,” _IEEE_ / _ASME Transactions on Mechatronics_ , vol. 20, no. 2, pp. 541–552, 2015.

- [61] S. Kim, H. Oh, and A. Tsourdos, “Nonlinear model predictive coordinated standoff tracking of a moving ground vehicle,” _Journal of Guidance, Control, and Dynamics_ , vol. 36, no. 2, pp. 557–566, 2013.

- [62] R. Anderson and D. Milutinovi´c, “A stochastic approach to Dubins feedback control for target tracking,” in _IEEE_ / _RSJ International Conference on Intelligent Robots and Systems_ , 2011, pp. 3917–3922.

- [63] J. R. Spletzer and C. J. Taylor, “Dynamic sensor planning and control for optimally tracking targets,” _The International Journal of Robotics Research_ , vol. 22, no. 1, pp. 7–20, 2003.

- [64] S. Zhu, D. Wang, and C. B. Low, “Ground target tracking using UAV with input constraints,” _Journal of Intelligent_ & _Robotic Systems_ , vol. 69, no. 1-4, pp. 417–429, 2013.

- [65] U. Zengin and A. Dogan, “Real-time target tracking for autonomous UAVs in adversarial environments: A gradient search algorithm,” _IEEE Transactions on Robotics_ , vol. 23, no. 2, pp. 294–307, 2007.

- [66] P. Yao, H. Wang, and Z. Su, “Real-time path planning of unmanned aerial vehicle for target tracking and obstacle avoidance in complex dynamic environment,” _Aerospace Science and Technology_ , vol. 47, pp. 269–279, 2015.

- [67] P. Tokekar, J. Vander Hook, and V. Isler, “Active target localization for bearing based robotic telemetry,” in _IEEE_ / _RSJ International Conference on Intelligent Robots and Systems_ , 2011, pp. 488–493.

- [68] S. M. Ross, R. G. Cobb, and W. P. Baker, “Stochastic real-time optimal control for bearing-only trajectory planning,” _International Journal of Micro Air Vehicles_ , vol. 6, no. 1, pp. 1–27, 2014.

- [69] D. B. Barber, J. D. Redding, T. W. McLain, R. W. Beard, and C. N. Taylor, “Vision-based target geo-location using a fixed-wing miniature air vehicle,” _Journal of Intelligent and Robotic Systems_ , vol. 47, no. 4, pp. 361–382, 2006.

- [70] L. Ma and N. Hovakimyan, “Cooperative target tracking in balanced circular formation: Multiple UAVs tracking a ground vehicle,” in _American Control Conference_ , 2013, pp. 5386–5391.

- [71] S. A. Quintero, M. Ludkovski, and J. P. Hespanha, “Stochastic optimal coordination of small UAVs for target tracking using regression-based dynamic programming,” _Journal of Intelligent_ & _Robotic Systems_ , vol. 82, no. 1, pp. 135–162, 2016.

- [72] G. Gu, P. Chandler, C. Schumacher, A. Sparks, and M. Pachter, “Optimal cooperative sensing using a team of UAVs,” _IEEE Transactions on Aerospace and Electronic Systems_ , vol. 42, no. 4, pp. 1446–1458, 2006.

- [73] G. Mathew and I. Mezi´c, “Metrics for ergodicity and design of ergodic dynamics for multi-agent systems,” _Physica D: Nonlinear Phenomena_ , vol. 240, no. 4, pp. 432–442, 2011.

- [74] D. E. Kirk, _Optimal control theory: An introduction_ . Courier Corporation, 2012.

- [75] L. M. Miller and T. D. Murphey, “Trajectory optimization for continuous ergodic exploration,” in _American Control Conference_ , 2013, pp. 4196–4201.

- [76] G. D. L. Torre, K. Flaßkamp, A. Prabhakar, and T. D. Murphey, “Ergodic exploration with stochastic sensor dynamics,” in _American Control Conference_ , 2016, pp. 2971–2976.

- [77] D. Liberzon, _Calculus of variations and optimal control theory: A concise introduction_ . Princeton University Press, 2012.

- [78] F. A. Fontes, “A general framework to design stabilizing nonlinear model predictive controllers,” _Systems_ & _Control Letters_ , vol. 42, no. 2, pp. 127–143, 2001.

- [79] A. R. Ansari and T. D. Murphey, “Sequential Action Control: Closedform optimal control for nonlinear and nonsmooth systems,” _IEEE Transactions on Robotics_ , vol. 32, no. 5, pp. 1196–1214, 2016.

- [80] E. Tzorakoleftherakis, A. R. Ansari, A. Wilson, J. Schultz, and T. D. Murphey, “Model-based reactive control for hybrid and highdimensional robotic systems,” _IEEE Robotics and Automation Letters_ , vol. 1, no. 1, pp. 431–438, 2016.

- [81] D. Q. Mayne, “Model predictive control: Recent developments and future promise,” _Automatica_ , vol. 50, no. 12, pp. 2967–2986, 2014.

- [82] A. W¨achter and L. T. Biegler, “On the implementation of an interiorpoint filter line-search algorithm for large-scale nonlinear programming,” _Mathematical programming_ , vol. 106, no. 1, pp. 25–57, 2006.

- [83] M. Egerstedt, Y. Wardi, and H. Axelsson, “Transition-time optimization for switched-mode dynamical systems,” _IEEE Transactions on Automatic Control_ , vol. 51, no. 1, pp. 110–115, 2006.

- [84] T. M. Caldwell and T. D. Murphey, “Projection-based iterative mode scheduling for switched systems,” _Nonlinear Analysis: Hybrid Systems_ , vol. 21, pp. 59–83, 2016.

- [85] S. L. de Oliveira Kothare and M. Morari, “Contractive model predictive control for constrained nonlinear systems,” _IEEE Transactions on Automatic Control_ , vol. 45, no. 6, pp. 1053–1071, 2000.

- [86] E. Camponogara, D. Jia, B. H. Krogh, and S. Talukdar, “Distributed model predictive control,” _IEEE Control Systems_ , vol. 22, no. 1, pp. 44–52, 2002.

- [87] F. Xie and R. Fierro, “First-state contractive model predictive control of nonholonomic mobile robots,” in _American Control Conference_ , 2008, pp. 3494–3499.

- [88] G. Ferrari-Trecate, L. Galbusera, M. P. E. Marciandi, and R. Scattolini, “Model predictive control schemes for consensus in multi-agent systems with single-and double-integrator dynamics,” _IEEE Transactions on Automatic Control_ , vol. 54, no. 11, pp. 2560–2572, 2009.

- [89] L. Gr¨une and J. Pannek, _Nonlinear model predictive control_ . Springer, 2011.

- [90] J. H. Lee, “Model predictive control: Review of the three decades of development,” _International Journal of Control, Automation and Systems_ , vol. 9, no. 3, pp. 415–424, 2011.

- [91] I. Barbalat, “Systemes d´equations diff´erentielles doscillations non lin´eaires,” _Rev. Math. Pures Appl_ , vol. 4, no. 2, pp. 267–270, 1959.

- [92] H. Michalska and R. Vinter, “Nonlinear stabilization using discontinuous moving-horizon control,” _IMA Journal of Mathematical Control and Information_ , vol. 11, no. 4, pp. 321–340, 1994.

- [93] E. Tzorakoleftherakis and T. Murphey, “Iterative sequential action control for stable, model-based control of nonlinear systems,” _arXiv preprint arXiv:1706.08932_ , 2017.

- [94] A. Emery and A. V. Nenarokomov, “Optimal experiment design,” _Measurement Science and Technology_ , vol. 9, no. 6, p. 864, 1998.

- [95] B. R. Frieden, _Science from Fisher information: A unification_ . Cambridge University Press, 2004.

- [96] D. Ucinski, _Optimal measurement methods for distributed parameter system identification_ . CRC Press, 2004.

- [97] L. R. G. Carrillo, A. E. D. L´opez, R. Lozano, and C. P´egard, “Modeling the quad-rotor mini-rotorcraft,” in _Quad Rotorcraft Control_ . Springer, 2013, pp. 23–34.

- [98] D. Mellinger and V. Kumar, “Minimum snap trajectory generation and control for quadrotors,” in _IEEE International Conference on Robotics and Automation_ , 2011, pp. 2520–2525.

- [99] T. Luukkonen, “Modelling and control of quadcopter,” _Independent research project in applied mathematics, Espoo_ , 2011.

- [100] R. E. Kalman, “A new approach to linear filtering and prediction problems,” _Journal of basic Engineering_ , vol. 82, no. 1, pp. 35–45, 1960.

- [101] S. J. Julier and J. K. Uhlmann, “New extension of the Kalman filter to nonlinear systems,” in _AeroSense’97_ . International Society for Optics and Photonics, 1997, pp. 182–193.

- [102] E. S. Jones and S. Soatto, “Visual-inertial navigation, mapping and localization: A scalable real-time causal approach,” _The International Journal of Robotics Research_ , vol. 30, no. 4, pp. 407–430, 2011.

- [103] V. J. Aidala, “Kalman filter behavior in bearings-only tracking applications,” _IEEE Transactions on Aerospace and Electronic Systems_ , no. 1, pp. 29–39, 1979.

- [104] T. Lee and S. Soatto, “Learning and matching multiscale template descriptors for real-time detection, localization and tracking,” in _IEEE Conference on Computer Vision and Pattern Recognition_ , 2011, pp. 1457–1464.

- [105] F. Zhang and N. E. Leonard, “Cooperative filters and control for cooperative exploration,” _IEEE Transactions on Automatic Control_ , vol. 55, no. 3, pp. 650–663, 2010.

- [106] (2014) Robot Operating System. Willow Garage. [Online]. Available: http://www.ros.org/
