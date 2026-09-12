_Article_

# **Localization of Radio Signal Sources for Situational Awareness Enhancement**

### **Krzysztof Malon**<sup>**1,**</sup> *** , Paweł Skokowski**<sup>**1**</sup> **and Gregor Pavlin**<sup>**2**</sup>

- 1 Faculty of Electronics, Institute of Communications Systems, Department of Mobile Communications Systems, Military University of Technology, 00-908 Warsaw, Poland; pawel.skokowski@wat.edu.pl

- 2 Thales Nederland B.V., 2628 Delft, The Netherlands; gregor.pavlin@nl.thalesgroup.com

- Correspondence: krzysztof.malon@wat.edu.pl

### **Abstract**

This article proposes a novel passive localization framework that leverages detection results from existing distributed radio detectors. The intuition behind this solution is to combine positive (signal detected) and negative (signal not detected) detection results with environmental data to refine localization estimates. Its novelty lies in providing a comprehensive, multi-dimensional framework for cooperative localization that enhances situational awareness by leveraging existing spectrum-monitoring capabilities. The proposed approach provides an additional functionality for a network of nodes monitoring spectral resources. It allows the transmitter’s location to be estimated based on the detection results of individual nodes. The unquestionable advantage of the proposed solution is that it does not require extra equipment or increased monitoring time. The developed method supports broad operational activities, e.g., tracking of authorized and unauthorized entities, and jammer localization. Using the proposed approach, one can increase efficiency in a given operational environment, and jammer localization. Using the proposed approach, one can increase efficiency in a given operational environment and situational awareness in a cognitive radio network. Furthermore, the experimental results of the estimation algorithm for an exemplary urban area indicate the legitimacy of a cooperative approach to the problem.

**Keywords:** situational awareness; cooperative sensing; communication; heterogeneous sensor network; localization

Academic Editor: Xianbin Wang

Received: 6 August 2025 Revised: 6 November 2025 Accepted: 27 November 2025 Published: 4 December 2025

**Citation:** Malon, K.; Skokowski, P.; Pavlin, G. Localization of Radio Signal Sources for Situational Awareness Enhancement. _Sensors_ **2025** , _25_ , 7401. https://doi.org/10.3390/s25237401

**Copyright:** © 2025 by the authors. Licensee MDPI, Basel, Switzerland. This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license (https://creativecommons.org/ licenses/by/4.0/).

## **1. Introduction**

The localization of radio transmitters is an essential element of modern security operations and directly impacts the level of situational awareness in a given area of operation. In a current operational environment, where information superiority is often crucial for tactical superiority, identification and localization of active sources of radio emissions allows for the detection and targeting of the unauthorized emissions (e.g., radios, communication systems, radars), analysis of the structure and location of control systems, counteraction against electromagnetic interference, planning of operational actions (e.g., precise strikes against unauthorized radio devices), and protection of own units by early detection of potential threats. The operation of localization systems in passive mode allows reconnaissance without revealing one’s position. Operational scenarios have changed significantly over the last few years. More and more security operations nowadays involve complex asymmetric environments [1]. Consequently, the sensing and communication requirements

https://doi.org/10.3390/s25237401

_Sensors_ **2025** , _25_ , 7401

_Sensors_ **2025** , _25_ , 7401

2 of 23

for these operations in urban terrain have also changed, emphasizing maximizing spectral and energy efficiency, for instance, in cooperative cognitive radio networks employing energy harvesting to prolong their operational lifetime [2]. This has driven the development of cooperative, communication-centric paradigms such as ISAC (Integrated Sensing and Communication), where existing communication signals, such as 5G NR (New Radio) OFDM (Orthogonal Frequency Division Multiplexing), are reused for device-free passive target localization, thereby enhancing spectral and energy efficiency [3]. Threats are harder to predict and can occur almost anywhere, which is a major challenge. It also means that areas must be persistently monitored by, e.g., Wireless Sensor Networks (WSN), often supported by UAVs (Unmanned Aerial Vehicles), to increase the probability of detection and coverage area. Such an architecture, particularly in Cognitive Radio (CR) networks, introduces significant challenges related to cooperation efficiency and communication overhead, which are addressed by developing advanced fusion rules that reduce the number of required sensing samples without degrading detection performance [4].

It is worth noting that the transmitter localization techniques developed and used in the security sector also apply in the civilian area, which fits into the concept of so-called dual-use. Such applications include the localization of emergency signals, the surveillance of the frequency spectrum in cities and industrial regions, and the detection of unauthorized emission sources, e.g., at airports or other critical infrastructure sites. In both security and civilian applications, the localization of radio transmitters enhances operational security and enables effective management of electromagnetic space.

The problem considered in this article concerns locating a radio signal transmitter. Radio transmitter localization can be classified according to various criteria, such as the data source, measurement technique, or system architecture. In general, two prominent cases related to this issue can be identified. The first one includes active systems, in which the transmitter cooperates with the localization system: it intentionally sends signals according to an established protocol, and receivers or measurement systems can use these signals for precise localization. In such a solution, time synchronization between devices is usually required, and high localization precision can be achieved by knowing the transmission parameters. However, this approach may not be possible or desirable in some applications. Therefore, passive systems that operate without the transmitter’s participation in the localization process have also been developed. In this case, the measurement system receives and analyzes the transmitted signals independently, without cooperating with the emission source. The receivers in such a system passively listen to the electromagnetic environment, ensuring discreet operation when locating unauthorized, hostile, or unknown transmitters. They can be used for signal intelligence (SIGINT), interference detection, or radio spectrum monitoring by regulatory services.

To conclude, it is worth emphasizing that the main motivation for addressing radio transmitter localization is its critical importance to modern security operations, as it directly affects situational awareness in the operational area. In the current operational environment, where information superiority is critical to tactical superiority, identifying, locating, and analyzing unauthorized radio emissions, countering interference, and planning offensive operations is essential. Scenarios involving complex urban environments, which require passive localization systems that enable reconnaissance without revealing one’s position, are particularly challenging. Moreover, advanced localization techniques have significant dual-use applications in the civilian sector, enhancing operational security and electromagnetic spectrum management, such as locating distress signals or detecting unauthorized emission sources. Despite the abundant literature on WSNs, there is a clear gap in a multidisciplinary approach to enhancing situational awareness in heterogeneous sensor

_Sensors_ **2025** , _25_ , 7401

3 of 23

networks that integrate various aspects, such as data fusion and limited node numbers in complex terrain.

### _1.1. Related Works_

One of the most popular techniques for estimating the position of a mobile emitter is based on Measurements of Time Difference of Arrival (TDOA) and Frequency Difference of Arrival (FDOA) by multiple sensors [5,6]. The first method localizes by measuring the difference in the arrival times of electromagnetic waves at different sensors and converting it into distance. Suppose there is relative movement between the target and the sensors. In that case, measurements of the difference in frequency of arrival (FDOA) can be used to improve the accuracy of determining the target’s position and estimate its speed. Another well-known and widely used approach is the Angle of Arrival (AOA) method, which measures the direction of an incoming wave and determines the approximate location of the signal source by selecting the intersection point of the lines marking the directions of reception [7]. An example of an active system is a transmitter operating in a known, controlled environment that uses UWB (Ultra Wideband) technology. An example of the application of such a solution is the localization of an operator by the UGV (Unmanned Ground Vehicle) in the automatic following system [8]. It is also essential to consider conventional locating systems, such as GPS (Global Positioning System), which use the Time of Arrival (TOA) technique [9]. In this situation, the location is directly available by a radio signal source, and access to that information must be set by, for example, authorities or users. In GNSS (Global Navigation Satellite System) applications, especially in critical operations, it is necessary to consider the increasingly common threat of jamming or spoofing. As a result, positioning is impossible or falsified. Assisted GPS (A-GPS) has been developed to provide significantly improved capabilities, helping GPS work better and faster in almost any location, especially in buildings or when satellite signals are weak [10]. A-GPS provides the device with the necessary data via a radio network rather than the slow satellite link [11]. The need to localize user terminals has become a feature of subsequent generations of mobile cellular networks. The development has been from GSM (Global System for Mobile Communications) networks to 5G NR [12].

However, this paper focuses on the passive systems case where the localized transmitter does not cooperate with our system, such as the detection of illegally used transmitters in a given area by authorities controlling the proper use of spectrum resources or in the case of radio-electronic countermeasures (detection and localization of sources of unauthorized radio emissions). Another application of this localization method is determining the transmitter location for creating Radio Environment Maps (REMs) [13]. In this solution, the transmitter location and propagation models estimate the received signal level in the assumed region. Many methods use Received Signal Strength (RSS) to localize the transmitter [14]. These solutions achieve localization by exploring the relationship between the received signal strength and distance via wave attenuation. An example of such a solution could be a localization method supported by a Monte Carlo algorithm to improve accuracy [15]. Another issue in RSS-based methods relates to multiple coexisting sources and a complex propagation environment, especially the shadow effect [16]. Moreover, a Direction Of Arrival (DOA) localization method using convolutional neural networks is proposed to enable high-resolution localization of single or multiple radio frequency sources, even in challenging scenarios with low Signal-to-Noise Ratios (SNR) and closely spaced emitters [17]. A slightly different approach to localization was presented in the study [18], which examined the limitations of positioning accuracy using magnetic field data by comparing various fingerprinting algorithms. With the rapid development of UAVs, they have also found applications to increase the capabilities and efficiency of wireless

_Sensors_ **2025** , _25_ , 7401

4 of 23

sensor networks, including, among others, expanding the range of sensors by placing them on board the UAV, using the flying platform to collect data from sensor nodes (minimalization of sensor energy consumption) [19], and applying them in disaster management systems [20]. In the literature, one can also find works that focus on the fundamental task of locating radio transmitters, using the innovative Signal Doppler Frequency (SDF) method with the use of unmanned aerial vehicles as mobile receiving platforms, which is a distinguishing feature of the method compared to traditional techniques that require multiple stationary sensors [21,22]. Drone swarms are also used to detect and localize sources of electromagnetic emissions [23].

An essential issue in the literature is the location of sensors used in the spectrummonitoring process, accounting for their parameters and propagation conditions [24]. Some works also focus on the optimization problem of selecting a subset of sensors from the deployed devices [25]. These techniques aim to optimize transmitter localization accuracy while constrained by limited resources. Although many studies on WSNs have been conducted [26,27], a multidisciplinary approach to enhancing situational awareness in heterogeneous sensor networks remains lacking. These studies strongly focus on specific sensor network aspects, e.g., data fusion algorithms [28], power efficiency [29], or a limited number of nodes [30] in homogeneous terrain.

### _1.2. Problem Definition_

The proposed solution, which is described in detail in Section 2, is assumed to be an additional functionality for a network of nodes monitoring spectral resources, whose primary task is to detect radio signals in specific frequency bands. It integrates seamlessly with existing spectrum-monitoring networks, leveraging their primary detection capabilities to provide valuable location estimates without requiring new hardware or additional sensing effort, thereby extending the system’s overall utility. Based on the detection results from individual nodes and other data (described in detail in the next section), it is possible to estimate the transmitter’s location. It is worth emphasizing that no additional equipment or monitoring time is required to apply the proposed solution. The only effort required is to perform an additional calculation. The presented algorithm can also be used in a cognitive radio network, with spectrum-monitoring functionality as an additional element that enhances situational awareness. The considered method can extend the functionality of any distributed spectrum-monitoring system in both civilian and security domains. In summary, the proposed approach assumes the existence of a network of nodes performing the spectrum monitoring and detection process. On this basis, extending the existing system’s capabilities is possible by estimating the transmitter’s location. When operating several sensors within a network monitoring a given area and frequency range, it is also worth considering whether the results returned by individual sensors relate to the same transmitter. The presented algorithm uses radio signature/fingerprint methods for this purpose. Moving on to the issues linked to the proposed method, it should be noted that each sensor’s detection area depends on its location (propagation conditions), detector parameters (e.g., sensitivity), and the power level of the detected radio signal source. Those factors determine the radio link budget, i.e., received signal power in the detector (Figure 1).

_Sensors_ **2025** , _25_ , 7401

5 of 23


**Figure 1.** Radio link budget.

The foundational context of spectrum sensing in CR networks is comprehensively reviewed in [31], which provides essential background by classifying sensing techniques, detailing Energy Detection (ED), and emphasizing the role of Cooperative Spectrum Sensing (CSS) as a solution to critical challenges like fading, shadowing, and noise uncertainty. The core mechanisms of cooperative ED under complex propagation conditions are described in [32]. It presents a rigorous analytical framework for ED-based CSS over channels featuring multipath fading (Rayleigh) and shadowing (lognormal). This seminal work investigates data fusion (using techniques such as Square-Law Combining) and decision fusion (using the generalized k-out-of-n rule), deriving exact probabilities while explicitly accounting for reporting channel errors. Other operational challenges arise in practical scenarios, e.g., analyzing CSS using ED in the highly challenging low-SNR regime (0 dB to _−_ 25 dB) over Rayleigh fading channels. Ref. [33] presents a study that compares the performance metrics of various hard decision combining rules (OR, AND, L out of K) used at the Fusion Center (FC), demonstrating how spatial diversity enhances detection capability even under severe signal degradation. In addition, there are fusion methodologies involving different types of detectors, such as cooperative sensing in heterogeneous sensor networks, where nodes possess varied capabilities (e.g., combining ED statistics with eigenvalue-based detection statistics, such as Maximum Eigenvalue or Scaled Largest Eigenvalue) [34]. There are also advanced techniques for mitigating channel quality heterogeneity. In [35], the Authors examine CSS in fading environments and propose using optimization techniques to assign optimal weight vectors to cooperating sensors within a distributed detection and data fusion model. This approach enhances detection efficiency when nodes face non-uniform SNR values due to varying environmental factors and propagation effects. In general, results from multiple sensors (cooperative detection) increase detection efficiency [36]. Additional information on the location of individual detectors allows for estimating the area of the radio signal source. We can consider two cases for the analyzed sensor network: unknown or known operating areas. In the first case, it may be an ad hoc operation in an unknown area, without the option to obtain environmental data beforehand. To calculate the detection range based on the link budget, one can use statistical propagation models that estimate path loss for a given terrain type (e.g., free space, suburban, urban). However, they do not consider the specificity of a given area and

_Sensors_ **2025** , _25_ , 7401

6 of 23

terrain obstacles (buildings, forests, etc.). The designated areas are circles centered on each detector’s location, with a given radius (Figure 2a).


<!-- Start of picture text -->
( a )  ( b )<br><!-- End of picture text -->

**Figure 2.** ( **a** ) Estimated radio signal source activity areas for an unknown location without additional data; ( **b** ) Estimated radio signal source activity areas for a known location with additional data. (The red dots means detectors.)

In a known area, a Digital Terrain Model (DTM) can be used. Knowing the site-specific elements, one can obtain a more accurate link budget that reflects realistic conditions. The estimated areas of radio signal source activity take irregular shapes, depending on the topography, and indicate transmitter locations much more precisely (Figure 2b). In the planning phase, it is also possible to analyze and select the detector locations. By fusing information from more sensors the uncertainty of the emitter whereabouts can often be significantly reduced. By using appropriate algorithms, detections of a source, as well as the lack of detections, can be used to improve estimation. The quality of the fusion depends to a great extent on the geographical distribution of radio detectors.

In this article, the authors do not specify the type of detector used but focus on the detector results and their potential for estimating the localization of radio signal sources.

### _1.3. Contributions and Paper’s Structure_

The paper presents a cooperative approach to the fusion of radio detection data (both positive and negative). It proposes a framework for aggregating information from multiple sensors to reduce the uncertainty of the estimated transmitter location. This work’s novelty and practical significance lie in offering a comprehensive, multi-dimensional framework for cooperative localization of radio signal sources to improve situational awareness. The method uses data collected during real-life monitoring of the radio spectrum. After additional information is taken into account, the transmitter’s estimated location is determined. In this respect, it can be treated as an extension of the functionality of classical detection in electromagnetic space. This paper presents a method for collaborating with other systems, which can be used both to support the system’s work (to obtain additional information, such as transmitter power or antenna height, which is crucial for calculating the radio link budget) and to upload the results of its work to a data fusion system (can be part of a more complex system of heterogeneous sensors, each of which brings different added value). Unlike other works focusing on specific measurement techniques or challenges, this paper presents a novel methodology for combining and processing information (even binary) from various radio detection sensors and environmental data, to estimate the emitter’s whereabouts with better precision, thus increasing the operational efficiency.

_Sensors_ **2025** , _25_ , 7401

7 of 23

The main contributions of this paper are summarized below:

- Analysis of the current state of radio transmitter detection, resulting in the concept of a method enabling the expansion of functionality to include determining the transmitter’s location zones.

- Implementation of a flexible, passive approach to determining transmitter location in a simulation environment.

- Detailed research and analysis of results for the defined requirements and research scenario, demonstrating the benefits of using the proposed approach. Identification and confirmation of the significance of detection data indicating the absence of a signal in estimating the signal source’s location.

- Demonstration of the possibility of combining the proposed approach with other data (e.g., context and terrain data) and systems to achieve synergy between solutions.

Table 1 compares our proposed cooperative localization framework with conventional approaches, highlighting the strategic advantages enabled by its multifaceted design. The architecture integrates passive operation with existing spectrum-monitoring functionality, enabling accurate localization without the synchronization costs inherent in methods such as TDOA/FDOA or the need for dedicated infrastructure. Furthermore, the framework establishes a robust, energy-efficient solution for refining transmitter location zones by fusing simple binary detection results with multidimensional environmental data, such as Digital Terrain Elevation Data (DTED).

**Table 1.** Comparison of the proposed solution with existing approaches.

|**Novelty/Feature**|**Existing Approaches**|**Goal**|**Remarks**|
|---|---|---|---|
|Passive operation &<br>architecture|TDOA/FDOA requires strict<br>time/frequency<br>synchronization; UWB<br>requires specialized active<br>infrastructure/anchors; GNSS<br>relies on external satellite<br>signals|Low resource consumption<br>and cost, stealthy operation,<br>and utilization of existing<br>sensing platforms|The proposed approach is inherently passive,<br>leveraging data from existing Spectrum<br>Monitoring/Cognitive Radio sensors; it avoids<br>the high overhead and synchronization costs|
|Extension of existing<br>functionality|Dedicated localization<br>systems, e.g., SDF<br>implemented on moving<br>UAVs, dedicated professional<br>TDOA/FDOA systems|Provide localization<br>capability as an integrated<br>feature of existing cognitive<br>radio/spectrum-monitoring<br>networks for situational<br>awareness enhancement|Our method is an additional functionality for<br>networks already performing spectrum sensing,<br>such as those relying on energy detection; it is<br>not intended to compete directly with<br>high-precision (but often resource-intensive)<br>methods like TDOA/FDOA or UWB, but rather<br>to complement them by providing estimated<br>location zones based on binary data where other<br>methods may be unavailable or too costly<br>to deploy|
|Fusion of binary<br>(positive/negative)<br>detection results|Classical CSS focuses on<br>maximizing detection<br>probability for spectrum<br>access; RSS-based localization<br>relies on raw signal strength;<br>SDF is based on complex<br>geometric processing of<br>Doppler shifts|Enhanced cooperative<br>efficiency and robustness to<br>noise uncertainty with<br>minimal signaling overhead|The proposed solution uses simple binary results<br>(the fusion of both positive and negative<br>detection results) with minimal data transfer,<br>contributing to energy efficiency; this is<br>complementary to (rather than competing<br>directly with) high-precision systems|
|Multi-dimensional fusion<br>leveraging real<br>environmental/context data|Traditional RSS-based<br>ranging assumes simple path<br>loss models; SDF relies on<br>moving sensors and<br>specialized Doppler<br>processing|Robustness and accuracy in<br>complex urban/NLOS<br>environments by precisely<br>defining detection/exclusion<br>zones|Incorporates multi-dimensional data, notably<br>DTED, sensor, and (if known) transmitter<br>parameters, allowing highly accurate path loss<br>calculation, essential for non-uniform urban<br>environments; this contrasts with localization<br>methods relying purely on geometric<br>measurements or simplistic path loss<br>assumptions|


The rest of this paper is organized as follows. Section 2 presents the proposed solution, including a detailed description of the authors’ method. Section 3 contains the research

_Sensors_ **2025** , _25_ , 7401

8 of 23

part of the considered solution, including assumptions, research scenario, and discussion of the results. Finally, concluding remarks are outlined in Section 4.

## **2. Proposed Solution**

What seems to be lacking is a multidisciplinary approach to situation awareness enhancement based on a heterogeneous sensor network. In that case, knowledge more effectively reflects reality. Dedicated sensors can be used, whose task is only to conduct spectrum monitoring, or platforms that use cognitive radio technology, which transmit with other users and perform sensing to improve electromagnetic awareness [37–39]. From an operational point of view, the more complex and dynamic the environment, the more relevant information is needed. Thus, in complex scenarios, deploying many sensors and pervasive computing must be complemented by an adaptive sensing and fusion capability to extract relevant information for mission success. The basic information obtained in the radio spectrum-monitoring process is awareness of radio emissions in the specified bands. Many radioactivity detectors exist, e.g., energy, feature-based, cyclostationarity, etc. The detection result is information about a radio signal activity at a given frequency. When the detector cooperates with the classifier, it can also determine the transmission type for identification purposes (authorized or unauthorized entities). The proposed algorithm further contributes to situational awareness by indicating the estimated position of the radio transmitter (signal source). This solution demonstrates how the localization of a radio signal source (transmitter) using radio detectors (sensors) can be used for situational recognition. Figure 3 presents an example illustration of the proposed system application. Sensors (S1, S2, S3) represent a distributed radio detector network that passively monitors spectral resources. Each sensor in the network performs a detection process and generates a simple binary result: either positive if a signal is detected, or negative if no signal is detected. Transmitters (T1–T5) are radio signal sources that the system aims to locate. The arrows in the diagram, pointing from transmitters to sensors, represent the detection relationship. An arrow indicates that a given transmitter is within the detection range of a specific sensor, which depends on factors like transmitter power, sensor sensitivity, and propagation conditions. Conversely, the absence of an arrow signifies that the transmitter cannot be detected by that sensor (e.g., outside its coverage area). Fusion Center (FC) is the central element of data aggregation and fusion. As indicated by the arrows from the sensors to the Fusion Center, the FC receives the binary sensing results from all individual sensors in the network. The core algorithm is executed here to process the collected data to determine the transmitter’s location.

To provide a comprehensive overview of the proposed methodology, Figure 4 illustrates the top-level functional architecture of the cooperative passive localization system. This framework visualizes the sequence of data-processing and fusion steps used to leverage distributed radio-detection results for improved situational awareness. The process begins with distributed sensing, in which individual sensors monitor the spectrum and produce simple binary results indicating the presence or absence of a signal. These outcomes are forwarded to the Fusion Center, where they are received and split into positive and negative sets (data aggregation). Crucially, the methodology incorporates simultaneous link budget calculations. This step uses inputs such as Digital Terrain Elevation Data and sensor and transmitter parameters (e.g., power and antenna height) to model the theoretical detection ranges for each sensor. The core localization procedure is divided into the following functional blocks:

- Positive result processing: analyzes detections to estimate potential location areas; this stage is designed with a power adjustment loop to resolve scenarios where indi-

_Sensors_ **2025** , _25_ , 7401

9 of 23

   - vidual sensor coverage areas initially fail to overlap, suggesting an underestimated transmitter power assumption,

- Negative result processing: analyzes non-detections to estimate areas where the transmitter is confirmed not to be located,

- Final fusion and location refinement: combines positive and negative processing results to refine the estimated location.


<!-- Start of picture text -->
S – Sensor<br>T – Transmitter<br>FC – Fusion Center<br>S1<br>T2<br>T1<br>FC<br>T4<br>S3 T5<br>T3<br>S2<br><!-- End of picture text -->

**Figure 3.** Example illustration of the proposed system application.


<!-- Start of picture text -->
Distributed sensing Positive results processing<br>Monitoring and detection by individual  Individual and cooperative results analyzing<br>sensors to estimate transmitter locations (including<br>power adjustment loop)<br>Data aggregation Negative results processing<br>Receiving and dividing results from sensors Individual and cooperative results analyzing<br>to estimate the areas where the transmitter is<br>not located<br>Link budget calculations Final fusion and location refinement<br>Propagation calculation for individual  Combination of positive and negative results<br>sensors using DTED and parameters processing to refine the estimated locations<br>Output data<br>Estimated transmitter<br>locations<br><!-- End of picture text -->

**Figure 4.** Top-level functional block diagram of the proposed cooperative passive localization system.

This integrated approach yields the output data—the estimated transmitter locations.

_Sensors_ **2025** , _25_ , 7401

10 of 23

The proposed solution assumes that the analyzed area, as depicted in Figure 3, is divided into discrete subsets of a specific size and represented by a matrix containing geographic coordinates for each bin:


### where

- _m_ , _n_ —indices of the matrix **_C_** that define its size,

- _cmn_ —geographical coordinates of bins.

The number of all bins is equal to the number of elements of the matrix **_C_** :


_Ns_ sensors are placed in the analyzed area, and each sensor (depending on its location and parameters, and also taking into account propagation conditions determined by the terrain profile as well as obstruction/shadowing effects) can detect the radio signal generated by transmitters located in specific ranges. For a given sensor _s_ , a matrix **_D_**<sup>(</sup><sup>_s_)</sup> of the same dimensions as matrix **_C_** can be determined, containing the values of:

- 0—indicating the inability to detect a signal generated by a transmitter located in a specified bin;

- 1—indicating the possibility of detecting such a signal:


### where

- _s_ —sensor index,

- _s ∈{_ 1, . . . , _Ns}_ ,

- _Ns_ —number of sensors placed in a given area.

Considering a given bin, let introduce ( _i_ , _j_ ) representing its indices in the analyzed matrix **_D_**<sup>(</sup><sup>_s_)</sup> . Depending on the number of sensors used, their locations and parameters, and the power of the localized transmitter, a given bin may be monitored by more than one sensor. In such a case, an opportunity arises to leverage this fact when analyzing the results. Let us define a matrix containing values for each bin, denoting the number of sensors that cover a given part of the area with their detection range:


Let us also introduce the notation of _o_ for the variable representing the individual elements in the above matrix.

To facilitate further study, we now switch from matrix notation to set notation, denoting each matrix element by the corresponding index pair in a set. From the perspective of subsequent analysis, the intervals for which these sensor matrices **_D_**<sup>(</sup><sup>_s_)</sup> contain the value 1 are of particular importance. For each sensor, let define a set containing the indices ( _i_ , _j_ ) of such bins:


The content of the above set for each sensor _s_ in conjunction with the matrix **_C_** defines a certain geographic area composed of discrete fragments, and the size of such a set reflects

_Sensors_ **2025** , _25_ , 7401

11 of 23

the area of the terrain (given the known size of a single bin). Assuming that each sensor performs the process of monitoring and detection of the radio environment, in the simplest approach it returns one of two possible results: _s_ —detection (presence) of a signal within the monitored range (positive result), or _M_<sup>(</sup><sup>_s_)</sup> = 0—no signal (negative result). Depending on the _M_<sup>(</sup><sup>_s_)</sup> results, _R_<sup>(</sup><sup>_s_)</sup> sets will also be used differently in subsequent processing steps. Let us denote as _R_<sup>(</sup> _p_<sup>_s_)</sup> the set of bins indices, determined in the case of a positive result of sensor _s_ detection ( _M_<sup>(</sup><sup>_s_)</sup> = 1), in which the transmitter is potentially located. Alternatively, in a situation where sensor _s_ returns a negative detection result ( _M_<sup>(</sup><sup>_s_)</sup> = 0), the _Rn_<sup>(</sup><sup>_s_)</sup> set will denote the area in which the presence of the transmitter is not estimated. Therefore, let us denote by _Ns_ , _p_ —the number of sensors reporting a positive result, while by _Ns_ , _n_ —the number of sensors reporting a negative result, and then the equality occurs:


In the subsequent processing steps, resulting in the determination of the estimated transmitter localization, it is assumed that at least one sensor returns a positive result ( _Ns_ , _p >_ 0). Suppose none of the sensors report a positive result ( _Ns_ , _p_ = 0). In that case, it means there is no transmitter in the analyzed area, or that it is located outside the sensors’ detection range. If the detections can be associated with an identified transmitter (e.g., using radio fingerprint recognition), then results _R_<sup>(</sup> _p_<sup>_s_)</sup> from individual sensors can be fused. To ensure that the different sensors provide information about the same transmitter, it is also essential to synchronize the timing of sensing operations (or timestamp each result) and to frequency-match (monitor on the same frequency bands).

At this stage, having the determined sets for individual sensors, it is already possible to determine the potential areas of transmitter location ( _R_<sup>(</sup> _p_<sup>_s_))andzoneswhereitdoes</sup> not occur ( _R_<sup>(</sup> _n_<sup>_s_)).The next steps can then proceed to fuse these results to more precisely</sup> determine the location of the transmitter. The fusion of information from several sensors reporting the detection is carried out by finding the intersection of _R_<sup>(</sup> _p_<sup>_s_):</sup>


The _Rp_ set is the common part of the individual _R_<sup>(</sup> _p_<sup>_s_)</sup> sets. On the other hand, to determine the area where the transmitter is not present, _the union o f R_<sup>(</sup> _n_<sup>_s_)</sup> _is required_ :


Note that no identification of sources is required to compute _Rn_ . Using the above aggregated information, one can finally determine a set that contains the indices of bins in which the position of the transmitter is estimated:


In order to provide the size of the designated area, the size of this set (number of bins) can be calculated:


Algorithm 1 presents the method for estimating the area of radio signal source activity in pseudo-code. The algorithm includes successive processing steps to analyze results for the same transmitter, but in general, the proposal is designed to handle multiple

_Sensors_ **2025** , _25_ , 7401

12 of 23

transmitters. The procedure for estimating the location of each signal source is analogous to the single case presented below. In such cases, additional functionality, such as a radio signature/fingerprint [40,41], is needed to distinguish between transmitters.

**Algorithm 1** _(Estimating the area of radio signal source activity)_

**Input:** sensing results from individual sensors ( _M_<sup>(</sup><sup>_s_)</sup> ), sensors locations, sensors parameters (sensitivity, antenna height), transmitter parameters (power, antenna height), and Digital Terrain Elevation Data.

1. Divide sensor results into two groups:

   - #1—contains indexes of sensors that detected the presence of the signal ( _M_<sup>(</sup><sup>_s_)</sup> = 1),

   - #2—contains indexes of sensors that did not detect the presence of the signal ( _M_<sup>(</sup><sup>_s_)</sup> = 0).

2. Get the first set #1.

3. Estimate transmitter locations _R_<sup>(</sup> _p_<sup>_s_)</sup> based on positive results from individual sensors.

4. Estimate transmitter locations based on all positive results—intersection of the _R_<sup>(</sup> _p_<sup>_s_)</sup> _Ns_ , _p_

sets ( _Rp_ = � _R_<sup>(</sup> _p_<sup>_s_)).</sup> _s_ =1

**if** the estimated transmitter area is empty ( _Rp_ = ∅) **then**

      5. Increase transmitter power _PT_ .

      6. Back to point 3.

   - **end if**

7. Get the second set #2.

8. Estimate the areas _R_<sup>(</sup> _n_<sup>_s_)</sup> in which the transmitter is not located based on negative

   - results from individual sensors.

9. Estimate the area in which the transmitter is not located based on all negative _Ns_ , _n_

results—the sum of the _R_<sup>(</sup> _n_<sup>_s_)</sup> sets ( _Rn_ = � _R_<sup>(</sup> _n_<sup>_s_)).</sup> _s_ =1

10. Estimate transmitter locations based on all available (positive and negative) results— difference between sets _Rp_ and _Rn_ ( _Rp_ , _n_ = _Rp\Rn_ ).

11. **Output:** estimated transmitter locations _Rp_ , _n_ .

The required inputs for the algorithm are: sensing results from individual sensors, indicating either the presence ( _M_<sup>(</sup><sup>_s_)</sup> = 1) or absence ( _M_<sup>(</sup><sup>_s_)</sup> = 0) of a signal; the geographical locations of the sensors; sensor parameters, such as sensitivity and antenna height; transmitter parameters, like power and antenna height, which can be obtained from other systems or contextual information; Digital Terrain Elevation Data to account for propagation conditions. In the first step, the results are segregated. The data from spectrum monitoring carried out by individual sensors is divided into two subsets. The first is a set of results that indicate the presence of a radio signal ( _M_<sup>(</sup><sup>_s_)</sup> = 1), while in the second one, the results of the absence of this signal are stored ( _M_<sup>(</sup><sup>_s_)</sup> = 0). Then processing positive detections begins by estimating the potential location area, denoted as _R_<sup>(</sup> _p_<sup>_s_), for each sensor</sup> that reported a positive result. This area represents all possible locations from which a transmitter could have been detected by that specific sensor, based on the radio link budget. To perform this process, it is necessary to provide information on the transmitter power, sensor parameters (location, sensitivity, and antenna height), and the terrain elevation model, including buildings, if available. At this point, it is worth emphasizing that the proposed solution can interact with other systems. For example, the transmitter power and antenna height (required for the calculation) can be determined based on different

_Sensors_ **2025** , _25_ , 7401

13 of 23

data sources. In such a situation, one can use contextual information, for example, on transmitters operating in the analyzed frequency band, transmitters located in a given area (reconnaissance information), or unauthorized equipment (e.g., jamming stations). As part of this stage, it is necessary to perform calculations to determine the path loss values on individual links. In this case, one can use ready-made solutions, e.g., HTZ Warfare [42], or develop one, as in the article [43]. The more faithfully the real conditions are reflected, the more accurate the determined location. Next, the algorithm fuses the information from all positive results by calculating the intersection of all individual _R_<sup>(</sup> _p_<sup>_s_)</sup> sets. According to all sensors that detected it, the transmitter is potentially located in this common area. Within the 4th point of the algorithm, the power adjustment loop is executed if needed. The algorithm checks if the resulting intersection area is empty. An empty set indicates that the estimated areas from individual sensors do not overlap, which could be due to an incorrect (underestimated) transmitter power assumption. In that case, the assumed transmitter power must be increased, and the process must be repeated from the previous step to recalculate the intersection. The algorithm then processes the group of sensors with negative results. For each of these sensors, it estimates the area _Rn_<sup>(</sup><sup>_s_)</sup> where the transmitter is not located. This is the area within the sensor’s theoretical detection range where the signal was not found. In the following step, the algorithm aggregates all negative information by calculating the union of the individual _Rn_<sup>(</sup><sup>_s_)</sup> sets. This combined area represents all locations where the transmitter is confirmed to be absent, based on negative detections. The final and most crucial step is refining the location estimate by combining positive and negative results. This is done by taking the set difference between the area derived from positive detections ( _Rp_ ) and the area excluded by negative detections ( _Rn_ ). The algorithm’s output is the final set _Rp_ , _n_ , which represents the estimated geographical locations of the radio signal source. This entire procedure is designed to be repeated for different transmitters, which can be distinguished using methods like radio fingerprinting.

The results of the radio localization process can be further enhanced by considering the context and the knowledge about the areas where the transmitter can/cannot be positioned. For example, certain areas are not accessible to the platforms typically carrying the transmission equipment due to deep water, swamps, dense forests, steep slopes, or heavily defended areas. Inherently uncertain information about such areas can be represented using probabilistic context maps, which can be fused with the outputs of the radio localization algorithm using Context-boosted Particle filters [44]. This is a straightforward Bayesian fusion method that can efficiently handle uncertain context knowledge about mobility and the complex geometric shapes of the possible transmitter locations estimated by the presented algorithm. Moreover, this approach is suitable for fusing radio localization outputs with other sensors observing dynamic targets and for assessing the target’s whereabouts in surveillance gaps, an essential ability for tracking unauthorized entities [45].

## **3. Simulation Studies and Results**

The proposed solution presented in Section 2 has been implemented in MATLAB 2024b. This part contains the assumptions, research scenario, results, interpretation, and discussion.

### _3.1. Assumptions and Scenario_

The 2 km _×_ 2 km urban area was selected for the tests, with four sensors placed at arbitrary locations (Figure 5).

_Sensors_ **2025** , _25_ , 7401

14 of 23


<!-- Start of picture text -->
( a )  ( b )<br><!-- End of picture text -->

**Figure 5.** ( **a** ) Analyzed area with sensor locations on Google Maps; ( **b** ) Analyzed area with sensor locations on the map with terrain data for path loss calculations. (The red dots means sensors).

The area shown in Figure 5 was discretized into 1681 cells (i.e. bins), each measuring 50x50 meters. In the experiments, the transmitter was systematically moved through the 1681 locations, each corresponding to the center of a cell. For each bin, potential transmitter locations were estimated according to the presented method. The radio environment module calculated path-loss values between radio transmitters and sensors [46]. During the computations, this module considers the digital terrain model and shadowing effects introduced by buildings. The received signal level at the sensor input, which enables correct signal detection, was set to _−_ 110 dBm. Radio link budget calculations (i.e., path loss, sensor sensitivity, and assumed transmitter power) were performed for each potential transmitter location to determine each sensor’s coverage area. According to the proposed algorithm, combining results from multiple sensing devices enables more precise estimation of the transmitter location. A coverage factor ( _CF_ ) measure was introduced to quantify the size of the estimated area of the radio transmitter location:


where


This metric shows the percentage of the calculated radio signal activity region relative to the whole area. The lower the value of the coverage factor, the more precise is the estimate of the location of the signal emitter.

### _3.2. Results and Discussion_

This section presents the simulation results of the proposed algorithm based on the detection results from the four sensors presented in the scenario. Figure 6 shows the coverage map for cooperating sensors, presented as a graphical representation of the **_O_** matrix for a fixed transmitter power level. Note, the figure does not show the estimated whereabouts of the transmitter. Instead, the color of each bin corresponds to the number of sensors that would cover the emitter if it were in that bin. As mentioned earlier, there may be bins in the analyzed area that are outside the sensors’ detection range (marked in white). The designation of such zones is also a significant outcome, especially from a security operations perspective. Thanks to such an analysis, additional sensors can be deployed to

_Sensors_ **2025** , _25_ , 7401

15 of 23

cover a hitherto unmonitored area or to provide physical protection for specific zones. In other cases, individual colors indicate the number of sensors ( _o_ ) covering a given bin.


**Figure 6.** Coverage map for cooperating sensors ( **_O_** matrix) for a transmitter power of _−_ 10 dBm.

In the next step, the coverage factor values were calculated assuming the transmitter appears in each bin, with full cooperation from all four sensors. These simulations were carried out in two steps to observe the impact of considering the different types of results. In the first one, only the positive results returned by the sensors were analyzed ( _M_<sup>(</sup><sup>_s_)</sup> = 1). On the other hand, in the second case, both positive ( _M_<sup>(</sup><sup>_s_)</sup> = 1) and negative ( _M_<sup>(</sup><sup>_s_)</sup> = 0) were taken into account. The results of the coverage factor values in graphical form are shown in Figures 7 and 8 for the first and second cases, respectively. Note, the figures do not show the estimated whereabouts of the transmitter. Instead, the color of each bin corresponds to the CF that would be obtained if the emitter were located in that bin. A coverage factor of zero indicates bins outside the sensors’ detection range. The importance of considering both types of results is evident in comparing, e.g., the maximum _CF_ values for both cases. When only positive values are considered, the maximum _CF_ value is 45.27%. This rate can be significantly reduced when negative results are also considered. Then the maximum _CF_ value decreases to 14.81%, significantly more accurately estimating the transmitter’s position.

Figures 9 and 10 show the coverage factor calculations for different transmitter powers and sensor configurations (individual sensors and the cooperation of several sensors, where S1 means sensor no. 1, S2—sensor no. 2, S3—sensor no. 3, and S4—sensor no. 4). In this case, due to the large number of possible variants, the analysis focuses on the scenario in which the algorithm considers only positive outcomes (i.e., signal detections). As shown earlier, additional information about negative results (i.e., the absence of signal detection by a given sensor) can also be incorporated, significantly improving transmitter localization accuracy. In each sensor configuration, as the transmitter’s power increases, the coverage factor also increases, i.e., the area of potential transmitter locations expands. Analyzing results from individual sensors, it can be seen that the estimated area size depends on the sensor’s location; e.g., sensor no. 4, with low transmitter power levels, has smaller coverage factor values than the other three sensors due to its location between buildings. On the other hand, if a transmitter is within its coverage area, determining its location will be more accurate. When information from an increasing number of sensors is considered, a

_Sensors_ **2025** , _25_ , 7401

16 of 23

more precise estimate of the transmitter’s position can be obtained (with a smaller coverage factor). The presented results illustrate the importance of determining transmitter power (based on contextual information from other sources, as mentioned earlier).


**Figure 7.** Coverage factor map for cooperating sensors considering only positive ( _M_<sup>(</sup><sup>_s_)</sup> = 1) results for a transmitter power of _−_ 10 dBm.


**Figure 8.** Coverage factor map for cooperating sensors considering both positive ( _M_<sup>(</sup><sup>_s_)</sup> = 1) and negative ( _M_<sup>(</sup><sup>_s_)</sup> = 0) results for a transmitter power of _−_ 10 dBm.

Based on the simulations performed, let us consider an example scenario of the proposed algorithm’s operation for the incorrect determination of transmitter power (missing or incomplete contextual information). In the figures below, the bins where the transmitter position is estimated are marked in gray. Let us assume an initial transmitter power of _−_ 40 dBm. If, during operation, both sensor no. 1 and sensor no. 2 return a positive detection result, the transmitter power should be increased, as the areas estimated by the individual sensors do not overlap (Figure 11). Such a variant has been accounted for in the proposed algorithm. After changing the assumed transmitter power level to, for example, _−_ 30 dBm, the estimated area (marked in gray) of the transmitter location for individual sensors increased, as shown in Figure 12.

_Sensors_ **2025** , _25_ , 7401

17 of 23


**Figure 9.** Coverage factor values for individual sensors considering only positive ( _M_<sup>(</sup><sup>_s_)</sup> = 1) results for different transmitter power levels.


**Figure 10.** Coverage factor values for cooperating sensors considering only positive ( _M_<sup>(</sup><sup>_s_)</sup> = 1) results for different transmitter power levels.

_Sensors_ **2025** , _25_ , 7401

18 of 23


<!-- Start of picture text -->
( a )  ( b )<br><!-- End of picture text -->

**Figure 11.** Estimated area of radio signal sources activity for transmitter power = _−_ 40 dBm ( **a** ) based on sensor no. 1 results; ( **b** ) based on sensor no. 2 results.


<!-- Start of picture text -->
( a )  ( b )<br>( c )<br><!-- End of picture text -->

**Figure 12.** Estimated area of radio signal sources activity for transmitter power = _−_ 30 dBm ( **a** ) based on sensor no. 1 results; ( **b** ) based on sensor no. 2 results; ( **c** ) based on sensors no. 1 and 2 results.

Considering the results from both sensors, the coverage factor is about 3.5% (Figure 12c)—further increases in transmitter power result in a larger estimated transmitter

_Sensors_ **2025** , _25_ , 7401

19 of 23

location area. To illustrate the gain from using the proposed algorithm with several sensors, additional tests were conducted with the transmitter power set to _−_ 10 dBm. Firstly, Figure 13 shows the estimated coverage areas of individual sensors. Figure 14a presents the aggregated outcome based on the results from sensors no. 1 and 2, assuming that both detected a radio signal from the same transmitter. As shown, the designated area (coverage factor = 11.36%) has been significantly reduced. In the presented scenario, it was assumed that sensor no. 3 did not return any, while sensor no. 4 returned a result without a radio signal (negative result). Based on this result, the estimated location of the radio transmitter is further constrained (coverage factor = 6.54%), as shown in Figure 14b.


<!-- Start of picture text -->
( a )  ( b )<br>( c )<br><!-- End of picture text -->

**Figure 13.** Estimated area of radio signal sources activity for transmitter power = _−_ 10 dBm ( **a** ) based on sensor no. 1 results; ( **b** ) based on sensor no. 2 results; ( **c** ) based on sensor no. 4 results.

_Sensors_ **2025** , _25_ , 7401

20 of 23


<!-- Start of picture text -->
( a )  ( b )<br><!-- End of picture text -->

**Figure 14.** Estimated area of radio signal sources activity for transmitter power = _−_ 10 dBm ( **a** ) based on sensor no. 1 and 2 results; ( **b** ) based on sensor no. 1, 2, and 4 results.

## **4. Conclusions**

This article presents the concept of using radio detectors that cooperate to monitor radio signal sources and estimate their locations. Using the proposed approach, one can improve situational awareness efficiency. The results confirm that the cooperative approach significantly improves situational awareness quality. An indisputable advantage of the proposed solution is its ability to operate without additional costs—i.e., without additional sensing—by leveraging information from the detection process already carried out. A proposed method for localizing radio signal sources to enhance situational awareness in a multi-context approach might be integrated with, e.g., radio direction finders as a first step in the localization procedure. Additionally, in the security context, in combination with image recognition, it can significantly reduce the search area for threats and speed up operational activities. Moreover, during the mission planning phase, the proposed solution, combined with map information, can also be used to determine whether sensors cover an area of interest or indicate potential locations of the radio signal source, while accounting for building infrastructure. Another element of the multi-context approach is the use of transmitter power information from various data sources and radio signature methods to determine whether results reported by individual sensors are related to the same transmitter. Furthermore, thanks to a heterogeneous sensor network and the combination of results from different types of detectors, it is possible to build a complete situational awareness that supports various functionalities, such as asset tracking and even jammer localization. The authors plan to continue researching additional sensors and to combine this information with the results of image recognition and radio fingerprint solutions. Finally, the signal strength received by individual sensors can also be considered to estimate the transmitter’s potential location even more accurately.

**Author Contributions:** Conceptualization, K.M. and P.S.; methodology, K.M. and P.S.; software, K.M.; validation, K.M., P.S. and G.P.; formal analysis, K.M., P.S. and G.P.; investigation, K.M. and P.S.; resources, K.M.; data curation, K.M.; writing—original draft preparation, K.M. and P.S.; writing—K.M. and P.S.; visualization, K.M.; supervision, K.M. and P.S.; project administration, K.M.; funding acquisition, P.S. All authors have read and agreed to the published version of the manuscript.

**Funding:** This research received no external funding.

_Sensors_ **2025** , _25_ , 7401

21 of 23

**Data Availability Statement:** The data presented in this study are available on reasonable request from the corresponding author.

**Acknowledgments:** This research was prepared within the framework of the grant no. UGB/22059/2025/WAT, sponsored by the Military University of Technology (WAT), Poland.

**Conflicts of Interest:** The authors declare no conflicts of interest. The funders had no role in the design of the study; in the collection, analyses, or interpretation of data; in the writing of the manuscript; or in the decision to publish the results.

## **Abbreviations**

The following abbreviations are used in this manuscript:

AOA Angle of Arrival CF Coverage Factor CR Cognitive Radio CSS Cooperative Spectrum Sensing DOA Direction Of Arrival DTED Digital Terrain Elevation Data DTM Digital Terrain Model ED Energy Detection FC Fusion Center FDOA Frequency Difference of Arrival GNSS Global Navigation Satellite System GPS Global Positioning System GSM Global System for Mobile Communications ISAC Integrated Sensing and Communication NR New Radio OFDM Orthogonal Frequency Division Multiplexing REM Radio Environment Map RSS Received Signal Strength SDF Signal Doppler Frequency SIGINT Signal Intelligence SNR Signal to Noise Ratio TDOA Time Difference of Arrival TOA Time of Arrival UAV Unmanned Aerial Vehicle UGV Unmanned Ground Vehicle UWB Ultra Wideband WSN Wireless Sensor Networks

## **References**

1. Kaniewski, P.; Romanik, J.; Zubel, K.; Golan, E.; R-Moreno, M.D.; Skokowski, P.; Kelner, J.M.; Malon, K.; Ma´slanka, K.; Guszczy´nski, E.; et al. Heterogeneous Wireless Sensor Networks Enabled Situational Awareness Enhancement for Armed Forces Operating in an Urban Environment. In Proceedings of the 2023 Communication and Information Technologies (KIT), Vysoke Tatry, Slovakia, 11–13 October 2023; pp. 1–8.

2. Zheng, K.; Liu, X.; Zhu, Y.; Chi, K.; Liu, K. Total Throughput Maximization of Cooperative Cognitive Radio Networks With Energy Harvesting. _IEEE Trans. Wirel. Commun._ **2020** , _19_ , 533–546. [CrossRef]

3. Zhang, Z.; Ren, H.; Pan, C.; Hong, S.; Wang, D.; Wang, J.; You, X. Target Localization in Cooperative ISAC Systems: A Scheme Based on 5G NR OFDM Signals. _IEEE Trans. Commun._ **2025** , _73_ , 3562–3578. [CrossRef]

4. Liang, H.; Wu, J.; Liu, T.; Wang, H.; Cao, W. Efficient Cooperative Spectrum Sensing in UAV-Assisted Cognitive Wireless Sensor Networks. _IEEE Sens. Lett._ **2024** , _8_ , 7500904. [CrossRef]

5. Wang, D.; Zhang, P.; Yang, Z.; Wei, F.; Wang, C. A Novel Estimator for TDOA and FDOA Positioning of Multiple Disjoint Sources in the Presence of Calibration Emitters. _IEEE Access_ **2020** , _8_ , 1613–1643. [CrossRef]

_Sensors_ **2025** , _25_ , 7401

22 of 23

6. Yu, H.; Huang, G.; Gao, J.; Liu, B. An Efficient Constrained Weighted Least Squares Algorithm for Moving Source Location Using TDOA and FDOA Measurements. _IEEE Trans. Wirel. Commun._ **2012** , _11_ , 44–47. [CrossRef]

7. Jiang, X.; Wang, S. Cooperative Localization in Wireless Sensor Networks with AOA Ranging Measurements. In Proceedings of the 2020 IEEE Wireless Communications and Networking Conference (WCNC), Seoul, Republic of Korea, 25–28 May 2020; pp. 1–6.

8. Malon, K.; Łopatka, J.; Rykala, Ł.; Łopatka, M. Accuracy Analysis of UWB Based Tracking System for Unmanned Ground Vehicles. In Proceedings of the 2018 New Trends in Signal Processing (NTSP), Liptovský Mikuláš, Slovakia, 10–12 October 2018; pp. 1–7.

9. Bull, J.F. Wireless Geolocation. _IEEE Veh. Technol. Mag._ **2009** , _4_ , 45–53. [CrossRef]

10. LaMance, J.; DeSalas, J.; Järvinen, J. Assisted GPS: A Low-Infrastructure Approach. GPS World. 2002. Available online: https://www.gpsworld.com/innovation-assisted-gps-a-low-infrastructure-approach/ (accessed on 30 July 2025).

11. Van Diggelenan, F. _A-GPS: Assisted GPS, GNSS, and SBAS_ ; Artech: Norwood, MA, USA, 2009.

12. García, A.; Maier, S.; Phillips, A. _Location-Based Services in Cellular Networks: From GSM to 5G NR_ ; Artech: Norwood, MA, USA, 2020; Available online: https://ieeexplore.ieee.org/document/9219997 (accessed on 30 July 2025).

13. Pesko, M.; Javornik, T.; Košir, A.; Štular, M.; Mohorˇciˇc, M. Radio Environment Maps: The Survey of Construction Methods. _KSII Trans. Internet Inf. Syst._ **2014** , _8_ , 3789–3809. [CrossRef]

14. Nurminen, H.; Dashti, M.; Piché, R. A Survey on Wireless Transmitter Localization Using Signal Strength Measurements. _Wirel. Commun. Mob. Comput._ **2017** , _2017_ , 2569645. [CrossRef]

15. Chen, Z.; Wang, L. RF Signal Source Target Detection Method Based on Monte Carlo Algorithm in Distributed Electromagnetic Spectrum Monitoring System. In Proceedings of the 2022 6th Asian Conference on Artificial Intelligence Technology (ACAIT), Changzhou, China, 9–11 December 2022; pp. 1–4.

16. Zhang, S.; Wang, H.; Shen, Z.; Chang, C.; Li, X. Multiple Radiation Source Localization in IoT: A Radio Map Assisted Scheme. _IEEE Internet Things J._ **2025** , _12_ , 42484–42500. [CrossRef]

17. Guo, W.; Wang, H.; Yang, Y.; Yuan, R.; Fang, Y.; Cheng, W. Localization of RF Emitters Using Convolutional Neural Networks under Sparse Prior. _J. Commun. Inf. Netw._ **2025** , _10_ , 131–142. [CrossRef]

18. Álvarez, F.J.; Aranda, F.J.; Parralejo, F.; Moreno, J.A.; Espinosa, J.; Gallardo, R. Ambient Magnetic Field-Based Positioning with Smartphones: A Comparison of Different Fingerprinting Methods. In Proceedings of the 2025 IEEE International Instrumentation and Measurement Technology Conference (I2MTC), Chemnitz, Germany, 19–22 May 2025; pp. 1–6. [CrossRef]

19. Chen, J.; Tang, J. UAV-Assisted Data Collection for Wireless Sensor Networks with Dynamic Working Modes. _Digit. Commun. Netw._ **2024** , _10_ , 805–812. [CrossRef]

20. Erdelj, M.; Król, M.; Natalizio, E. Wireless Sensor Networks and Multi-UAV Systems for Natural Disaster Management. _Comput. Netw._ **2017** , _124_ , 72–86. [CrossRef]

21. Kelner, J.M.; Ziółkowski, C. Effectiveness of Mobile Emitter Location by Cooperative Swarm of Unmanned Aerial Vehicles in Various Environmental Conditions. _Sensors_ **2020** , _20_ , 2575. [CrossRef]

22. Szczepanik, R.; Kelner, J.M. Filtering and Overlapping Data for Accuracy Enhancement of Doppler-Based Location Method. _Sensors_ **2025** , _25_ , 1465. [CrossRef] [PubMed]

23. Liu, L.; Zhang, W.; Li, X.; Xu, J. On the Robust Topology Recovery of UAV Swarm for Detection and Localization of Electronic Signals. _IEEE Trans. Mob. Comput._ **2025** , _24_ , 12595–12610. [CrossRef]

24. Malon, K.; Skokowski, P.; Lopatka, J. Optimization of Wireless Sensor Network Deployment for Electromagnetic Situation Monitoring. _Int. J. Microw. Wirel. Technol._ **2018** , _10_ , 746–753. [CrossRef]

25. Bhattacharya, A.; Zhan, C.; Gupta, H.; Das, S.R.; Djuric, P.M. Selection of Sensors for Efficient Transmitter Localization. In Proceedings of the IEEE INFOCOM 2020—IEEE Conference on Computer Communications, Toronto, ON, Canada, 6–9 July 2020; pp. 2410–2419.

26. Abdelgawad, A. Distributed Data Fusion Algorithm for Wireless Sensor Network. In Proceedings of the 11th IEEE International Conference on Networking, Sensing and Control, Miami, FL, USA, 7–9 April 2014; pp. 334–337.

27. Lin, Z.; Keh, H.-C.; Wu, R.; Roy, D.S. Joint Data Collection and Fusion Using Mobile Sink in Heterogeneous Wireless Sensor Networks. _IEEE Sens. J._ **2021** , _21_ , 2364–2376. [CrossRef]

28. Li, L.; Bai, F. Analysis of Data Fusion in Wireless Sensor Networks. In Proceedings of the 2011 International Conference on Electronics, Communications and Control (ICECC), Ningbo, China, 9–11 September 2011; pp. 2547–2549.

29. Liang, B.; Liu, Q. A Data Fusion Approach for Power Saving in Wireless Sensor Networks. In Proceedings of the First International Multi-Symposiums on Computer and Computational Sciences (IMSCCS’06), Hangzhou, China, 20–24 June 2006; Volume 2, pp. 582–586.

30. Ahmed, I.; Peng, M.; Wang, W. Optimal Number of Energy Efficient Cooperative Nodes Selection in Wireless Sensor NetworksIn Ricean Fading Environment. In Proceedings of the 2007 International Conference on Wireless Communications, Networking and Mobile Computing, Shanghai, China, 21–25 September 2007; pp. 2384–2387.

_Sensors_ **2025** , _25_ , 7401

23 of 23

31. Arjoune, Y.; Kaabouch, N. A Comprehensive Survey on Spectrum Sensing in Cognitive Radio Networks: Recent Advances, New Challenges, and Future Research Directions. _Sensors_ **2019** , _19_ , 126. [CrossRef]

32. Atapattu, S.; Tellambura, C.; Jiang, H. Energy Detection Based Cooperative Spectrum Sensing in Cognitive Radio Networks. _IEEE Trans. Wirel. Commun._ **2011** , _10_ , 1232–1241. [CrossRef]

33. Sharma, A.; Pandit, S.; Kumar, R. Cooperative Spectrum Sensing Using Energy-Based Detection for Low SNR Regime over Rayleigh Fading Channel. In Proceedings of the 2024 International Conference on Integrated Circuits, Communication, and Computing Systems (ICIC3S), Una, India, 8–9 June 2024; Volume 1, pp. 1–6.

34. Sharma, S.K.; Chatzinotas, S.; Ottersten, B. Cooperative Spectrum Sensing for Heterogeneous Sensor Networks Using Multiple Decision Statistics. In _Cognitive Radio Oriented Wireless Networks, Proceedings of the 10th International Conference, CROWNCOM 2015, Doha, Qatar, 21–23 April 2015_ ; Weichold, M., Hamdi, M., Shakir, M.Z., Abdallah, M., Karagiannidis, G.K., Ismail, M., Eds.; Springer International Publishing: Cham, Switzerland, 2015; pp. 321–333.

35. Nosrati, F.; Gelaw, E.; Corallo, R.; Schilleci, S.; Vicario, A.; Croce, D. Cooperative Spectrum Sensing for Beyond-5G Networks in Fading Environments. In Proceedings of the Twenty-Fifth International Symposium on Theory, Algorithmic Foundations, and Protocol Design for Mobile Networks and Mobile Computing, Athens, Greece, 14–17 October 2024. [CrossRef]

36. Skokowski, P.; Malon, K.; Łopatka, J. Properties of Centralized Cooperative Sensing in Cognitive Radio Networks. In Proceedings of the XI Conference on Reconnaissance and Electronic Warfare Systems, SPIE, Oltarzew, Poland, 21–23 November 2016; Volume 10418, pp. 54–62.

37. Malon, K. _Dynamic Spectrum Access in Ad-Hoc Radio Networks with Cognitive Nodes_ ; Military University of Technology: Warsaw, Poland, 2021; ISBN 978-83-7938-327-6.

38. Skokowski, P. _Electromagnetic Situation Awareness Building in Ad-Hoc Networks with Cognitive Nodes_ ; Military University of Technology: Warsaw, Poland, 2021; ISBN 978-83-7938-323-8.

39. Skokowski, P.; Malon, K.; Łopatka, J. Building the Electromagnetic Situation Awareness in MANET Cognitive Radio Networks for Urban Areas. _Sensors_ **2022** , _22_ , 716. [CrossRef]

40. Martin, E. Multimode Radio Fingerprinting for Localization. In Proceedings of the 2011 IEEE Radio and Wireless Symposium, Phoenix, AZ, USA, 16–19 January 2011; pp. 383–386.

41. Deng, S.; Huang, Z.; Wang, X. A Novel Specific Emitter Identification Method Based on Radio Frequency Fingerprints. In Proceedings of the 2017 2nd IEEE International Conference on Computational Intelligence and Applications (ICCIA), Beijing, China, 8–11 September 2017; pp. 368–371.

42. ATDI. ATDI—A Global Leader in Spectrum Management Solutions. Available online: https://atdi.com/ (accessed on 7 July 2025).

43. Kryk, M.; Malon, K.; Kelner, J.M. Algorithm of Creating Propagation Attenuation Maps Based on Parabolic Equation Method. In Proceedings of the 2021 Signal Processing Symposium (SPSympo), LODZ, Poland, 20–23 September 2021; pp. 138–142.

44. de Oude, P.; Pavlin, G.; de Villiers, J.P. High-Level Tracking Using Bayesian Context Fusion. In Proceedings of the 2018 21st International Conference on Information Fusion (FUSION), Cambridge, UK, 10–13 July 2018; pp. 1415–1422.

45. Pavlin, G.; Boudreault, R.; Penders, A.; de Graaf, M.; Lafond, D.; Swiebel, A. Extracting Actionable Information From Heterogeneous Sensors in the Field: A Distributed Hybrid AI Approach in Constrained Domains. In Proceedings of the 2024 NDIA Michigan Chapter Ground Vehicle Systems Engineering and Technology Symposium, Novi, MI, USA, 15–17 August 2023; National Defense Industrial Association: Arlington, VI, USA, 2023.

46. Gajewski, P.Z.; Łopatka, J.J.; Malon, K. HiFi symulator mobilnych sieci dora´znych MANET z w˛ezłami kognitywnymi. _Przegl ˛ad Telekomun.—Wiad. Telekomun._ **2014** , 1202–1209.

**Disclaimer/Publisher’s Note:** The statements, opinions and data contained in all publications are solely those of the individual author(s) and contributor(s) and not of MDPI and/or the editor(s). MDPI and/or the editor(s) disclaim responsibility for any injury to people or property resulting from any ideas, methods, instructions or products referred to in the content.
