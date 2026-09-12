# Online Localization of Radio-Tagged Wildlife with an Autonomous Aerial Robot System

- Oliver M. Cliff, Robert Fitch and Salah Sukkarieh Australian Centre for Field Robotics University of Sydney, Australia

- _{_ o.cliff,rfitch,salah _}_ @acfr.usyd.edu.au

Debra L. Saunders and Robert Heinsohn Fenner School of Environment and Society Australian National University, Australia _{_ debbie.saunders,robert.heinsohn _}_ @anu.edu.au

**_Abstract_ —The application of autonomous robots to efficiently locate small wildlife species has the potential to provide significant ecological insights not previously possible using traditional landbased survey techniques, and a basis for improved conservation policy and management. We present an approach for autonomously localizing radio-tagged wildlife using a small aerial robot. We present a novel two-point phased array antenna system that yields unambiguous bearing measurements and an associated uncertainty measure. Our estimation and informationbased planning algorithms incorporate this bearing uncertainty to choose observation points that improve confidence in the location estimate. These algorithms run online in real time and we report experimental results that show successful autonomous localization of stationary radio tags and live radio-tagged birds.**

## I. INTRODUCTION

Environmental monitoring robots can provide valuable information to scientists who study natural phenomena. We are interested in autonomous aerial robots that assist ecologists in studying animal behavior. One important application involves localizing animals in the wild which have been caught, instrumented with a radio tag, and released, and periodically relocalizing the animal over weeks or months for monitoring or recapture. Current research has made great advances in general radio source localization, but the goal of reliably localizing wildlife autonomously and online with a flying robot remains elusive. Our aim in this paper is to take a significant step towards this goal by demonstrating autonomous localization of wild birds with an aerial robotic system.

Studying behavior such as the migratory patterns of various animal species has been of interest for over 250 years [3]. Radio tag localization is used in this context instead of visual imagery due to visual occlusion by foliage. Advances in small-scale radio frequency (RF) emitters over the past five decades now permits their use with small animals, such as birds that weigh as little as 75g. However, the traditional localization process is largely manual and inhibits large-scale data collection [14]. Typically a human must circle potential target areas, often traveling multiple kilometers, and manually adjust receiver gain. The terrain may be difficult to traverse on foot. There is great opportunity for autonomous flying systems to improve data collection efficiency and thus help to resolve longstanding scientific questions that inform wildlife management policies. It is feasible to consider the problem as one of localizing a static source because migratory animals


Fig. 1. UAV system in flight. Inset: radio-tagged _Manorina Melanocephala_ .

often remain in an area for weeks, and often remain stationary (within a few meters) over a short time scale (minutes). This assumption is also made in the case of invasive fish [12].

Small aerial robots such as multirotor platforms are suitable for this task because they are easy to deploy and can fly over terrain that is difficult to access on foot, potentially reducing localization time from hours in the manual case to tens of minutes. Further, small aerial robots can operate from sufficient distance to not disturb wildlife. However, it is difficult to design and model a high-performance antenna system that is light enough to be carried. Popular loop aerials [12, 28] are known to be inefficient, especially for low frequency signals. Standard horizontally-mounted directional antennas [16, 22] are affected by unmanned aerial vehicle (UAV) rotors which cause unpredictable irradiance.

We propose an alternative approach based on a two-point phased array: two monopole antennas are mounted to a carrier rail, shown carried by a multirotor platform in Fig. 1. The robot performs a full rotation to produce an unambiguous bearing measurement with a measure of observation uncertainty. Although the time duration of a single observation is roughly 45s, we found that reasonable localization does not require a large number of observations. We do not consider the detection problem in this work, but instead focus on localization where a signal is present initially. Our contribution is a novel sensor design and algorithms for autonomously locating low-power

radio tags that have been validated with live birds in the field.

The target location estimate is represented by a gridbased filter, recursively updated following each observation. The measurement bearing (and uncertainty) is obtained by determining the phase shift between an observed gain pattern and the expected Fourier series radiation pattern model through a sliding-correlation technique. We assume that the observation bearing error is normally distributed about a bearing measurement, given some variable uncertainty, and consequently fuse the likelihood of each observation into the target belief. Greedy information-based planning is then used to plan the next observation point online. Estimation in the plane is sufficient in our case because the resulting estimate will generally be used to either confirm the presence of an animal in an area, or to visually locate and catch the animal for sample collection.

We present results from 22 flights and 131 observations, spanning nearly three hours of accumulated flight time. Of these, we performed eight manual flights for system identification and six autonomous flights localizing stationary tags in three different areas. These results validate the performance of the estimation process. Further, we performed three flight trials using live birds where the robot localizes the target while a human tracks its position visually. This evaluation demonstrates the feasibility of localizing birds in the field with low-power RF tags and a small multirotor with limited flight time. Our results reveal the limitations of our approach at the boundary of the stationarity assumption. Finally, we discuss lessons learned and extensions of our approach in practice. We expect our work to lead to further field experiments with other species and comparisons with manual methods.

## II. RELATED WORK

The general problem of localizing radio-tagged wildlife has recently become a topic of interest in the robotics community. Significant progress has been made in solving the offline estimation problem of localizing an RF emitter. Wagle and Frew [29] propose a Gaussian process-based method and show experimental results from data collected by a fixed-wing UAV. Korner et al. [16] report on offline estimation experiments using a directional antenna and a deterministic range-bearing sensor model. Soriano et al. [26] propose a UAV system for tracking eagles that uses particle filter estimation evaluated using a ground-based testbed. This group has also studied the related problem of localizing a group of static receivers by observing a moving emitter, mounted on an autonomous helicopter [5]. Jensen et al. [13] propose a system for tracking radio-tagged fish evaluated in simulation.

Our focus in this work is _online_ estimation where the robot moves autonomously and the full system is demonstrated experimentally. The problem of designing an online estimator for radio localization and tracking is well studied [19, 18, 20], with emphasis on ground-based systems and an assumed sensor model. Extensive research in online estimation is coupled with optimal sensor placement and planning in [7] and [10]. This paper specifically addresses challenges in employing such a system on a multirotor platform.


Fig. 2. Two-point phased array. Two monopole antennas are separated by a spacing _L_ . This spacing causes a phase offset _τ_ between the fore and aft antenna as a function of azimuth angle of arrival (AoA) _ψ_ . The two signals are summed with a combiner circuit that has an additional (constant) phase offset _φ_ ; this then generates a gain pattern _G_ ( _ψ_ ) _∝_ 1 + cos ( _τ_ ).

Pioneering achievements have been made in autonomous wildlife tracking in recent years. Hook et al. [12] analytically solve the problem of optimally choosing ambiguous bearing measurement locations for localizing a stationary target. Tokekar et al. [28] present a fully autonomous system for detecting and localizing carp; the authors use bearing-only measurements but differ significantly from our approach in implementation by using intersecting conical observations and a polygon belief. Moreover, the authors employ both a different sensor model (loop antenna) and experimental platform (raft). To the best of our knowledge, ours is the first demonstration of autonomous online localization of a live bird with a UAV.

Information-based planning has been studied for over ten years [9]. Recent work has begun to explore sampling-based methods [11]. Numerous applications of information-based planning involve UAVs [10, 15, 21, 24, 25, 27]. In previous work we explored multi-UAV constrained search [8] and UAV planning using formal methods [30, 31]. Here we exploit standard principles in greedily selecting the next observation point from a number of samples.

## III. MULTIROTOR SENSOR MODEL

Sensor modeling is critical for successful information gathering; the sensor model dictates the quality of observations and therefore directly affects the accuracy of the target estimate. An inaccurate sensor model may result in poor planning decisions that place the robot in states where the target is less likely to be found or tracked. Here we present the hardware and software components of our sensor model and discuss its implementation.

There are three main considerations in designing a sensor model for a multirotor UAV: 1) multipath propagation can cause erroneous observations in cluttered environments, 2) the sensor array must balance weight and quality of readings to maximize the number of useful observations and flight time, and 3) the rotors can cause electromagnetic interfere with a nearby antenna. We approach the first issue by remaining stationary during an observation and obtaining a bearingonly observation. The latter issues are overcome by our novel design of a two-point phased array system.

## _A. Bearing-only observation_

There are two common techniques for target tracking with radio frequency (RF) beacons: range- and bearing-only observations. Range-only sensor models typically are problematic in cluttered environments as multipath models are undefined with


<!-- Start of picture text -->
1<br>0.5<br>0<br>1<br>0.5<br>0<br>1<br>0<br>−1<br>0 π/2 π 3π/2 2π<br>ψ (rad.)<br>1 1 1<br>0 0 0<br>0 π 2π 0 π 2π 0 π 2π<br>˜()Gψ<br>ˆ()Gψ<br>( ˆ˜)G,Gρ<br><!-- End of picture text -->

Fig. 3. Illustration of the sliding-correlation waveform matching algorithm. The algorithm obtains a maximum likelihood phase offset by correlating the observed sensor output _G_<sup>˜</sup> ( _ψ_ ) against the Fourier series model _G_<sup>ˆ</sup> ( _ψ_ + _α_ ) : _α ∈_ (0 _,_ 2 _π_ ]. The bottom row illustrates _G_<sup>ˆ</sup> shifted by _α_ = _{−π/_ 2 _, π,_ 3 _π/_ 2 _}_ .

unknown terrain, e.g., hills and valleys. Hence, we resort to a bearing-only sensor model with a direction finding antenna.

Direction finding antennas are used to passively determine the angle of arrival (AoA) of an emitting source [6]. Most techniques for calculating the AoA for low frequency transmitters are based on the phased array concept and can give an instantaneous reading, e.g., frequency difference of arrival (FDoA) and correlative interferometry (CI) [4]. Commercially available components are not sufficiently sensitive or lightweight for measuring the Doppler shift (in FDoA techniques) or phase shift (for CI) between two sensors in a low-power transmitter ( _PT <_ 1 mW). For this reason, we mount a directional antenna on the UAV to determine the bearing to the transmitter.

An observation is defined by the UAV system panning one full rotation while the system broadcasts filtered received signal strength indicator (RSSI) readings _g_ ˜ at 5 Hz. In the ground-station software, _g_ ˜ is associated with an absolute bearing, giving the observed gain pattern _ψ �→ G_<sup>˜</sup><sup>_k_</sup> ( _ψ_ ).

## _B. Sensor: two-point phased array_

We designed a two-point phased array antenna with a front lobe and back null radiation pattern to account for weight and precision requirements. Shown in Fig. 2, the array consists of two quarterwave monopole antennas situated in front and behind the vehicle center of gravity (CoG) with a spacing _L < λ/_ 4, where _λ_ is the transmitter wavelength. This spacing lags the aft antenna by a phase difference _τ_ as a function of azimuth AoA _ψ_


In Eq. (1), _φ_ is introduced by an RF combiner with a passive phase offset between the fore and aft antenna. In accordance with (1), if the AoA is perpendicular to the antenna array, the aft antenna phase lag _τ_ = _φ_ . The interference pattern from this phase difference is then simply 1 + cos( _τ_ ). From (1), the asymmetric gain pattern as a function of AoA in dBi is


## **Algorithm 1** RSSI Guidance Controller

- **Require:** _M, N, E, G,_<sup>ˆ</sup> **_x_** 1: **Initialize:** 2: _∀w ∈_ [1 _, MN_ ] _, wi_ = ( _MN_ )<sup>_−_1</sup> 3: _k_ = 1 4: **loop** 5: **_z_**<sup>_k_</sup> _←_ OBSERVATION( _G,_<sup>˜</sup> _G,_<sup>ˆ</sup> **_x_**<sup>_k_</sup> ) 6: _L_<sup>_k_</sup> _←_ LIKELIHOOD( **_z_**<sup>_k_</sup> ) 7: _P_<sup>_k_</sup> _←_ BAYESESTIMATE( _P_<sup>_k−_1</sup> _, L_<sup>_k_</sup> ) 8: **_x_**<sup>_∗_</sup> _←_ PLAN( _P_<sup>_k_</sup> ) 9: **_x_**<sup>_k_+1</sup> _←_ **_x_**<sup>_∗_</sup>

- 10: _k ← k_ + 1

- 11: **end loop**

Equation (2) is the ideal case; dBi is gain relative to a standard half-wave dipole antenna, however with a non-infinite ground plane and inaccuracy in manufacturing and vibrations, the actual pattern is distorted. Further, in Sec. V we introduce an analog circuit to directly sample the RSSI. This causes a distortion of the gain pattern _G_ ( _ψ_ ). The actual gain pattern _G_ ˆ( _ψ_ ) is empirically evaluated in Sec. VI-A1. The theoretical gain pattern (presented later in Fig. 7(a)) is sampled from Eq. (2) and shows the directionality of the antenna in the foreaft asymmetry.

## _C. Bearing-only likelihood function_

The next step in sensor modeling is to derive a bearing-only likelihood function from the gain pattern. To achieve this, we find a phase lag between the observed gain pattern _G_<sup>˜</sup><sup>_k_</sup> and gain pattern model _G_<sup>ˆ</sup> using a sliding-correlation technique with bounded correlation values. We perform a Pearson productmoment correlation _ρ ∈_ [ _−_ 1 _,_ 1] with a phase lag _α_ , _s.t._


where correlation _ρ_ ( _X, Y_ ) := cov( _X, Y_ ) _/_ ( _σX σY_ ).

From (3), the maximum likelihood estimate for AoA is therefore the phase lag _α_ that yields maximum correlation,


This method is illustrated in Fig. 3.

From Eqs. (4) and (5), azimuth AoA estimate _ψ_<sup>˜</sup><sup>_k_</sup> and statistical correlation between expected and observed gain pattern _ρ_<sup>_k_</sup> are associated with the observation state **_x_**<sup>_k_</sup> = [ _x_<sup>_k_</sup> _, y_<sup>_k_</sup> _, z_<sup>_k_</sup> ]<sup>_T_</sup> _∈_ R<sup>3</sup> , i.e., the coordinates of the UAV at observation _k_ . This tuple is denoted as measurement _k_ , i.e., **_z_**<sup>_k_</sup> := ( **_x_**<sup>_k_</sup> _, ψ_<sup>˜</sup><sup>_k_</sup> _, ρ_<sup>_k_</sup> ).

## IV. PERCEPTION AND LOCALIZATION

This section describes the algorithmic components of the system that implement the sensor model (Sec. III) and integrate it into a planning framework. Alg. 1 presents the complete localization method for wildlife tracking: at timestep _k_ , the UAV reaches the current observation state **_x_**<sup>_k_</sup> and performs


<!-- Start of picture text -->
316 316<br>112 112<br>−92 −92<br>−296 −296<br>−500 −500<br>−316 −112 92 296 500 −316 −112 92 296 500<br>(a) ρ  = 0 . 86 , ϵ  = 0 . 65, ψ ˆ = 2 . 46 (b) k = 2 , H ( ξ ) = 9 . 95<br>316 316<br>112 112<br>−92 −92<br>−296 −296<br>−500 −500<br>−316 −112 92 296 500 −316 −112 92 296 500<br>(c) ρ  = 0 . 97 , ϵ  = 0 . 31, ψ ˆ = 1 . 68 (d) k = 3 , H ( ξ ) = 8 . 56<br><!-- End of picture text -->

Fig. 4. Belief representation and data fusion for two consecutive observations. Figs. 4(a) and 4(c) represent the bearing-only likelihood of observation _k_ = 2 and _k_ = 3 for this trial; the figures show probability of an observation as a function of correlation _ρ_ , bearing error _ϵ_ and bearing estimate _ψ_<sup>˜</sup> . Figs. 4(b) and 4(d) represent the posterior target estimate after these observations, illustrating a reduction in target estimate entropy _H_ ( _ξ_ ).

a new observation **_z_**<sup>_k_</sup> , calculates the likelihood _L_<sup>_k_</sup> of **_z_**<sup>_k_</sup> and fuses this information into the posterior belief _P_<sup>_k_</sup> . The planner then selects the next waypoint **_x_**<sup>_∗_</sup> via the maximum a posteriori (MAP) probability estimate.

## _A. Belief representation and data fusion_

A grid-based filter is used to maintain the target belief in the plane. Grid-based filters allow resolution-complete optimal recursive estimation if the state space is discrete and consists of a finite number of states [1]. Given that our sensing range is limited, a grid-based approach is preferable to suboptimal methods such as approximate grid-based and particle filters. Further, Kalman filter-based algorithms require the posterior to be Gaussian and hence are not applicable here [1].

Let state **_ξ_** = [ _ξ, η_ ]<sup>T</sup> _∈E ⊂_ R<sup>2</sup> be the target location vector within some predefined state-space _E_ . The target posterior belief at time step (observation) _k_ is a probability mass function and is represented here by an _M × N_ grid in R<sup>2</sup> . The grid is composed of cells _Pij_<sup>_k≡P_</sup> � **_ξ_** _ij |_ **_z_**<sup>1:</sup><sup>_k_�</sup> : _∀i ∈_ [1 _, M_ ] _, ∀j ∈_ [1 _, N_ ] and **_z_**<sup>1:</sup><sup>_k_</sup> represents the set of sensor measurements _{_ **_z_**<sup>1</sup> _,_ **_z_**<sup>2</sup> _, . . . ,_ **_z_**<sup>_k_</sup> _}_ . Bayes’ theorem is used to obtain a posterior estimate of the target localization _P_<sup>_k_</sup> , given the prior _P_<sup>_k−_1</sup> and likelihood of observation _k_ , _L_<sup>_k_</sup> , i.e., _Pij_<sup>_k_=</sup><sup>_LkP_</sup> _ij_<sup>_k−_1</sup> _/η_ with _η s.t._<sup>�</sup> _i_ � _j_<sup>_P_</sup> _ij_<sup>_k_= 1.</sup> To obtain the likelihood, we assume the probability of measurement **_z_**<sup>_k_</sup> , given the target is at state **_ξ_** _ij_ , is normally

distributed _s.t._


Here, _γij_ is the absolute bearing from the observation coordinate to potential target location vector **_ξ_** _ij_ , i.e.,


and _µ_<sup>_k_</sup> = _ψ_<sup>˜</sup><sup>_k_</sup> is the AoA estimate. The scale parameter _σ_<sup>_k_</sup> corresponds to observation bearing error _ϵ_<sup>_k_</sup> and is modeled as a piecewise linear function of correlation _ρ_ ; Sec. VI-A2 presents an empirical evaluation of the function. The estimate for the actual target location is then given by the MAP estimate **_ξ_**<sup>_∗_</sup> = arg max **_ξ_** _ij {Pij_<sup>_k}_.</sup>

The belief representation and data fusion for two consecutive observations are illustrated in Fig. 4. Note the normally distributed likelihood functions (6) in Figs. 4(a) and 4(c); the target bearing estimate _ψ_<sup>˜</sup><sup>_k_</sup> dictates the orientation of the Gaussian and the correlation quantity _ρ_<sup>_k_</sup> affects the spread of probability about the estimate. The data fusion is illustrated in Figs. 4(b) and 4(d) where the _a posteriori_ target estimate entropy reduces significantly by observation _k_ = 3.

## _B. Greedy information gain planner_

Given the sensor model above, we implement greedy information gain planning. The _expected_ information gain of future observations is sampled at static grid locations within a predefined planning radius. The radius limit is important for avoiding environmental hazards such tall power lines.

The quality of a given measurement tuple **_z_**<sup>_k_</sup> is quantified as the change in Shannon entropy between the prior _P_ � **_ξ_**<sup>_k_</sup> _|_ **_z_**<sup>1:</sup><sup>_k_�</sup> and expected posterior _P_ with expected ob� **_ξ_**<sup>_k_+1</sup> _|_ **_z_** ˆ<sup>1:</sup><sup>_k_+1�</sup> servation **_z_** ˆ<sup>_k_+1</sup> , i.e.,

_IG_ (ˆ **_z_**<sup>_k_+1</sup> _|_ **_ξ_**<sup>_k_</sup> ) := _H_ ( **_ξ_**<sup>_k_</sup> _|_ **_z_**<sup>1:</sup><sup>_k_</sup> ) _− H_ ( **_ξ_**<sup>_k_+1</sup> _|_ **_z_** ˆ<sup>1:</sup><sup>_k_+1</sup> ), (8) where conditional entropy is defined as


Eq. (8) is non-convex and analytically intractable. In order to sample expected information gain at discrete locations, we reformulate Eq. (8) as


Here, _ψ_<sup>_∗_</sup> denotes that the expected bearing measurement _ψ_<sup>ˆ</sup><sup>_k_+1</sup> is given by


where **_ξ_**<sup>_∗_</sup> =<sup>�</sup> _i_ � _j_<sup>**_ξ_**</sup> _ij_<sup>_Pij_andistheexpectationofthe</sup> target location given the prior belief. Note that the correlation


Fig. 5. Diagram of the experimental system.

parameter _ρ_<sup>_k_</sup> scales _IG_ and since we take the maximum, _ρ_<sup>_∗_</sup> is set arbitrarily. The next UAV waypoint **_x_**<sup>_∗_</sup> is selected from Eq. (10) _s.t._


This objective function ignores travel cost in order to maximise observation quality. It may be possible to perform more observations per flight by considering travel cost, but we leave this analysis for future work.

## V. EXPERIMENTAL SYSTEM

Our experimental system comprises a commercial UAV platform, a custom antenna array and sensor payload. Algorithmic components from Sec. IV are implemented in ROS [23] and executed on a ground-based laptop computer. This section describes the UAV platform and sensor payload components. An overview is shown in Fig. 5.

The UAV used in our system is the _Falcon 8_ , a commercial eight-rotor platform manufactured by Ascending Technologies with proprietary high-quality flight control and autonomous GPS waypoint-following systems. It is structured around two colinear sets of four rotors with a maximum take-off weight of 2200g and payload capacity of 750g. The platform is connected by wireless communication to a ground station, which can relay telemetry data and accept control commands via USB.

The sensor array is fed into a custom transceiver subsystem that consists of a Radiometrix LMR1 receiver, an ARM 32-bit Cortex-M3 microprocessor mounted to a custom miniaturized printed circuit board, an analog filtering circuit, and a Digi XTend radio modem. These components were chosen such that the total mass of the sensor payload does not exceed the payload capacity of the Falcon 8. The complete system is shown earlier in Fig. 1.

The radio tags regularly transmit an unmodulated on-offkeyed signal with a pulse width of 10ms and period of 1.05s; the receiver RSSI output is an equivalent waveform with an amplitude corresponding to the signal strength at the RF input


<!-- Start of picture text -->
Stage 2<br>Stage 1<br>Vin −<br>V out<br>+<br>(a) Diagram of the automatic gain control (AGC) circuit<br>2.2 Vin<br>VS1<br>2 Vout<br>1.8<br>1.6<br>1.4<br>1.2<br>1<br>0.8<br>0 50 100 150<br>Time (s)<br>(b) Simulation results for the AGC circuit<br>Voltage (V)<br><!-- End of picture text -->

Fig. 6. The AGC circuit. The diagram in 6(a) illustrates both stages of the circuit: catch and hold (Stage 1), and integrating amplifier (Stage 2). The plots in Fig. 6(b) show a simulated input pulse of 10ms with a period of 1.05s ( _V_ in), the output from Stage 1 ( _V_ S1), and output from Stage 2 ( _V_ out).

channel (see _V_ in in Fig. 6(b)). To avoid using high-powered signal processing components while at the same time receiving high-fidelity RSSI measurements, we designed a simple analog circuit to handle signal processing. The circuit implemented is a typical AGC circuit as seen in Fig. 6(a). Stage 1 is a peak-hold rectifier circuit with a low leakage rate to hold the amplitude of each pulse ( _V_ S1 in Fig. 6(b)); and Stage 2 acts as an inverting amplifier and integrator circuit to smooth the peak-hold signal and upsample the voltage to the analog-todigital converter (ADC) input range of 0 - 3.3 VDC ( _V_ out in Fig. 6(b)). The filter output _V_ out is sampled at 5Hz by an ADC within the microprocessor subsystem and transmits this packet to the ground station through a radio modem.

## VI. EXPERIMENTAL RESULTS

This section presents experimental validation of our system. First, we present system identification obtained from manual flights with a known tag location in free space. We then provide results from two experiments with autonomous flight: 1) algorithm validation and 2) live bird trials. The aim of the algorithm validation is to localize a stationary tag mounted in the canopy of a tree. Live bird trials were performed with radio-tagged _Manorina Melanocephala_ , a small territorial bird species. In these experiments, observations are taken at _z_ = 50 _m_ altitude from the launch elevation and take approximately 45s to complete. Rotation rate for an observation was hand-tuned using data from five preliminary flights. For all autonomous flights, observation positions were computed online using the planner from Sec. IV-B. We use three separate trial sites (Sites A, B and C) known to be within the territory of a target bird.


<!-- Start of picture text -->
90   1 90   1 90   1<br>120 60 120 60 120 60<br>  0.8   0.8   0.8<br>  0.6   0.6   0.6<br>150 30 150 30 150 30<br>  0.4   0.4   0.4<br>  0.2   0.2   0.2<br>180 0 180 0 180 0<br>210 330 210 330 210 330<br>240 300 240 300 240 300<br>270 270 270<br>(a) Theoretical gain (b) Stationary tag observations (c) Real bird observations<br>Fig. 7. Third-order fast Fourier transform gain pattern model G ˆ ( ψ ) (red) plotted against: 7(a) the theoretical two-point phased array model G ( ψ ) (without<br>on-board filter distortion), 7(b) the observations relative to a static tag in the canopy G ˜ stationary ( ψ ),, and 7(c) the observations relative to a real bird, moving<br>during observations G ˜ bird ( ψ ).. In 7(b) and 7(c), the mean (solid black line) and standard deviation (shaded gray) normalized gain pattern are shown.<br>5 π/2<br>100 10<br>15<br>20<br>π/4<br>10−1<br>0<br>10−2 10−1 0 100 200 300 400 500 600 700 800<br>1 − ρ (log) Range (m)<br>(rad)ϵ<br>(rad)(log)ϵ<br><!-- End of picture text -->

Fig. 7. Third-order fast Fourier transform gain pattern model _G_<sup>ˆ</sup> ( _ψ_ ) (red) plotted against: 7(a) the theoretical two-point phased array model _G_ ( _ψ_ ) (without on-board filter distortion), 7(b) the observations relative to a static tag in the canopy _G_<sup>˜</sup> _stationary_ ( _ψ_ ),, and 7(c) the observations relative to a real bird, moving during observations _G_<sup>˜</sup> _bird_ ( _ψ_ ).. In 7(b) and 7(c), the mean (solid black line) and standard deviation (shaded gray) normalized gain pattern are shown.

Fig. 8. Plots for the bearing error as a function of (8(a)) gain pattern correlation and (8(b)) range for a stationary transmitter. Bearing error is the deviation from the maximum likelihood bearing to the actual bearing of a known stationary tag. The black piecewise function in Fig. 8(a) was used in determining the variance of our sensor model as a function of gain pattern correlation. Each piecewise function illustrated was built using data segments of size 5, 10, 15 or 20. Note that for clarity, Fig. 8(a) plots the data x-values as 1 _− ρ_ and is scaled logarithmically as most observations were greater than _ρ_ = 0 _._ 9.

## _A. System identification_

Eight flights were performed to empirically evaluate: 1) the sensor array gain pattern, 2) bearing error as a function of waveform correlation and 3) observation quality as a function of range to tag. These tests are described below.

_1) Empirical gain pattern:_ In Sec. III-B we derived Eq. (2) for the two-point phased array gain pattern. Due to the onboard filter described in Sec. V, this gain pattern has an attack and decay rate as a function of rotational velocity, distorting the signal (see Fig. 7(a)). To account for this, we use an empirical dataset to compute a discrete Fourier transform offline for the gain pattern as a function of azimuth AoA. We calculated a third-order ( _J_ = 3) Fourier series from the data using a fast Fourier transform (FFT), i.e. a function


Here, _F_ = _{a_ 0: _J , b_ 1: _J , w}_ are the Fourier series coefficients.

Figure 7 illustrates the gain pattern from observations at Site A for stationary tags and live birds. For Figs. 7(b) and 7(c), the filtered output from the analog circuit is sampled at 5 Hz to obtain an observed signal strength _ψ_ tag _�→ G_<sup>˜</sup> ( _ψ_ tag) : _ψ_ tag _∈_

(0 _,_ 2 _π_ ]. Note that the live bird gain pattern is noisier with a higher observation variance and does not match the model as well as the stationary tag, causing lower correlations and a more difficult localization problem.

_2) Observation bearing error:_ To determine the likelihood for a given measurement **_z_**<sup>_k_</sup> , we must map the measurement correlation to a bearing error _L_ ( _ρ_ ) : _ρ_<sup>_k_</sup> _→ ϵ_<sup>_k_</sup> . To achieve this, we assume that observation precision (inversely proportional to variance) is a monotonically increasing function of correlation and accordingly calculate observation variance as a continuous piecewise linear function of correlation. If we take the standard assumption of a (zero mean) standard error distribution for bearing observations, we can validate monotonicity qualitatively by plotting observation bearing error to a known target location as a function of waveform correlation (Fig. 8(a)). The data are divided into partitions of 20 data points and linear regression is performed to produce a continuous piecewiselinear function. We opt for this simple regression model due to the spread and number of data points; optimizing the partitioning would likely yield only marginal improvements. Twenty data points were chosen to maintain monotonicity in precision; Fig. 8(a) illustrates other partitionings.

TABLE I

LOCALIZATION METRICS FOR A STATIONARY TAG. EACH TAG WAS PLACED IN THE CANOPY OF A SITE WITHIN A TARGET BIRD’S TERRITORY.

|Site|Trials|Total<br>Obi|Mean<br>E<sup>_∗_</sup>|Mean<br>E<sup>_∗_</sup>|Mean|Distance (m)|Correl|ation _ρ_<sup>_†_</sup>|Observat|ion Error _ϵ_ (rad.)<sup>_†_</sup>|
|---|---|---|---|---|---|---|---|---|---|---|
|||servatons|rror<br>(m)|ntropy<br>(bits)|_µ_|(_σ_)|_µ_|(_σ_)|_µ_|(_σ_)|
|A|2|11|16.43|10.56|73.3|(22.0)|0.951|(0.0489)|0.1173|(0.0703)|
|B|2|11|25.2|15.7|203|(95.4)|0.941|(0.0355)|0.0691|(0.0537)|
|C|2|8|29.9|15.86|230|(118.9)|0.848|(0.175)|0.215|(0.349)|
||6|30|23.8|14.04|168.8|(78.77)|0.913|(0.0865)|0.1338|(0.1577)|


<!-- Start of picture text -->
∗ Based on ground truth coordinate at the end of each trial<br>† Each observation is independent of parent trial<br>(a) k = 1 (b) k = 2 (c) k = 6<br><!-- End of picture text -->

Fig. 9. Localization of a static radio tag in a tree canopy. Figures 9(a), 9(b) and 9(c) illustrate the convergence of the _a posteriori_ belief _P_ ( **_ξ_**<sup>_k_</sup> _|_ **_z_**<sup>1:</sup><sup>_k_</sup> ) of the tag location after the first, second and last observation for this trial, respectively. The belief is represented as a grid with 1m resolution.


<!-- Start of picture text -->
(a) k = 1 (b) k = 2 (c) k = 7<br><!-- End of picture text -->

Fig. 10. Localization of the _Manorina Melanocephala_ avian species tagged with a low-power radio transmitter. Figures 10(a), 10(b) and 10(c) illustrate the convergence of the _a posteriori_ belief of the bird location after the first, second and last observation for this trial, respectively. As an indication of the actual bird position, the trajectory of the trackers during an observation (solid light green), and past trajectory (solid dark green) are shown.

_3) System range:_ Figure 8(b) indicates the ideal range of the system as a function of bearing error. To determine the approximate range of the system, we took various observations at iteratively increasing distances from the tag at 50m altitude over a flat and uncluttered environment. Figure 8(b) graphs this range as a function of observation bearing error and qualitatively suggests the ideal system range is 100-500m. Observations closer than 100m have a high incidence elevation and thus azimuth gain is not as pronounced; observations

beyond 500m have a signal strength below the receiver’s sensitivity. Closer observations could be taken at a lower altitude however considering time constraints per trial, uncertainty about target location and canopy height, it is justified to keep a consistent height. Additionally, a higher altitude should increase the received signal strength according to the two-ray model, yet this was not observed in practice due to the inherent stochasticity in any low altitude RF application.

## _B. Algorithm validation: stationary tag_

Six flights were performed to evaluate localization performance on a stationary tag in a 1000x1000m grid with 1m-resolution cell edges. Table I presents the mean number of observations per trial, mean estimation error and mean entropy of the _a posteriori_ belief of each trial, mean and variance of each observation range to tag, mean and variance of observation bearing error, and the mean and variance of the maximum likelihood correlation of each observation. The former metrics report on the final observation ( _k_ = _k_ max) of each trial; the latter are calculated over all observations at each site (e.g., 11 observations at Site A). Lower values for all statistical metrics imply higher accuracy, precision and certainty of the tag’s position. The observation range is dependent only on environmental factors.

Site A yields better results across all metrics, even though many observations are closer than the ideal system range, most likely suggesting the actual system range is shorter than the free-space case presented in Sec. VI-A. Further, the site’s landscape was relatively flat with sparser vegetation than other sites and thus yields less dominant multipath propagation. In Sites B and C the algorithm performs sufficiently and consistently localizes the stationary tag to within 30m.

A typical trial for the stationary tag at Site A is depicted in Fig. 9 showing the _a posteriori_ belief, vehicle trajectory and tag location for observations 1, 2 and 6. Ideally, the planner would be able to circle around the centroid, however due to safety precautions the planner considers waypoints within a 90m radius of the UAV home position (the map origin). To account for the aforementioned ideal range, the planning set excludes waypoints within 60m of the _a priori_ belief centroid.

## _C. Field experiments: radio-tagged avian species_

Following the algorithm validation, we performed three flights from different launch sites to localize small, live birds. Each bird was fitted with a radio transmitter equivalent to the stationary case above. The unique frequency of each radio tag was pre-programmed as a channel in the LMR1 receiver. Prior to each trial, a ground-based human tracker manually located the bird and then recorded its position during the trial.

We present an illustration of a trial at Site A in Fig. 10. Figure 10(a) shows the launch position at approximately 300m from the bird in a clearing to allow direct line of sight (LoS) to the UAV system when flying toward the bird. Power lines in the area restrict the planning distance to 90m from the home (launch) position, indicated by the 90m radius arc in Fig. 10(c). Finally, Fig. 10 shows the belief converging to a MAP estimate within 50m of the bird – the entropy and accuracy of this trial should improve if the UAV could plan a larger radius around the bird (see stationary tag results in Tab. I).

Results for the second and third trials are similar. These results are less exhaustive and quantitative than those with stationary tags due to two reasons: _1)_ the inaccuracy of the manual tracking and unpredictable movement of the bird, i.e., if a bird moves between the fourth and fifth observation the manual tracks will be lagged and _2)_ if the bird moves during

an observation, the observation gives the incorrect gain pattern. Further, the planning must take into account the environment (e.g., power lines) and allow an unobstructed LoS to the UAV system for safety precautions, causing difficulty in observing the tag from optimal bearings.

## VII. LESSONS LEARNED

Field testing revealed several interesting lessons regarding antenna performance, transmitter attenuation with live animals, and practical operation. We report these points in this section.

Our two-point phased array antenna significantly outperforms standard H-shaped antennas typically used in UAV applications. Although a full rotation is needed, the resulting high-quality bearing estimate allows for better localisation accuracy than has been achieved with directional antennas offline in similar applications [16]. We also found that our system achieved a detection range that is similar to hand-held systems due to the elevation of the UAV.

We expected significant signal attenuation when moving from the static tag to the live bird case. However, we found such attenuation to be reasonable (Fig. 7). We expect that our system would perform well with other species of similar size. Nocturnal animals which are relatively stationary during the day are good candidates.

One limiting practical factor is short UAV flight time. We operated flights in quick succession by swapping batteries, but longer duration flight would benefit localisation by allowing more observations per flight. Advances in platforms and battery energy density should mediate this issue in future.

## VIII. DISCUSSION AND FUTURE WORK

We presented a full UAV system for localizing radio-tagged wildlife and demonstrated autonomous flight. Estimation is based on a Fourier series model of expected RSSI observations trained from data collected in a representative outdoor environment and experimentally validated on _Manorina Melanocephala_ . Our future aim is to continue evaluating this system in field trials with different species. In our experiments so far, we assumed that the radio tag is initially observable. In future work it is important to consider the case where no tag is initially observable, which introduces a search and detect component to the problem, and the issue of when the operator should move [2], in addition to localization. It is also important to explore properties such as submodularity [17] of the objective function (Eq. (12)) and algorithms that exploit these properties to maximise information while considering travel cost.

## ACKNOWLEDGEMENTS

This work was supported in part by the Australian Research Council’s _Linkage Projects_ funding scheme (project number LP120100448), the Australian Centre for Field Robotics and the New South Wales State Government. Special thanks to Jeremy Randle for expert assistance with flight trials.

## REFERENCES

- [1] M. S. Arulampalam, S. Maskell, and N. Gordon. A tutorial on particle filters for online nonlinear/non-Gaussian Bayesian tracking. _IEEE Trans. Signal Process._ , 50(2): 174–188, 2002.

- [2] G. Best, W. Martens, and R. Fitch. A spatiotemporal optimal stopping problem for mission monitoring with stationary viewpoints. In _Proc. of RSS_ , 2015.

- [3] E. S. Bridge, K. Thorup, M. S. Bowlin, P. B. Chilson, R. H. Diehl, R. W. Fl´eron, P. Hartl, K. Roland, J. F. Kelly, W. D. Robinson, and M. Wikelski. Technology on the move: recent and forthcoming innovations for tracking migratory birds. _BioSci._ , 61(9):689–698, 2011.

- [4] G. Brooker. _Introduction to sensors for ranging and imaging_ . SciTech Publishing, Inc., 2009.

- [5] F. Caballero, L. Merino, I. Maza, and A. Ollero. A particle filtering method for wireless sensor network localization with an aerial robot beacon. In _Proc. of IEEE ICRA_ , pages 596–601, 2008.

- [6] Y. T. Chan, B. J. Lee, R. Inkol, and Q. Yuan. Direction finding with a four-element Adcock-Butler matrix antenna array. _IEEE Trans. Aerosp. Electron. Syst._ , 37 (4):1155–1162, 2001.

- [7] E. W. Frew. _Observer trajectory generation for targetmotion estimation using monocular vision_ . Phd thesis, Stanford University, 2003.

- [8] S. K. Gan, R. Fitch, and S. Sukkarieh. Online decentralized information gathering with spatial-temporal constraints. _Auton. Robot._ , 37(1):1–25, 2014.

- [9] B. Grocholsky. _Information-theoretic control of multiple sensor platforms_ . PhD thesis, The University of Sydney, 2002.

- [10] G. M. Hoffmann and C. J. Tomlin. Mobile sensor network control using mutual information methods and particle filters. In _Proc. of IEEE AC_ , pages 32–47, 2010.

- [11] G. Hollinger and G. Sukhatme. Sampling-based robotic information gathering algorithms. _Int. J. Rob. Res._ , 33 (9):1271–1287, 2014.

- [12] J. Vander Hook, P. Tokekar, and V. Isler. Cautious greedy strategy for bearing-only active localization: analysis and field experiments. _J. Field Robot._ , 31(2):296–318, 2014.

- [13] A. M. Jensen, D. K. Geller, and Y. Q. Chen. Monte Carlo simulation analysis of tagged fish radio tracking performance by swarming unmanned aerial vehicles in fractional order potential fields. _J. Intell. Robot. Syst._ , 74 (1-2):287–307, 2014.

- [14] R. E. Kenward. _A manual for wildlife radio tagging_ . Academic Press, London, 2001.

- [15] A. T. Klesh, P. T. Kabamba, and A. R. Girard. Path planning for cooperative time-optimal information collection. In _Proc. of IEEE AC_ , pages 1991–1996, 2008.

- [16] F. Korner, R. Speck, A. H. Goktogan, and S. Sukkarieh.

Autonomous airborne wildlife tracking using radio signal strength. In _Proc. of IEEE/RSJ IROS_ , pages 107–112, 2010.

- [17] A. Krause and C. Guestrin. Submodularity and its applications in optimized information gathering. _ACM Trans. Intell. Syst. Technol._ , 2(4):32:1–32:20, 2011.

- [18] R. X. Li and V. P. Jilkov. Survey of maneuvering target tracking. Part III: Measurement models. In _Proc. of SPIE SDPST_ , pages 423–446, 2001.

- [19] R. X. Li and V. P. Jilkov. Survey of maneuvering target tracking. Part I: Dynamic models. _IEEE Trans. Aerosp. Electron. Syst._ , 39(4):1333–1364, 2003.

- [20] R. X. Li and V. P. Jilkov. Survey of maneuvering target tracking. Part V: Multiple-model methods. _IEEE Trans. Aerosp. Electron. Syst._ , 41(4):1255–1321, 2005.

- [21] J. Nguyen, N. Lawrance, R. Fitch, and S. Sukkarieh. Energy-constrained motion planning for information gathering with autonomous aerial soaring. In _Proc. of IEEE ICRA_ , pages 3825–3831, 2013.

- [22] A. Posch and S. Sukkarieh. UAV based search for a radio tagged animal using particle filters. In _Proc. of ARAA ACRA_ , pages 107–112, 2009.

- [23] M. Quigley, K. Conley, B. P. Gerkey, J. Faust, T. Foote, J. Leibs, R. Wheeler, and A. Y. Ng. ROS: an opensource robot operating system. In _Proc. of IEEE ICRA, Workshop on Open Source Software_ , 2009.

- [24] A. Ryan and J. K. Hedrick. Particle filter based information-theoretic active sensing. _Robot. Auton. Syst._ , 58(5):574–584, 2010.

- [25] P. Skoglar, J. Nygards, and M. Ulvklo. Concurrent path and sensor planning for a UAV – towards an information based approach incorporating models of environment and sensor. In _Proc. of IEEE/RSJ IROS_ , pages 2436–2442, 2006.

- [26] P. Soriano, F. Caballero, and A. Ollero. RF-based particle filter localization for wildlife tracking by using an UAV. In _Proc. of IEEE ISR_ , pages 239–244, 2009.

- [27] J. Tisdale, Z. Kim, and J. Hedrick. Autonomous UAV path planning and estimation. _IEEE Robot. Autom. Mag._ , 16(2):35–42, 2009.

- [28] P. Tokekar, D. Bhadauria, A. Studenski, and V. Isler. A robotic system for monitoring carp in Minnesota lakes. _J. Field Robot._ , 27(6):779–789, 2010.

- [29] N. Wagle and E. Frew. Spatio-temporal characterization of airborne radio frequency environments. In _Proc. of IEEE GLOBECOM Workshops_ , pages 1269–1273, 2011.

- [30] C. Yoo, R. Fitch, and S. Sukkarieh. Probabilistic temporal logic for motion planning with resource threshold constraints. In _Proc. of RSS_ , 2012.

- [31] C. Yoo, R. Fitch, and S. Sukkarieh. Online task planning and control for aerial robots with fuel constraints in winds. In _Proc. of WAFR_ , 2014.
