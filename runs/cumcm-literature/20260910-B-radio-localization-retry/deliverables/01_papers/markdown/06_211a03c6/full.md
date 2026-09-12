**_sensors_**


_Article_

# **An Information-Motivated Exploration Agent to Locate Stationary Persons with Wireless Transmitters in Unknown Environments**

### **Daniel Barry * , Andreas Willig and Graeme Woodward**

Computer Science and Software Engineering, University of Canterbury, Christchurch 8020, New Zealand; andreas.willig@canterbury.ac.nz (A.W.); graeme.woodward@canterbury.ac.nz (G.W.) ***** Correspondence: dan.barry@pg.canterbury.ac.nz; Tel.: +64-3-369-4999

#### ��������� **�������**

**Citation:** Barry, D.; Willig, A.; Woodward, G. An InformationMotivated Exploration Agent to Locate Stationary Persons with Wireless Transmitters in Unknown Environments. _Sensors_ **2021** , _21_ , 7695. https://doi.org/10.3390/s21227695

**Abstract:** Unmanned Aerial Vehicles (UAVs) show promise in a variety of applications and recently were explored in the area of Search and Rescue (SAR) for finding victims. In this paper we consider the problem of finding multiple unknown stationary transmitters in a discrete simulated unknown environment, where the goal is to locate all transmitters in as short a time as possible. Existing solutions in the UAV search space typically search for a single target, assume a simple environment, assume target properties are known or have other unrealistic assumptions. We simulate large, complex environments with limited a priori information about the environment and transmitter properties. We propose a Bayesian search algorithm, Information Exploration Behaviour (IEB), that maximizes predicted information gain at each search step, incorporating information from multiple sensors whilst making minimal assumptions about the scenario. This search method is inspired by the information theory concept of empowerment. Our algorithm shows significant speed-up compared to baseline algorithms, being orders of magnitude faster than a random agent and 10 times faster than a lawnmower strategy, even in complex scenarios. The IEB agent is able to make use of received transmitter signals from unknown sources and incorporate both an exploration and search strategy.

**Keywords:** search and rescue; wireless transmitters; UAV; drone

Academic Editors: George Nikolakopoulos, Pablo Rodríguez-Gonzálvez and Diego González-Aguilera

Received: 4 October 2021 Accepted: 15 November 2021 Published: 19 November 2021

**Publisher’s Note:** MDPI stays neutral with regard to jurisdictional claims in published maps and institutional affiliations.


**Copyright:** © 2021 by the authors. Licensee MDPI, Basel, Switzerland. This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license (https:// creativecommons.org/licenses/by/ 4.0/).

### **1. Introduction**

In the last few years, unmanned Aerial Vehicles (UAVs) spurred substantial interest, as they can improve the delivery of existing services or enable provision of new services in a wide range of fields, including logistics [1], search and rescue (SAR) [2–4] public safety communications [5,6], infrastructure monitoring [7], precision agriculture [8,9], forestry [10,11], and telecommunications [12,13].

In this paper, we explore the use of UAVs in SAR scenarios in an unknown and possibly large terrain, with the intention of reducing time for locating victims. In particular, we consider a case where an individual UAV has to search for an unknown number of stationary persons in an outdoor area. We assume that the UAV is equipped with appropriate sensors to detect persons, e.g., based on a downward-facing camera using visible light or infrared. These sensors allow the UAV to decide the presence or absence of a person only in a relatively small area determined by the visual angle of the camera and the flying height of the UAV. With such a camera alone, to maximize the certainty that all persons will be located, the UAV would have to pick a path that is “dense”, i.e., which guarantees that each point is observed at least once through the camera (e.g., a ’lawnmower’ path). Such a dense path may require substantial time to travel. A key assumption in our work is that each person carries a wireless transmitter which emits signals frequently. The transmitter could, for example, belong to a cellphone, it could be a WiFi transmitter or an emergency beacon. We do not assume that the searching UAV has any a priori knowledge about the specific wireless technologies that any person may be using or channel properties, we only assume that the UAV is able to detect transmissions in a given frequency range, without

_Sensors_ **2021** , _21_ , 7695. https://doi.org/10.3390/s21227695

https://www.mdpi.com/journal/sensors

2 of 23

_Sensors_ **2021** , _21_ , 7695

having the ability to extract further information out of these transmissions. The searching UAV is equipped with appropriate receive circuitry, and hence it becomes possible for the UAV to detect the presence of a person from a distance, even when the terrain is cluttered or when the target (person) is outside the field of view of the UAV camera system. Conversely, when the UAV spends some time in a particular area and did not receive any wireless signals, then the UAV can conclude (with some uncertainty) that there is no person within the search scope or radio range of the UAV. Hence, the UAV does not need to spend any further time for a detailed inspection of the area using the downward-facing cameras, and it can move on to less well explored areas, with the intention of ultimately shortening the time required until the persons were located, therefore giving it a ’radio advantage’. While searching for persons, the UAV will also have to explore and map the terrain, which is not known in detail to the UAV when the search operation starts. We do assume, however, that the UAV knows some “bounding box” around the search area and can locate its position accurately via a technology such as GPS.

The overall goal in this application clearly is to minimize the average time until all the persons were located (minimum time search). At the same time, in a real application where lives may be at stake, certainty and thoroughness are clearly essential. This (and the case of persons not equipped with wireless transmitters) can be resolved by using a second UAV which just follows a “dense” path as described above (perhaps repeatedly), and which does not need to interact with the UAV searching for wireless transmitters, except perhaps to avoid collisions. Aspects related to this second UAV and the interaction between the two UAVs are not included in the scope of this paper.

The considered search problem is subject to substantial uncertainty. Besides the uncertainty about the terrain and the number of persons with wireless transmitters (which could be any natural number including zero), there is also uncertainty about a number of other factors, including the radio technologies used by the transmitters and their transmission powers (both of which could be different between different transmitters), and the uncertainty about the wireless propagation conditions. Transmit power and propagation conditions together determine the transmission range of a transmitter.

This paper makes the following main contributions:

- We present a discretized system model and formulation for the problem of searching an unknown number of wireless transmitters in a possibly large and unknown area with obstacles, including a radio model that includes limited-scale propagation characteristics like path loss. To the best of our knowledge, the search problem described in this paper was not widely considered in the literature.

- We describe the design of a novel search algorithm, which is loosely based on the information-theoretic concept of empowerment, and which incorporates limited assumptions for properties of the wireless channel. Our algorithm makes explicit the uncertainty present in the problem setting by modelling important properties of transceivers (e.g., their transmit power and frequency of signal/pulse emissions) and of wireless propagation as finite-range probability distributions, which may also encode any prior knowledge.

- We conduct a performance analysis of our algorithm and compare it against two baseline algorithms, one of which conducts a search along a “dense” path (note that we have not found any algorithm in the literature which addresses the same problem). In this analysis we assess the impact of important system parameters.

The remaining paper is structured as follows: we begin by introducing _related work_ and discuss the related approaches that exist in the literature. We then give a description of the _system model_ , which includes the search area, transmitter properties, search agent properties and the key performance measures. In the _algorithm_ section we introduce our algorithm structure, the internal algorithm modelling, the model update function, the action selection process. Next, we introduce the two _baseline algorithms_ we compare our search algorithm to, a random walk behaviour and a lawnmower behaviour. We then describe our _simulation setup_ , specifically the parameters used for the experiments. After this, we provide our

3 of 23

_Sensors_ **2021** , _21_ , 7695

_results_ for each batch of experiments, and more specifically, what was tested and what the results show. Lastly, we finish the paper with _discussion_ and _conclusion_ sections.

### **2. Related Work**

The use of UAVs in real-world target location discovery showed promise in both single-agent and multiagent use cases [14]. Methods that focus on trajectory planning in a continuous space, where UAVs carry properties such as velocity, acceleration or other realistic movement modelling characteristics were shown to be effective in smaller search environments, but it remains unclear whether these search methods are able to scale to larger search environments. In the paper by Viseras et al. [15], we see that comparing a novel algorithm implementation to a random search implementation is an existing approach for benchmarking new algorithms, as we did in this paper.

One of the key assumptions made in this paper is that we are unable to locate the source of a detected transmitter, the agent only knows that it detected a signal and cannot uniquely identify it or the received power, an assumption made due to the inherent issues associated with determining distance. In work by Careem et al. [16], it is shown that it could be possible to approximate the location of a static target using an omnidirectional antenna by receiving a signal from a single device from multiple locations. To achieve this, they propose a method to uniquely identify the signal from the transmitter and make two or more detections, which are then used to determine an approximate location of the target.

For simple or known environments with sensor strength information, a particle filter method is quite effective in locating multiple targets with unknown properties [17]. With a priori information about the environment, a particle filter can be used in conjunction with an entropy reduction method to reduce the uncertainty of a single target’s location [18].

A similar problem is locating regions of interest (ROI), where the objective is to ensure some target exists within an area [19]. Given information about received sensor strength, we see some approaches map contours and perform a gradient descent method to locate the signal source. For this, one must assume a simple environment, accurate sensor strength measurements and assume there is no environment induced effect on the transmitter signal, such as occlusion. In practice, however, we expect signal loss and reflection, hence signal strength itself cannot be reliably used as a sole search method [20].

Whilst we mostly concentrate on minimizing time in our model, trajectory-based planning algorithms also can consider energy usage as an optimization parameter during search [21]. Given the current hardware limitations that limit flight time, energy use is an important consideration for search, although is outside of the scope of the work discussed in this paper.

Minimum time search (MTS) planners are algorithms that aim to minimize the time to achieve one or more goals [22]. Many such approaches adopt a Bayesian search method, where a common assumption is that the target is static, which of course is not true of all human search targets. The reason for this assumption is to reduce algorithm search complexity and is also the approach in this paper. Existing approaches assume a single target, some sensor that reveals information approximating to distance and a relatively small and simple search environment [23,24].

Discretizing the problem space allows for multiple classic search methods to be used. The environment is divided into patches (a series of smaller uniformly sized areas) and the UAV (agent) chooses from a finite set of actions in each discrete time step. There are several potential benefits of this approach, including the ability to simplify computation and take actions more quickly in the real world with limited onboard computation. Whilst this approach makes the exploration of larger, more complex spaces possible, it abstracts the problem space such that the energy consumption of the UAV cannot be easily calculated. An additional limitation is that for larger environments that were discretized, we see larger amounts of memory are used for storing information about the model.

One approach utilizes occupancy maps with a genetic algorithm for path planning [25]. In our opinion, whilst this approach is suitable for small search spaces, the computation

4 of 23

_Sensors_ **2021** , _21_ , 7695

time required to find suitable solutions in large search areas will become too high. It is not clear that this approach is able to larger environment sizes.

Another approach we considered is a partially observable Markov decision process (POMPD), where the agent looks to maximize a reward function given some action sequence in the next time steps [26,27]. Defining good reward functions is quite difficult and one typically has to make domain specific optimizations. It is difficult to implement a reward function that does not detect or locate a target directly given some action sequence, but instead choose less optimal near-future actions in favour of greater predicted gains. We suspect the algorithm we present in this paper could also be modelled as a form of POMPD hybrid with empowerment [28], where empowerment solves the reward function problem by means of intrinsic motivation (IM) [29]. The core idea of IM is that a reward function is not strictly specified and is simply the solving of an internal optimization problem, rather than an external one. As a result, richer and more complex behaviours can be achieved that are not task dependant.

In the approach described by Lanillos et al. [30], we see a more similar algorithm to the one we describe in this paper, where they describe updating a Bayesian model and the UAV agent maximizes the estimated probability of locating a target given an action sequence. This approach allows their UAV agent to effectively locate targets in a simple environment. Their algorithm does not address the issues of signal detection, obstacle modelling and manoeuvring or multiple target search problems. The algorithm is also unable to take paths that do not directly reward the agent within _n_ time steps, if those paths allow the agent to discount large areas quickly, a problem addressed in our approach. Similarly to their approach, the authors of this paper also explored a _discounted time reward_ in a previous work (to favour near-future discoveries), but found this negatively impacts the multitarget case [31].

### **3. System Model**

In this section, we describe our main assumptions about the search area, wireless channel properties, and the search agent.

### _3.1. Search Area_

We are given a rectangular search area, and we consider the search problem as a two-dimensional problem for the purpose of simplicity. The search area is discretized into quadratic _patches_ of side length _l_ meters, where _l_ is typically thought of as 2 to 5 m (this is thought to be a reasonable assumption for an area that could be detected with a downward-facing sensor). The choice of _l_ should be made such that radio signals have approximately constant strength over such a patch and the patch can be covered by the downward-facing camera (the height of the agent and the field of view (FOV) allow for appropriate coverage of the area).

We identify one corner of the search area as the “upper-left corner” and anchor a coordinate system in that corner, which counts in numbers of patches. In the horizontal or _x_ -direction there are _Lw_ patches, and in the vertical or _y_ -direction there are _Lh_ patches. We will express locations of agents or transmitters in terms of such patches, i.e., a location ( _x_ , _y_ ) refers to the _x_ -th patch in horizontal direction and the _y_ -th patch in vertical direction. Hence, _x_ is an integer value between 0 and _Lw −_ 1, and _y_ is an integer value between 0 and _Lh −_ 1. We refer to the overall search area or the set of all patches as


There can be **obstacles** present in a patch and we assume that an obstacle occupies a patch completely or not at all. The agent cannot enter a place occupied by an obstacle, and a wireless transmitter also cannot be placed there. In this model, we assume that we do not have to deal with the case of a transmitter obstructed by something such as rubble. This is to reduce model complexity.

5 of 23

_Sensors_ **2021** , _21_ , 7695

The numbers and positions of obstacled patches are not known to the agent a priori. To rule out pathological cases, we assume that transmitters are always reachable, i.e., they are not fully encircled by obstacles in a way that prevents an agent to enter the transmitter’s patch.

- _3.2. Transmitters and Wireless Propagation_

We make several assumptions about transmitters in the world:

1. There can be zero, one, or more persons which may need to be rescued, each having a transmitter.

2. There is at most one transmitter and person pair in each patch.

3. Each of these persons is equipped with a wireless transmitter, which frequently emits wireless signals in one of a well-known set of radio frequencies. Each transmitter can be using one of a pre-defined set of wireless technologies (e.g., WiFi or Bluetooth or a cellular technology).

4. A particular wireless transmitter transmits its beacons with a transmit power _p_ (in dBm) that is being taken from a finite set of allowable transmit powers _P_ = � _p_ 1, _p_ 2, . . . , _pNP_ �, with all the values given in dBm. The set _P_ is known a priori to the agent.

5. A particular wireless transmitter transmits its beacons frequently, with an average beacon transmission rate of _τ_ beacons per second, where _τ_ is being taken from a finite set of allowable beacon transmission rates _T_ = � _τ_ 1, . . . , _τNR_ �, with all values given in Hz. The set _T_ is known a priori to the agent.

6. It is not known a priori to the agent how many persons or transmitters there are and what their chosen transmit powers and beacon generation rates are.

For each of the transmitters described above, we make the following assumptions about wireless signal propagation:

1. Suppose a transmitter is located in patch ( _x_ , _y_ )—for the sake of definiteness let us say at the centre of the patch—and an agent is located in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ), again in the centre.

2. When there is an obstacle in the direct line-of-sight path between transmitter and agent, then the signal is completely blocked and the agent does not hear anything. This is a worst-case assumption.

3. Otherwise, the channel model between a transmitter in patch ( _x_ , _y_ ) and an agent in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) follows a modification of the standard log-distance model [32], which accounts for the reference distance (which we assume here to be one meter). In this model, the total path loss at a distance _d ≥_ 1 m and for given path loss exponent _γ_ and given path-loss _L_ at the reference distance is given by (in dB):


We assume that neither the path loss exponent _γ_ nor the initial path loss at the reference distance, _L_ , are known a priori to the agent. However, as an approximation we assume that they both are taken from a finite set of eligible values. In particular, the path loss exponent _γ_ is taken from the set _G_ = � _γ_ 1, . . . , _γNE_ �, where _NE_ is the number of allowed path loss exponents, and the initial path loss value _L_ is taken from the set _L_ = � _L_ 1, . . . , _LNL_ �, where _NL_ is the number of allowed path loss values. The sets _G_ and _L_ are known a priori to the agent. In this model, we did not include a shadowing term (often modelled as lognormal fading).

4. As a result, when the transmitter uses transmit power _p_ (in dBm), and the distance between transmitter and agent is _d_ , then the received signal power at the agent (in dBm) is given by


6 of 23

_Sensors_ **2021** , _21_ , 7695

and the signal-to-noise-ratio (SNR) at the agent is then given by:

### _S_ ( _d|p_ , _γ_ , _L_ ) = _Pr_ ( _d|p_ , _γ_ , _L_ ) _− N_ 0

where _N_ 0 is the total noise power (in dBm).

5. Finally, we assume that while the details of wireless transmission and propagation (transmit power _p_ , beacon generation rate _τ_ , path loss exponent _γ_ , reference path loss _L_ ) are not known to the agent, there exists some threshold distance _Rmax >_ 0 between transmitter and agent, beyond which the agent is guaranteed to not detect any transmission of a wireless signal. This value _Rmax_ is known to the agent a-priori.

6. Notation: given a patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ), denote by _N_ ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) the set of all patches ( _x_ , _y_ ) _̸_ = ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) that have a Euclidean distance smaller than or equal to _Rmax_ from ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ), where the distance of two patches is meant to refer to the distance between their centre points.

### _3.3. Search Agent_

We model a single search agent, which is initially placed in an unoccupied patch not containing an obstacle in the upper-left corner of the environment, from which every transmitter is reachable through a path of unoccupied patches. The search agent is a freely moving UAV in three dimensions (such as a quad-rotor drone, not a fixed-wing drone) with good manoeuvrability and the ability to perform sudden changes of direction. For simplicity, we ignore acceleration and deceleration characteristics.

The agent has a highly reliable and accurate source of location (such as that offered by a GPS receiver). Furthermore, we assume that the location tracking is good enough that the agent can at all times determine its location with high accuracy, specifically it’s location in the centre of a patch. We assume that the control mechanism required to achieve and maintain a given target location can be accomplished via a model-free adaptive control (MFAC) algorithm [33] or an active disturbance rejection control (ADRC) algorithm [34]. We consider problems regarding low-level motion planning and response to external disturbances outside the scope of this work and refer readers to the cited papers.

The agent is also expected to know the location of the reference “upper left” corner of the search area and the orientation of the reference frame in space. The upper-left corner is the location the agent starts its search from. The agent can always calculate which patch it is in from its current physical location in reference to this zero point.

The agent is equipped with three different kinds of sensors:

- A **downward sensor (** **_D_ )** , like for example a camera, is mounted at the bottom of the agent and can inspect the current patch the agent is on. In particular, the downward sensor can determine with certainty whether there is a person/transmitter in the current patch or not.

- A **vicinity sensor (** **_B_ )** , like for example a LIDAR, which allows the agent to determine its Moore neighbourhood, i.e., to determine reliably for all eight neighbouring patches (suitably modified for boundary patches) whether or not an obstacle is present in those. The vicinity sensor, however, does not give any information about the presence or absence of transmitters in the neighboured patches. The purpose of this sensor is to detect trees, buildings, power lines and large geographic features.

- A **radio sensor (** **_R_ )** or **radio receiver** which includes an omnidirectional antenna. We assume that we did not receive demodulation circuitry for specific technologies (as these may add further weight to the agent, shortening its flight time), but rather that we can only detect the presence or absence of energy in certain predefined frequency bands. In other words, we can perform signal detection, but we assume that we do not attempt actual demodulation and extraction of data.

With this array of sensors, we use the radio sensor to discover whether we may be in the vicinity of transmitters, and the agent relies on the downward sensors to positively confirm the presence and location of a transmitter (In a related problem, one could leave

7 of 23

_Sensors_ **2021** , _21_ , 7695

away the downward sensors, but in this case one would have to rely on getting multiple signal detections at different locations (or using several parallel antennas) and on being able to obtain signal strength information—with this information, the agent could estimate the angle of arrival (AoA) [16] of the wireless signal and could aim to triangulate the transmitter position from repeated AoA estimations taken at different positions. Since the signal strength readings will be noisy, the AoA estimates will be noisy, too. Furthermore, since we only assume that we can detect the presence or absence of signals but cannot extract any information out of them, we would also have difficulties to distinguish whether multiple signal detections originate from the same transmitter or possibly from several transmitters located in the vicinity. This appears to become a very complex problem encapsulated by blind-source separation, and the downward sensor is one method of solving this problem).

We assume that the agent will not use receivers for specific technologies, but rather a technology-independent detector (e.g., based on measuring power in certain frequency bands). We do not make any specific assumptions about the detector, but we assume that there is a smooth and monotonically increasing function _φ_ ( _·_ ) : R _�→_ [0, 1], which maps signal-to-noise-ratio (SNR) values given in dB to detection probabilities.

The agent moves with travelling speed _v_ from the mid-point of one patch to the mid-point of a neighbouring patch. When the agent has reached the mid-point of the patch, it remains stationary for _Ts_ seconds to take sensor readings. At the end of this sensor reading time, the agent makes a decision as to which of the eight neighboured patches to visit next (with obvious adjustments for boundary patches). The time _Ts_ plus the time the agent requires to move completely through a patch at speed _v_ gives the overall time _T_ = _Ts_ + _v_<sup>_<u>l</u>_that the agent stays in a patch.A tick is considered to be a single count of an</sup> agent “teleporting“ from the centre of one patch to the centre of another. We do not model the movement itself to allow the simulation to run faster than real time.

During the time period _Ts_ the agent:

- Uses its downward sensor to check whether a transmitter/person is present or not in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ).

- Uses the vicinity sensor to determine its Moore neighbourhood [35].

- Uses its omnidirectional antenna to detect wireless signals.

- Updates its internal model according to the update function, makes a decision about the next patch to go next according to the action function and then moves there. We describe the sensor readings by a triple ( _D_ , _B_ , _R_ ) where:

- _D ∈{_ 0, 1 _}_ is the output of the downward sensor, where _D_ = 0 indicates that there is no transmitter in patch ( _x_ , _y_ ) and _D_ = 1 indicates that there is.

- _B_ is the output of the vicinity sensor, it is an eight-tuple of Boolean flags indicating for each of the neighbouring eight fields whether or not an obstacle (or _block_ ) is present in that field.

- _R ∈_ N0 is the output of the radio sensor, it gives the number of radio beacons that were detected during the time _Ts_ the agent listened for radio signals while being in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ).

### _3.4. Performance Measure_

We measure the performance as the time taken to positively locate all transmitters (visit patches containing transmitters), but not necessarily having explored the entire environment. The agent is not aware of this measure, hence, they continue to explore the environment until otherwise halted.

### **4. Algorithm**

In this section, we introduce our algorithm _Information Exploration Behaviour_ (IEB). The algorithm is in part inspired by the concept of empowerment, which provides the equivalent of an objective function without needing to strictly specify one [29,36]. This means that an agent based on the principles of empowerment does not strictly need to be

8 of 23

_Sensors_ **2021** , _21_ , 7695

coded with the environment known a priori, making it suitable for complex and difficultto-define environments. Works based on the concept of empowerment were successfully deployed to real-world agents that exhibit intelligent behaviour [37].

We begin with a brief overview of the algorithm in Section 4.1, define the agent’s memory structure in Section 4.2, give an overview of the update process in Section 4.3, define how an agent chooses an action in Section 4.4. Lastly, we discuss the algorithm complexity in Section 4.5.

### _4.1. Overall Structure_

Our algorithm operates in a time-discretized perception-action loop. During the _t_ -th time slot, the agent performs the following actions:

1. Move to the centre of a patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) and collect the sensor readings _St_ as described in Section 3.3.

2. Update an internal model representing the current belief about the presence or absence of transmitters and obstacles in all the patches the agent is able to observe at the position ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ). More precisely, the model state from the previous round, _Mt−_ 1, is combined with the sensor readings of round _t_ , _St_ , to give an updated model _Mt_ = _g_ ( _Mt−_ 1, _St_ ), where the function _g_ ( _·_ ) is the **model update function** .

3. After updating the internal model, an action _At_ is chosen out of the currently available actions in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ). The available actions are moving the agent into one of the neighboured, nonobstacled patches. More precisely, to calculate an action _At_ we apply an **action function** _f_ ( _·_ ) to the current model state _Mt_ and the current position: _At_ = _f_ ( _Mt_ , ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> )).

The algorithm has two distinct phases during search when computing _f_ ( _·_ ), the _Search Phase_ and the _Discovery Phase_ . As explained in Section 3.3 we do not assume that the agent is able to extract information out of received signals, and hence it cannot easily tell how many transmitters contribute to a sequence of received beacons or what their specific radio and propagation parameters may be. Hence, after hearing a signal, the agent can only say with confidence that there is at least one transmitter within a distance of _Rmax_ . The parameter _Rmax_ should reflect the largest possible distance within which detection is feasible.

In the search phase, the agent takes actions that change its position in the environment and tries to detect new beacons, with its chosen path aiming to reduce overall uncertainty about transmitter locations as quickly as possible by generally preferring to go into less-well explored areas. Once a beacon is detected and its location confirmed using the downward sensor, we switch into the discovery phase, in which we perform a detailed and systematic search of the neighbourhood to locate the transmitter (or transmitters) of the beacon.

#### 4.1.1. Search Phase

The agent performs a search by maximizing predicted information gain based on the current model _Mt_ over a list of candidate paths, where a path is a list of eligible actions to be taken in the first, second, etc. step, and then selecting the first action of this sequence. The candidate paths are a random subset of all possible paths to reduce computational requirements. Selecting actions that maximize predicted information gain has the effect of minimizing model uncertainty, by confirming whether a transmitter exists in any given patch. In the case an action cannot be selected, we use a further-field search (see Section 4.4.4).

#### 4.1.2. Discovery Phase

In this case, we found the location of one or more transmitters in the local area, but cannot determine whether there are other transmitters in the vicinity. The radius _Rmax_ surrounding the located transmitter may also contain one or more transmitters, meaning we must perform a more careful fine-grained search in the local area of the located

9 of 23

_Sensors_ **2021** , _21_ , 7695

transmitter to determine whether there is one or more transmitters. To achieve this, we do the following:

1. Clone our current model _M_ into _M_<sup>_′_</sup> —ignoring all patches that can be considered outside _Rmax_ (these can be zeroed).

2. Set all values in _M_<sup>_′_</sup> that are not 0 or 1 (maximum certainty) to 0.5 (maximum uncertainty), indicating we unsure about the location of a transmitter in this location.

3. Use a minimal implementation of the IEB algorithm where only the predicted information within the area enclosed by _Rmax_ is used to plan actions. During this search, the agent does not act on detected signals for model _M_<sup>_′_</sup> . If signals are heard whilst performing the search, they are processed by the global model _M_ and can be acted upon after the localized search, but are not acted on until the local discovery search is completed.

4. Search until all values in model _M_<sup>_′_</sup> are either 0 or 1, indicating each position was searched. 5. Update model _M_ with the resulting internal belief values, found during the limited area search performed with _M_<sup>_′_</sup> , such that the values within the area contained by _Rmax_ are updated.

### _4.2. Model Structure_

We start with defining the data structure of our model. As explained in Section 3.1, the environment is sub-divided into _Lw × Lh_ patches, and we use the symbol _M_ to refer to the set of all patches—we clearly have _|M|_ = _Lw · Lh_ . For each patch ( _x_ , _y_ ) _∈M_ we store in our internal model two pieces of information:

- A real number _Mx_ , _y_ representing the current belief that a transmitter is in patch ( _x_ , _y_ ), hence _Mx_ , _y ∈_ [0, 1]. The value 0 represents the absolute certainty of there being no transmitter on this patch, and 1 represents absolute certainty of there being a transmitter on this patch (because it has been discovered through the downward sensor). For the case of zero probability, there can actually be two different reasons: the first reason is that we have detected an obstacle on that patch (recall that one of our assumptions is that transmitters and obstacles never share the same patch—see Section 3.1). The second reason is that there is no obstacle, but we have visited this patch in the past and have used our downward sensor to confirm that there is no transmitter. In doing this, we assume that our downward sensor is absolutely reliable, i.e., it makes no error in confirming the absence or presence of a transmitter.

- A Boolean flag _Ox_ , _y_ which is only meaningful if _Mx_ , _y_ = 0 and which indicates which of the previous two cases applies. Specifically, we set _Ox_ , _y_ = 1 if there is an obstacle in patch ( _x_ , _y_ ), and _Ox_ , _y_ = 0 if there is no obstacle. This information about the presence or absence of obstacles is mainly used in the generation of possible paths that the UAV can take.

At the start of the search, all the _Mx_ , _y_ values are initialized with 0.5, reflecting maximum uncertainty as to whether or not a transmitter is present in any patch. Furthermore, all the _Ox_ , _y_ values are initialized with 0. Note that there is no requirement that the _Mx_ , _y_ values have to be normalized to sum up to one. This is helpful for a number of reasons:

- For large values of _|M|_ a requirement for normalization would make most of the numbers _Mx_ , _y_ very small, possibly leading to numerical difficulties.

- We do not have to carry out computations for the purpose of normalization after each update of the _Mx_ , _y_ values.

- It is not obvious how normalization can be given a suitable interpretation if several transmitters are allowed.

We will often write the collection of the _Mx_ , _y_ for all _|M|_ patches as a matrix **M** or **M** _t_ , similarly we use the matrix **O** or **O** _t_ for the collection of all flags _Ox_ , _y_ . _M_ or _Mt_ denotes the state of agents internal model, which includes both **M** and **O** .

If we want to determine whether it is likely a yet to be located transmitter may still exist and whether the agent may stop searching, it is possible to evaluate the global

10 of 23

_Sensors_ **2021** , _21_ , 7695

uncertainty of the search area by calculating the likelihood of a transmitter remaining undetected. This would be achieved by checking the entropy of each patch containing a transmitter is significantly reduced, such that it can be said with high confidence that either a transmitter exists or does not exist for any given patch in the environment. It is also possible to keep searching until all patches within the environment were searched.

### _4.3. Model Update Function_

We now describe how the model (all the _Mx_ , _y_ and _Ox_ , _y_ values in the table) are updated in response to a sensor reading ( _D_ , _B_ , _R_ ) taken while the agent is in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ):

- Set _Mx′_ , _y′_ = _D_ , to record the absence or presence of a transmitter in the current patch. Furthermore, if _D_ = 0 (i.e., no transmitter) then also set _Ox′_ , _y′_ = 1.

- If one or more of the entries in the _B_ -component of the sensor readings indicates an obstacle in the respective neighbour patch ( _x_ , _y_ ), set _Mx_ , _y_ = 0, since there is an obstacle in that patch and no transmitter. Also, set _Ox_ , _y_ = 1.

- If _D_ = 0, i.e., if no transmitter was detected in the current patch, we will have to update all patches ( _x_ , _y_ ) _∈N_ ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) for which _Mx_ , _y ∈{_ / 0, 1 _}_ in a Bayesian way (see below, this part will have to account for the _R_ component in the sensor readings) to change their current belief value _Mx_ , _y_ .

- If _D_ = 1, i.e., if we indeed have found a transmitter on the current patch, then all values _Mx_ , _y_ for ( _x_ , _y_ ) _∈N_ ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) are updated to be 0.5. This represents maximum uncertainty and incentivises the agent to search in this local area, allowing for the _discovery phase_ described in Section 4.1.2.

In the remainder of this section we explain how we update the belief values _Mx_ , _y_ for patches ( _x_ , _y_ ) _∈N_ ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) for which _Mx_ , _y ∈{_ / 0, 1 _}_ in response to the observations made by the radio sensor.

We assume that the agent is in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ), and we consider a generic other patch ( _x_ , _y_ ) _∈N_ ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ). Our objective is to update the probability _Mx_ , _y_ of finding a transmitter in patch ( _x_ , _y_ ) based on the radio observations made by the agent in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ). We denote by _d_ the Euclidean distance between the mid-point of patch ( _x_ , _y_ ) and the mid-point of patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ).

As discussed in Section 3.2, the transmitter transmits beacons at a given rate _τ_ (measured in beacons per second). For our algorithm (but not our evaluation!) we now make the more specific assumption that the beacon transmissions have random, independent, and identically distributed intertransmission times, following an exponential distribution with rate _τ_ . Hence, the beacon transmissions form a Poisson process [38] and the probability distribution for transmitting _B ∈_ N0 beacons during time _Ts_ is given by


The agent does not know the beacon transmission rate _τ_ adopted by the transmitter, but it knows a priori that the rate _τ_ is chosen from the finite set _T_ of allowed rates. In the absence of other information, the agent will assume that each of these rates is equiprobable.

The transmitter uses a fixed transmit power _p_ (in dBm). Again, the agent does not know which transmit power the transmitter chooses, but it knows a priori that the transmit power is chosen from the finite set _P_ of allowed transmit powers. In the absence of other information, the agent will assume that each of these transmit powers is equiprobable.

As discussed in Section 3.2, we are using a log-distance path loss model with path loss exponent _γ_ and initial path loss _L_ . Neither of these values are known to the agent, but the agent knows a priori that the path loss exponent _γ_ is taken from the finite set _G_ , and the initial path loss is taken from the set _L_ . In the absence of other information, the agent assumes that each of the values in _G_ and _L_ are equiprobable.

We refer to one particular choice of _τ ∈T_ , _p ∈P_ , _γ ∈G_ and _L ∈L_ as a **configuration** and summarily write it as a tuple **a** = ( _p_ , _τ_ , _γ_ , _L_ ). We refer to _C_ = _P × T × G × L_ as

11 of 23

_Sensors_ **2021** , _21_ , 7695

the **configuration space** . Furthermore, let _Tx_ , _y_ ( **a** ) denote the event that a transmitter of configuration **a** is located in patch ( _x_ , _y_ ). Assuming the particular configuration **a** = ( _p_ , _τ_ , _γ_ , _L_ ) _∈C_ , the probability that the agent in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) detects an individual beacon sent by a transmitter in patch ( _x_ , _y_ ) is given by


where _d_ is the Euclidean distance between patches ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) and ( _x_ , _y_ ).

Now, let _B_<sup>_′_</sup> be the random variable which counts how many of the _B_ beacons transmitted by a transmitter in ( _x_ , _y_ ) during time _Ts_ are received by the agent when the configuration **a** = ( _p_ , _τ_ , _γ_ , _L_ ) _∈C_ is being used. Since all beacon detection attempts are assumed to be independent of each other and all detections have the same detection probability, the Poisson process of rate _τ_ underlying the generation of the _B_ beacons is modulated by a binomial process, and the resulting process is again a Poisson process of rate

_τ_<sup>_′_</sup> = _τ_<sup>_′_</sup> ( _d_ , **a** ) = _τ · P_ **a** ( _d_ ). Hence, the probability that the agent receives _B_<sup>_′_</sup> = _b_ beacons when a transmitter of configuration **a** is located in patch ( _x_ , _y_ ) is given by


We form the **extended configuration space** _C_<sup>_′_</sup> = _C ∪{∂}_ where _∂_ denotes the event that there is actually no transmitter in patch ( _x_ , _y_ ). We clearly have


Now, suppose the agent observes _b ∈_ N0 beacons while being in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ). Then, from Bayes’ law and with the law of total probability, the probability of there being a transmitter of configuration **a** _∈C_<sup>_′_</sup> in patch ( _x_ , _y_ ) can be updated as:


where Pr� _Tx_ , _y_ ( **a** )� are the prior probabilities of there being a transmitter of configuration **a** _∈C_<sup>_′_</sup> in patch ( _x_ , _y_ ).

To update the belief _Mx_ , _y_ that a transmitter is in patch ( _x_ , _y_ ) when the agent in patch ( _x_<sup>_′_</sup> , _y_<sup>_′_</sup> ) hears _b ∈_ N0 beacons during the _Ts_ seconds listening time, we proceed as follows:

- We assume that the current value of _Mx_ , _y_ represents our starting belief about there being a transmitter in patch ( _x_ , _y_ ). We furthermore will assume that each of the configurations **a** _∈C_ (which notably does not include the _∂_ configuration of there being no transmitter in this patch) is equally likely. With this in mind, we initialise our belief vector over the extended configuration space as follows:


- With this choice of the prior probabilities over _C_<sup>_′_</sup> , we evaluate the Bayesian update Equation (1) for all **a** _∈C_<sup>_′_</sup> . Denote the result for the specific configuration **a** _∈C_<sup>_′_</sup> by _U_ **a** .

12 of 23

_Sensors_ **2021** , _21_ , 7695

- Update the overall probability of finding a transmitter in patch ( _x_ , _y_ ) to become


When we actually do hear a beacon (i.e., _b >_ 0), then the case of there being no transmitter (configuration _∂_ ) is ruled out and 1 _− U∂_ becomes one, which is not meaningful in our setup, since the transmitter can also be in some other patch. Hence, in this case we limit the updated belief value to 0.5.

To conserve memory, we only use one variable _Mx_ , _y ∈_ [0, 1] to represent our knowledge about patch ( _x_ , _y_ ), so we will not be able to distinguish between the (likelihoods of the) various configurations.

### _4.4. Action Function_

#### 4.4.1. Generation of Candidate Paths

The purpose of generating candidate paths is that the agent can consider the result of _n_ actions based on its current model _Mt_ . We express a sequence of actions to be taken as _A_ = _{at_ , _at_ +1, .., _at_ + _n}_ . Paths are of length _n_ as this is the look-ahead parameter of the algorithm. We consider **A** to be a set of candidate paths. The agent considers all valid paths from its current position ( _x_ , _y_ ), where actions do not travel through known obstacles or boundaries (as defined by the agents internal model _Mt_ ). The algorithm evaluates the benefit of each path by calculating the expected information gain from each path using IEB.

To reduce the inherent computational complexity for large search depth values _n_ , we do not search all possible action sequences. Methods such as upper confidence trees (UCT) Monte Carlo tree search exist for better than random tree search reduction, but we select a random search to reduce the complexity of this work [39]. For a given value of _n_ we define a maximum number of action sequences to search, _Amax_ , and a count of generated action paths _Acount_ . We then probe our action space with the following steps:

1. Initialise _Abest_ to be some random action sequence that starts with an action _at_ with a visit-able patch. _Acount_ should be zero as paths are yet to be generated.

2. For each available action _at_ :

      - Generate a random candidate path _A_ .

   - We ensure the path is valid (inside environment bounds and does not go through the known location of an obstacle) by stepping through each action starting at _at_ and ensuring it is a possible legal state. Actions which cause an invalid state are randomized until no path conflicts are detected.

   - Evaluate the effectiveness of the path (see Section 4.4.2). If the expected information gain is better than that of the current best path, set _Abest_ = _A_ .

3. If _Acount_ = _Amax_ , then end the search and select _Abest_ , with the agents next action _a_ 0. If _Acount ≤ Amax_ , repeat from the previous step.

The cost of generating random paths in each loop can be greatly reduced by pregenerating paths and testing their suitability given the current state of the agent. The suitability constraints include generating paths that do not occupy the patches of known obstacle positions and do not exceed the boundary of the environment. Once we deplete the pregenerated paths we use the slower random path generation. Dependant on the _n_ -step value and number of random paths, it is likely that most paths will be unique. In the case where they are not unique, this does not affect the candidate path selection.

#### 4.4.2. Calculating IEB of a Single Candidate Path

Suppose our agent is on patch ( _x_ , _y_ ) and we are processing the effectiveness of a single action sequence _A_ = _{at_ , _at_ +1, ..., _at_ + _n}_ . Firstly we operate on a clone of our current model _Mt_ which we represent as _Mt_<sup>_′_.A high level view of the algorithm is as follows:</sup>

13 of 23

_Sensors_ **2021** , _21_ , 7695

1. We use a quantity related to the total uncertainty in _Mt_ to provide a comparison. The quantity introduced below is a variant of the well-known information-theoretic notion of entropy [40], modified to account for working with a belief vector instead of a probability distribution.

2. Apply the action sequence _A_ on the cloned model _Mt_<sup>_′_, producing</sup><sup>_M_</sup> _t_<sup>_′_</sup> + _n_<sup>, where each</sup> location the agent visits it is assumed that maximum information gain is achieved (each visited location in _Mt_<sup>_′_</sup> + _n_<sup>set to zero).This model represents the expected result</sup> of having performed the actions.

3. Evaluate the entropy of _Mt_<sup>_′_</sup> + _n_<sup>.</sup>

4. Calculate the expected information gain _I_ based on the action sequence _A_ . As an agent, we simply want to maximize our expected information gain, which is the path _A_ with the largest information gain _I_ . Once this is chosen, the agent simply performs the first action in the sequence, _at_ . The process in more detail is as follows:

1. Calculate the entropy of our current internal model (The entropy calculation _H_ () is not strictly entropy as we operate on a belief vector and not probabilities. We adopt the same notation as the calculation and purpose is otherwise same. In the remainder of the paper, we will simply refer to _entropy_ and _model entropy_ ):


where we assume _x_ log _x_ = 0.

2. As the agent visits a given location, it can be assumed that all information was observed in that patch. Therefore, we zero the positions the agent visits using the action sequence _A_ (by setting their _Mx_ , _y_ values to zero—this amounts to assuming that we do not find a transmitter in these patches) and store the result in _M_<sup>_′_</sup> .

3. Calculate the entropy of the predicted internal model:


4. The expected information gain is the difference in entropy between the calculated current information and expected information:


#### 4.4.3. Evaluating IEB for Action Sequences

The question our agent wants to answer at each time step is “which action should I take next?”. We answer this by comparing the action sequences from the previous step. We denote _E_ as the IEB value and calculate each action as the following (which shares similarities with _n_ -step empowerment [28]):


Essentially, we pick the path that yields the greatest expected information gain and choose to perform the first action of the sequence _at_ .

#### 4.4.4. Horizon Problem

There exists a corner case when the algorithm is evaluating candidate paths, where there are no paths within the current _n_ -step horizon that give any significant information— for example because the agent is located in an area that has already been searched exhaustively. This presents itself as the maximum channel capacity for the best action _at_ being equal to one or more other actions. The predicted information gain for a given action may be zero, indicating that there is no expected information gain in the local vicinity, or equal

14 of 23

_Sensors_ **2021** , _21_ , 7695

value, where there is no preferred information. In this case, it is not clear which action is to be selected next as there is no clear preference.

We refer to this condition as the agent being entropy-deprived. In this case the agent needs to travel a longer distance into areas where there is still potential information gain. A trivial approach would be to switch the agent into a pure random walk mode until it finds itself in a more information-rich area, but we expected this to be suboptimal and opted for another approach.

Our approach solves two problems: identifying an “interesting” target area, and moving the agent there. For the latter problem we use a standard algorithm from robotics, the wave-front path planner described in [41] and do not comment on it any further here due to space reasons. Instead of simply identifying the patch ( _x_ , _y_ ) with the highest entropy (uncertainty) value _H_ ( _Mx_ , _y_ ) and go there, we prefer to visit larger unexplored areas with substantial total entropy. We aim to achieve this with the following approach:

- Our model _M_ stores belief values. For each such belief value _Mx_ , _y_ we determine its entropy value _H_ ( _Mx_ , _y_ ) and use these entropy values as input for calculating a standard data structure in computer vision, the so-called summed area table [42]. We do not discuss the details of this data structure here due to lack of space, but its main use for our paper is to calculate for an arbitrary given rectangular area the sum of the entropies of all patches contained within that area.

- We use the ability to query the summed entropy of rectangular areas in the following iterative algorithm (quad-tree search): We start by subdividing the overall rectangular environment into four (first-order) quadrants. For each first-order quadrant we query the summed-area table to identify the first-order quadrant with the largest summed entropy. The resulting first-order quadrant is then again sub-divide into four (secondorder) quadrants. We again identify the second-order quadrant with the largest summed entropy, subdivided this further, and so on. We stop our algorithm when the quadrant size is reduced to a single patch and return the quadrant coordinates with the largest entropy.

Once a target patch was identified, we use the wave-front planner algorithm to determine the next steps going there. This algorithm is capable of planning paths around known obstacles. We do not insist for the agent to actually reach the target patch, but we switch back to normal IEB behaviour once the agent enters an area where the condition of the agent being entropy-deprived ceases to apply.

### _4.5. Computational Complexity_

The complexity of the algorithm largely depends on the scenario in which it is operating in and the algorithm’s mode of operation. We will therefore consider several scenarios and approximate an upper bound of complexity.

- _IEB normal operation_ —in this case, we are applying our standard algorithm (in both the _searc_ h and _discovery_ phases). The process is as follows:

   - _Model update_ —we update the agent’s internal belief values. Whether or not a signal is heard, we must update all internal values within _Rmax_ to reflect this, so the update cost is _O_ ( _R_<sup>2</sup> _max_<sup>).</sup>

   - _Calculate next action_ —calculate for a fixed number of _n_ -step paths the potential entropy gain. This computation is made more complicated when a candidate path turns out not to be feasible (note that each path will be feasibility-checked, which is _O_ ( _n_ )). For _k_ paths, we compute _O_ ( _k ∗ n_ ) actions. In this case, we use a randomised backtracking method to find a feasible path, and as a result of backtracking we may have to inspect approximately 4 _n_ patches to form a path in the worst case.

- _Deprived entropy case_ —in this case, our _n_ -step lookahead algorithm is unable to determine near-future information gains, and no immediate action is favourable. This can occur for example if all local patches are explored and the agent can say with certainty

15 of 23

_Sensors_ **2021** , _21_ , 7695

that there is no local information to be gathered. In this case, we perform our _horizon search_ algorithm. The process is as follows:

- _Quad-tree calculation_ —we have to calculate this summed-area table and to perform the “quadtree search”. This is _O_ ( _n_<sup>2</sup> ), as the entire agent’s belief vector needs to be considered. Once this is calculated, the result can be cached and reused.

- _Find peak entropy area_ —here, we calculate the location of a single patch, which is located within the largest area of entropy. Because of the previous calculation, this search is _O_ (<sup>_√_</sup> _n_ ).

Due to the nature of the search modes, which are also affected by the environment, we do not specify an overall algorithm complexity. For example, _deprived entropy case_ , a rare but possible scenario, will clearly require much more computation to derive a next-action _at_ .

### **5. Baseline Algorithms**

To test the effectiveness of the algorithm, we compare against two different agents:

- **Random walk** —at each time step the agent is given a set of possible actions _A_ , where it randomly selects an action with a uniform distribution to be taken from a set of possible actions. This agent also works in obstructed environments. We consider an upper bound for the time taken for the random walk to cover all patches is equivalent to the so-called _covering time_ , which for a two-dimensional _n × n_ torus is asymptotically _∼ O_ ( _n_<sup>2</sup> (log _n_ )<sup>2</sup> ) [43] (The _covering time_ is a more appropriate measure for searching the entirety of a torus-shaped environment. The complexity described should be treated with care and used only to give some approximate order of magnitude). This is of course a simplification of our problem space, as the action space _A_ can be reduced by invalid actions generated by the sides of the designated environment or obstacles.

- **Lawn mower** —the agent performs a “lawn mower”-like action, where it plans a path that goes through each patch in the open field, without considering the radio information. This agent is unable to navigate around obstacles and is therefore restricted to the open field scenario. The upper bound for an open field is therefore _O_ ( _n_<sup>2</sup> ).

For each agent, a suitable number of maximum iterations were set that none of the agents reached this number of ticks.

### **6. Simulation Setup**

The simulation environment was designed to avoid situations where transmitters are impossible to reach by borrowing from maze design, particularly by using a randomized depth-first search recursive-stack backtracker [44]. A maze is created such that obstacles occupy an entire patch, which is followed by randomly removing obstacles from patches until the desired ratio of obstacles in the environment is obtained. This is not an efficient environment setup, but is simple and only needs to be run once per simulation. The maximum possible ratio of obstacles to nonobstacles is _≈_<sup><u>1</u></sup> 2<sup>in a full environment.Greater</sup> numbers of obstacles resembles the internals of a building, whereas a lower number of obstacles is more representative of an open landscape.

The agent is spawned in the upper-left of the environment in patch (0, 0), which is guaranteed to be available as the obstacle placement algorithm starts there also. The transmitters are then randomly placed in the environment in places where there is not an obstacle or another transmitter, until the desired number of transmitters is reached. The transmitter properties are assigned randomly with equal probability for any configuration. Each transmitter in the environment is unique in placement position, but is not guaranteed to be unique in transmitter properties.

In addition to the values discussed in Table 1, we define several constants. The environment size is _Lw_ = 500 and _Lh_ = 500, for a total of 250,000 patches. We set the total noise power to _N_ 0 = _−_ 120 _dBm_ and have the agent assume the worst _Rmax_ from the configuration space. The configuration space _C_ is varied for each experiment.

16 of 23

_Sensors_ **2021** , _21_ , 7695

**Table 1.** A list of fixed parameters used in experiments.

|**Symbol**|**Value**|**Description**|
|---|---|---|
|_v_|0.5 m/s|The agent velocity|
|_Ts_|4 s|The time taken to move from onepatch to another|
|_l_|2 m|The length of agivenpatch|
|_n_|10|The lookahead value of the IEB algorithm|
|paths|5000|The number of sampledpaths for each iteration|
|max ticks|500,000|Maximum number of ticks for the IEB simulation (derived<br>experimentally)|
|_Lw_|500|Environment width|
|_Lh_|500|Environment height|
|total patches|250,000|Total number of patches in the environment|


The algorithm’s _n_ -step is 10, with the number of randomly generated paths set to 5000. Simulations are allowed to run for a maximum of 500,000 ticks (none have come close to reaching this). The patch side length is set to _l_ = 2 m. We run 1000 replications per data point and we report the averages, with standard deviation indicated.

In each experiment the transmitters are randomly placed and the agent is unaware of the transmitter properties. If applicable, the obstacles are also randomly placed such that

### **7. Results**

We conduct three different types of experiments, the _Baseline_ (Section 7.1), _Varying Transmitters_ (Section 7.2), _Varying Obstacles_ (Section 7.3). The _Baseline_ experiments allow us to compare the two baseline algorithms described in Section 5 with the IEB agent. As both baseline algorithms are unable to be tested in every experiment, we utilize this scenario to give a fair comparison. In the _Varying Transmitters_ scenario, we observe the IEB agent’s response to unknown varying transmitter configurations. This allows us to inspect how each transmitter configuration affects the agent’s ability to locate all transmitters in the environment. For the _Varying Obstacles_ scenario we compare the IEB agent to the random agent in order the gauge the agent’s ability to locate transmitters within the environment with the addition of increasing numbers of obstacles. For each result we calculate the standard deviation.

### _7.1. Baseline_

The focus of the first experiment is to consider an “ideal” scenario, where we consider a simple configuration space, no obstacles and compare to our baseline algorithm, the lawnmower behaviour. Here, we consider only one type of transmitter whose properties are fixed, but unknown to the agent.

In the first experiment shown in Figure 1, we have the following environment variables: transmitters = 1, 2, 3, 4, obstacles = 0. The agent’s n-step is 10. The configuration space, _C_ , is initialised as follows: _L_ = _{_ 50 dB _}_ , _G_ = _{_ 2 _}_ , _P_ = _{_ 100 mW _}_ , _T_ = _{_ 10 Hz _}_ .

In Figure 1 we see that the IEB agent is able to find the transmitters in the environment approximately one order of magnitude faster than the lawnmower agent, and approximately two orders of magnitude times faster than the random agent. For both algorithms the average search time increases with the number of transmitters as a larger amount of the environment is required to be explored on average to locate all transmitters.

17 of 23

_Sensors_ **2021** , _21_ , 7695

## Number of Transmitters Vs Average Ticks Taken


<!-- Start of picture text -->
10 6<br>10 5<br>IEB<br>Lawnmower<br>Random<br>10 4<br>1 2 3 4<br>Number of transmitters<br>Average ticks (t)<br><!-- End of picture text -->

**Figure 1.** Time taken to find all transmitters within environment. Error bar indicates _σ_<sup>2</sup> standard deviation.

### _7.2. Varying Transmitters_

Next, we consider expanding the configuration space for the second experiment in an open-field (no obstacles), to test the agent’s ability to detect transmitters when no prior transmitter configuration is assumed. We then compare the agent’s ability to detect and locate transmitters of a given type. This gives us some indication as to the “radio advantage” offered to the IEB agent over the lawnmower agent, given the ability to detect beacons. We also observe the difference that each particular transmitter property has on the agent’s ability to locate transmitters effectively.

In the second experiment as shown in Figure 2, we have the following environment variables: transmitters = 1, 2, 3, 4, obstacles = 0%. The agent’s n-step is 10. We collect results for the following combinations of parameters: _C_ is _L_ = _{_ 50 dB _}_ , _G_ = _{_ 2, 4 _}_ , _P_ = _{_ 10 mW, 100 mW _}_ , _T_ = _{_ 1 Hz, 0.1 Hz _}_ . These values were selected by experimentation and offer a somewhat realistic set of transmitter properties, allowing us to assess the relative impact of each parameter.

The configurations are as follows (where over-bars represent averages over the given set):

- _Average_ , where _L_ = 50 dB, _G_ = _{_ 2, 4 _}_ , _P_ = _{_ 10 mW, 100 mW _}_ , _T_ = _{_ 1 Hz, 0.1 Hz _}_ .

- _γ_ = 2, where _L_ = 50 dB, _G_ = 2, _P_ = _{_ 10 mW, 100 mW _}_ , _T_ = _{_ 1 Hz, 0.1 Hz _}_ .

- _γ_ = 4, where _L_ = 50 dB, _G_ = 4, _P_ = _{_ 10 mW, 100 mW _}_ , _T_ = _{_ 1 Hz, 0.1 Hz _}_ .

- _p_ = 0.1, where _L_ = 50 dB, _G_ = _{_ 2, 4 _}_ , _P_ = 100 mW, _T_ = _{_ 1 Hz, 0.1 Hz _}_ .

- _p_ = 0.01, where _L_ = 50 dB, _G_ = _{_ 2, 4 _}_ , _P_ = 10 mW, _T_ = _{_ 1 Hz, 0.1 Hz _}_ .

- _τ_ = 1.0, where _L_ = 50 dB, _G_ = _{_ 2, 4 _}_ , _P_ = _{_ 10 mW, 100 mW _}_ , _T_ = 1 Hz.

- _τ_ = 0.1, where _L_ = 50 dB, _G_ = _{_ 2, 4 _}_ , _P_ = _{_ 10 mW, 100 mW _}_ , _T_ = 0.1 Hz.

18 of 23

_Sensors_ **2021** , _21_ , 7695

## Number of Transmitters Vs Average Ticks Taken


<!-- Start of picture text -->
10 5<br>Lawnmower<br>IEB: Average<br>IEB: =2<br>IEB: =4<br>IEB: p=0.1<br>IEB: p=0.01<br>IEB: =1.0<br>IEB: =0.1<br>1 2 3 4<br>Number of transmitters<br>Average ticks (t)<br><!-- End of picture text -->

**Figure 2.** Time taken to find all transmitters within environment with varied transmitter properties. Error bar indicates _σ_<sup>2</sup> standard deviation.

Figure 2 shows that the IEB agent is slower to find all transmitters in the environment when the configuration is less favourable (beacon is received less reliably), where the “radio advantage” (the advantage the IEB agent has from detecting transmitters) is decreased when the number of transmitters is increased. In the least favourable case scenario, the IEB algorithm performs approximately as well as the lawnmower agent. The most influential parameter for search times is the path loss parameter _γ ∈G_ , affirming that the agents ability to detect a transmitter is important to decreasing the time to locate each transmitter in the environment.

### _7.3. Varying Obstacles_

For our third experiment, we look to observe the effect of obstacles on the agent’s search behaviour. In this scenario we consider only one transmitter is to be found, and instead add obstacles to the environment. In this scenario, we are unable to compare the agent against the lawnmower agent, as it is unable to navigate around obstacles.

For the experiment shown in Figure 3, the environment is initialised such that transmitters = 1, obstacles = 5%, 10%, 15%, 20%, 25%. The agent again has an n-step = 10. _C_ is defined as: _L_ = _{_ 50 dB _}_ , _G_ = _{_ 2 _}_ , _P_ = _{_ 100 mW _}_ , _T_ = _{_ 10 Hz _}_ . The agent again assumes the least favourable configuration of transmitter properties from the configuration space.

Figure 3 shows that increasing the number of obstacles in the environment increases the time taken to find transmitters, as the agent needs to also navigate around obstacles and the obstacles ’block’ the transmitter signal, significantly decreasing the agent’s ability to detect a transmitter and adjust its search strategy based on this information. As also shown in Figure 2, the agent’s search time is increased if the transmitter(s) can not be reliably detected, which is exacerbated in the case of greater densities of obstacles. The agent will therefore spend time revisiting previously visited patches to reach what it perceives to be likely location of a transmitter. Despite this, the agent is still able to search the environment at least as well as the lawnmower agent in an empty-field environment shown in Figure 1.

19 of 23

_Sensors_ **2021** , _21_ , 7695

## Percentage of Obstacles Vs Average Ticks Taken


<!-- Start of picture text -->
10 6<br>IEB<br>Random<br>10 5<br>5 10 15 20 25<br>Percentage of obstacles (%)<br>Average ticks (t)<br><!-- End of picture text -->

**Figure 3.** Time taken to find a single transmitter within an environment with an increasing number of randomly placed obstacles, where average time is shown. Error bar indicates _σ_<sup>2</sup> standard deviation.

The next observation of interest is that the agent is able to find transmitters faster as the obstacle density rises from 20% to 25%. As signals are then unlikely to be detected until the agent is within close proximity to the transmitters, the agent is much more likely to be within the vicinity of the transmitter when it begins the discovery phase. The agent still gains the benefit of being able to pass through areas quickly and discern whether a transmitter is likely to be in the local area or not.

On the other hand, the random agent is not affected significantly by the number of obstacles. Any advantage from reduced path options is lost to getting “stuck” in mazelike structures.

### **8. Discussion**

Our results show that our algorithm performs significantly faster than the lawnmower (“dense” path) behaviour in simple environments, that the algorithm relies on hearing signals to significantly speed-up search, and that obstacles do not significantly reduce agent search times. This speed increase can be attributed both in part to the algorithm itself outperforming the lawnmower search agent, and the “radio advantage” given by the ability to detect transmitted signals.

In Figures 1 and 2 we show that despite varying transmitter properties, by making the assumption of a least favourable transmitter configuration the agent is able to outperform the random agent in every scenario tested and match or outperform the lawnmower search agent with a predefined search path. The advantage of IEB diminishes as the algorithm is not able to uniquely identify transmitters and the advantage of detecting targets is lost. In this case, we show that the algorithm is still able to outperform the lawnmower agent in every tested case. We note that when observing the IEB agent’s behaviour in a zero-transmitter case, it performs a behaviour similar to the lawnmower agent, but tends to prefer to spiral inwards instead. With greater densities of transmitters and with unfavourable transmitter signal configuration, we expect to see greater losses

20 of 23

_Sensors_ **2021** , _21_ , 7695

in performance of the IEB agent, perhaps even underperforming when compared to the lawnmower agent.

This property is useful in the context of SAR as it may not be known in advance what types of devices a victim may have or how many may be in the vicinity of one another. In reality, we should be able to give the agent a more reasonable expectation of expected transmitter properties based on local laws regarding transmit powers and the properties of expected transmitters a person is likely to carry, such as that of cellular, WiFi, or Bluetooth transmitters.

One of the advantages of the IEB algorithm is that it is able to navigate through various unknown densities of obstacles, something that is not greatly focused on in previous works. In Figure 3 we show that increasing the environment complexity by introducing obstacles does not dramatically increase search time, despite the obstacles occluding the transmitter signal. Increasing the environment complexity significantly even decreases time to search, as signals are more likely to be heard closer to the transmitter and when they are heard the agent is likely much closer to the transmitter origin, which in turn biases the agent’s search paths.

In the context of SAR, we must consider the environment has unknown complexity. For example, during an earthquake it is reasonable to expect the environment to dramatically change even if it was previously modelled [45]. The simple no-obstacle scenario where line of sight is possible is unlikely to be a scenario where a SAR team requires help searching. Instead, the deployment of such an agent would likely be over a vast space, where structures may have collapsed or the terrain varies greatly. Our results suggest that increasing complexity of the environment does not dramatically increase the agents search time, even helping it to search more efficiently in some extreme cases.

A disadvantage of the IEB algorithm is that although the average MTS is decreased when compared to another algorithm such as a lawnmower agent, we recognise that there are edge cases where the IEB agent may take longer to locate search victims in individual scenarios. As mentioned previously, we consider this risk somewhat mitigated by having a simpler agent search a “dense" path, which is also required in any case for locating search victims that do not carry some form of detectable wireless transmitter.

When compared to the work of Lanillos et al. [30], we showed that our IEB algorithm is able to choose paths that quickly discount large areas where a transmitter should not exist. We also showed that our algorithm is able to navigate and search complex environments and handle multiple transmitters of unknown properties.

### **9. Conclusions**

In this paper, we propose an algorithm for searching large spaces with few a priori information. The agent searches for one or more objectives with minimal assumptions about the nature of the goal. The agent is able to simultaneously explore and search the environment, with the goal of maximising information revealed about the location of transmitters in the near future.

In future works, we would like to further explore the single agent case in the SAR context. One idea we are seek to explore is to allow the ability to uniquely detect transmitters, eliminating the need for the _discovery_ phase in the IEB search algorithm and reducing the overall complexity. Equally, angle of attack (AoA) with some associated probability of angle would allow for more focused belief values. If we are able to decode a commonly used signal, it is likely we would be able to find a transmitted unique identifier. This would allow us to efficiently track multiple transmitters in an arbitrarily large environment.

Another research area of interesting is to look to propose better paths, without pruning potentially good paths from the agent’s search. One such method would be to explore UCT-tree search [39]. So far, we assumed the problem is 2D, but we would like to expand our work into 3D space to allow the searching of more complex environments, such as the internals of a building or to be able to make the decision to search the outside of a structure

21 of 23

_Sensors_ **2021** , _21_ , 7695

from different perspectives. To increase the search space to a 3D model, an improved pruning algorithm would be required to keep computation reasonable.

One key assumption was also that the potential victims involved do not move in the environment, which is not necessarily the case. In this case we would need decay our confidence that a transmitter is in a given location and increase the confidence that it may be located in surrounding patches [46].

Additionally, the IEB agent makes no use of signal strength information as other algorithms do. Although this information is known not to be reliable, it may still probabilistically speed up search if a transmitter can be said to be a distance away with some confidence. The ability to derive an approximate angle of the received signal would also greatly reduce the search space significantly.

In future experiments, the authors intend to decouple the “radio advantage" from the IEB agent’s fundamental search time without the ability to observe transmitters. We would also like to investigate overall cover time to visit every patch, an important measurement in the SAR problem space.

**Author Contributions:** Conceptualization, D.B., A.W. and G.W.; methodology, D.B., A.W. and G.W.; software, D.B.; validation, D.B., A.W. and G.W.; formal analysis, D.B.; investigation, D.B.; resources, A.W. and G.W.; data curation, D.B.; writing—original draft preparation, D.B., A.W. and G.W.; writing—review and editing, D.B., A.W. and G.W.; visualization, D.B., A.W. and G.W.; supervision, A.W. and G.W.; project administration, D.B., A.W. and G.W.; funding acquisition, A.W. and G.W. All authors have read and agreed to the published version of the manuscript.

**Funding:** This research received no external funding.

**Conflicts of Interest:** The authors declare no conflict of interest.

### **References**

1. Eun, J.; Song, B.D.; Lee, S.; Lim, D.E. Mathematical investigation on the sustainability of UAV logistics. _Sustainability_ **2019** , _11_ , 5932. [CrossRef]

2. Mayer, S.; Lischke, L.; Wo´zniak, P.W. Drones for Search and Rescue. In Proceedings of the 1st International Workshop on Human-Drone Interaction, Glasgow, UK, 4–9 May 2019; Ecole Nationale de l’Aviation Civile [ENAC]: Toulouse, France 2019.

3. Doherty, P.; Rudol, P. A UAV search and rescue scenario with human body detection and geolocalization. In _Australasian Joint Conference on Artificial Intelligence_ ; Springer: Berlin/Heidelberg, Germany, 2007; pp. 1–13.

4. Silvagni, M.; Tonoli, A.; Zenerino, E.; Chiaberge, M. Multipurpose UAV for search and rescue operations in mountain avalanche events. _Geomat. Nat. Hazards Risk_ **2017** , _8_ , 18–33. [CrossRef]

5. Erdos, D.; Erdos, A.; Watkins, S.E. An Experimental UAV System for Search and Rescue Challenge. _IEEE Aerosp. Electron. Syst. Mag._ **2013** , _28_ , 32–37. [CrossRef]

6. Merwaday, A.; Guvenc, I. UAV assisted heterogeneous networks for public safety communications. In Proceedings of the Wireless Communications and Networking Conference Workshops (WCNCW), New Orleans, LA, USA, 9–12 March 2015.

7. Sa, I.; Hrabar, S.; Corke, P. Inspection of Pole-Like Structures Using a Vision-Controlled VTOL UAV and Shared Autonomy. In Proceedings of the IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS 2014), Chicago, IL, USA, 14–18 September 2014.

8. Tsouros, D.C.; Bibi, S.; Sarigiannidis, P.G. A review on UAV-based applications for precision agriculture. _Information_ **2019** , _10_ , 349. [CrossRef]

9. Gevaert, C.M.; Suomalainen, J.; Tang, J.; Kooistra, L. Generation of Spectral-Temporal Response Surfaces by Combining Multispectral Satellite and Hyperspectral UAV Imagery for Precision Agriculture Applications. _IEEE J. Sel. Top. Appl. Earth Obs. Remote Sens._ **2015** , _8_ , 3140–3146. [CrossRef]

10. Ghamry, K.A.; Kamel, M.A.; Zhang, Y. Cooperative Forest Monitoring and Fire Detection Using a Team of UAVs–UGVs. In Proceedings of the 2016 International Conference on Unmanned Aircraft Systems (ICUAS), Arlington, VA, USA, 7–10 June 2016.

11. Cooper, J.; Goodrich, M.A. Towards combining UAV and sensor operator roles in UAV-enabled visual search. In Proceedings of the 2008 3rd ACM/IEEE International Conference on Human-Robot Interaction (HRI), Amsterdam, The Netherlands, 12–15 March 2008; pp. 351–358. [CrossRef]

12. Li, B.; Jiang, Y.; Sun, J.; Cai, L.; Wen, C.Y. Development and Testing of a Two-UAV Communication Relay System. _Sensors_ **2016** , _16_ , 1696. [CrossRef] [PubMed]

13. der Bergh, B.V.; Chiumento, A.; Pollin, S. LTE in the Sky: Trading Off Propagation Benefits with Interference Costs for Aerial Nodes. _IEEE Commun. Mag._ **2016** , _54_ , 44–50. [CrossRef]

22 of 23

_Sensors_ **2021** , _21_ , 7695

14. Baker, C.A.B.; Ramchurn, S.; Teacy, W.L.; Jennings, N.R. Planning Search and Rescue Missions for UAV Teams. In Proceedings of the Twenty-Second European Conference on Artificial Intelligence (ECAI’16), The Hague, The Netherlands, 29 August–2 September 2016; IOS Press: The Hague, The Netherlands 2016; pp. 1777–1778. [CrossRef]

15. Viseras, A.; Wiedemann, T.; Manss, C.; Magel, L.; Mueller, J.; Shutin, D.; Merino, L. Decentralized multi-agent exploration with online-learning of gaussian processes. In Proceedings of the 2016 IEEE International Conference on Robotics and Automation (ICRA), Stockholm, Sweden, 16–21 May 2016; pp. 4222–4229.

16. AbdulCareem, M.A.; Gomez, J.; Saha, D.; Dutta, A. RFEye in the Sky. _IEEE Trans. Mob. Comput._ **2020** , [CrossRef]

17. Shahidian, S.A.A.; Soltanizadeh, H. Optimal trajectories for two UAVs in localization of multiple RF sources. _Trans. Inst. Meas. Control_ **2016** , _38_ , 908–916. [CrossRef]

18. Ramirez-Paredes, J.P.; Doucette, E.A.; Curtis, J.W.; Gans, N.R. Urban target search and tracking using a UAV and unattended ground sensors. In Proceedings of the 2015 American Control Conference (ACC), Chicago, IL, USA, 1–3 July 2015; pp. 2401–2407.

19. Newaz, A.A.R.; Jeong, S.; Lee, H.; Ryu, H.; Chong, N.Y.; Mason, M.T. Fast radiation mapping and multiple source localization using topographic contour map and incremental density estimation. In Proceedings of the 2016 IEEE International Conference on Robotics and Automation (ICRA), Stockholm, Sweden, 16–21 May 2016; pp. 1515–1521.

20. Ho, Y.H.; Chen, Y.R.; Chen, L.J. _Krypto: Assisting Search and Rescue Operations Using Wi-Fi Signal with UAV_ ; In Proceedings of the DroNet ’15, Florence, Italy, 18 May 2015; Association for Computing Machinery: New York, NY, USA, 2015; pp. 3–8. [CrossRef]

21. Artemenko, O.; Dominic, O.J.; Andryeyev, O.; Mitschele-Thiel, A. Energy-aware trajectory planning for the localization of mobile devices using an unmanned aerial vehicle. In Proceedings of the 2016 25th International Conference on Computer Communication and Networks (ICCCN), Waikoloa, HI, USA, 1–4 August 2016; pp. 1–9.

22. Alotaibi, E.T.; Alqefari, S.S.; Koubaa, A. LSAR: Multi-UAV Collaboration for Search and Rescue Missions. _IEEE Access_ **2019** , _7_ , 55817–55832. [CrossRef]

23. Perez-Carabaza, S.; Bermudez-Ortega, J.; Besada-Portas, E.; Lopez-Orozco, J.A.; de la Cruz, J.M. A multi-uav minimum time search planner based on aco r. In Proceedings of the Genetic and Evolutionary Computation Conference, Berlin, Germany, 15–19 July 2017; pp. 35–42.

24. Perez-Carabaza, S.; Besada-Portas, E.; Lopez-Orozco, J.A.; de la Cruz, J.M. A real world multi-UAV evolutionary planner for minimum time target detection. In Proceedings of the Genetic and Evolutionary Computation Conference 2016, Denver, CO, USA, 20–24 July 2016; pp. 981–988.

25. San Juan, V.; Santos, M.; Andújar, J.M. Intelligent UAV map generation and discrete path planning for search and rescue operations. _Complexity_ **2018** , _2018_ , 6879419.

26. Capitan, J.; Merino, L.; Ollero, A. Decentralized cooperation of multiple uas for multi-target surveillance under uncertainties. In Proceedings of the 2014 International Conference on Unmanned Aircraft Systems (ICUAS), Orlando, FL, USA, 27–30 May 2014; pp. 1196–1202.

27. Waharte, S.; Trigoni, N. Supporting Search and Rescue Operations with UAVs. In Proceedings of the 2010 International Conference on Emerging Security Technologies, Canterbury, UK, 6–7 September 2010; pp. 142–147. [CrossRef]

28. Klyubin, A.; Polani, D.; Nehaniv, C. Empowerment: A Universal Agent-Centric Measure of Control. In Proceedings of the 2005 IEEE Congress on Evolutionary Computation, Edinburgh, UK, 2–5 September 2005; Volume 1, pp. 128–135.

29. Salge, C.; Glackin, C.; Polani, D. Changing the Environment Based on Empowerment as Intrinsic Motivation. _Entropy_ **2014** , _16_ , 2789–2819. [CrossRef]

30. Lanillos, P.; Besada-Portas, E.; Pajares, G.; Ruz, J.J. Minimum time search for lost targets using cross entropy optimization. In Proceedings of the 2012 IEEE/RSJ International Conference on Intelligent Robots and Systems, Algarve, Portugal, 7–12 October 2012; pp. 602–609.

31. Barry, D.; Willig, A.; Woodward, G. Empowerment-Driven Single Agent Exploration for Locating Multiple Wireless Transmitters. In Proceedings of the AI 2018: Advances in Artificial Intelligence, Wellington, New Zealand, 11–14 December 2018; Springer: Wellington, New Zealand, 2018; Volume 11320, pp. 29–37.

32. Rappaport, T.S. _Wireless Communications—Principles and Practice_ ; Prentice Hall: Upper Saddle River, NJ, USA, 2002.

33. Hou, Z.; Xiong, S. On Model-Free Adaptive Control and Its Stability Analysis. _IEEE Trans. Autom. Control_ **2019** , _64_ , 4555–4569. [CrossRef]

34. Roman, R.C.; Precup, R.E.; Petriu, E.M. Hybrid data-driven fuzzy active disturbance rejection control for tower crane systems. _Eur. J. Control_ **2021** , _58_ , 373–387. doi: 10.1016/j.ejcon.2020.08.001. [CrossRef]

35. Ménard, A.; Marceau, D.J. Exploration of Spatial Scale Sensitivity in Geographic Cellular Automata. _Environ. Plan. Plan. Des._ **2005** , _32_ , 693–714. [CrossRef]

36. Ay, N.; Bertschinger, N.; Der, R.; Güttler, F.; Olbrich, E. Predictive information and explorative behavior of autonomous robots. _Eur. Phys. J. B_ **2008** , _63_ , 329–339. [CrossRef]

37. Scheunemann, M.M. Autonomous and Intrinsically Motivated Robots for Sustained Human-Robot Interaction. Ph.D. Thesis, Computer Science, University of Hertfordshire, Hertfordshire, UK, 2021.

38. Karlin, S.; Taylor, H.M. _A First Course in Stochastic Processes_ , 2nd ed.; Academic Press: San Diego, CA, USA, 1975.

39. Salge, C.; Guckelsberger, C.; Canaan, R.; Mahlmann, T. Accelerating Empowerment Computation with UCT Tree Search. In Proceedings of the Conference on Computational Intelligence and Games, Maastricht, The Netherlands, 14–17 August 2018; pp. 165–172.

23 of 23

_Sensors_ **2021** , _21_ , 7695

40. Shannon, C. A Mathematical Theory of Communication. _Bell Syst. Tech. J._ **1948** , _27_ , 379–423. 623–656. [CrossRef]

41. Choset, H.; Lynch, K.; Hutchinson, S.; Kantor, G.; Burgard, W.; Kavraki, L.; Thrun, S. _Principles of Robot Motion—Theory, Algorithms and Implementation_ ; MIT Press: Cambridge, MA, USA, 2005.

42. Crow, F. Summed-area tables for texture mapping. In Proceedings of the ACM SIGGRAPH 84, Minneapolis, MN, USA, 23–27 July 1984.

43. Levin, D.A.; Peres, Y.; Wilmer, E.L. _Markov Chains and Mixing Times_ ; Americal Mathematical Society: Providence, RI, USA, 2009. 44. Kozlova, A.; Brown, J.A.; Reading, E. Examination of representational expression in maze generation algorithms. In Proceedings of the 2015 IEEE Conference on Computational Intelligence and Games (CIG), Tainan, Taiwan, 31 August–2 September 2015; pp. 532–533. [CrossRef]

45. Qi, J.; Song, D.; Shang, H.; Wang, N.; Hua, C.; Wu, C.; Qi, X.; Han, J. Search and Rescue Rotary-Wing UAV and Its Application to the Lushan Ms 7.0 Earthquake. _J. Field Robot._ **2016** , _33_ , 290–321. doi: 10.1002/rob.21615. [CrossRef]

46. Stone, L.; Keller, C.; Kratzke, T.; Strumpfer, J. Search for the Wreckage of Air France Flight AF 447. _Stat. Sci._ **2014** , _29_ , 69–80. [CrossRef]
