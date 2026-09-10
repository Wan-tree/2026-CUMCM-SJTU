Information Fusion 8 (2007) 28–39


www.elsevier.com/locate/inffus

On exploiting �negative� sensor evidence for target tracking and sensor data fusion<sup>q</sup>

# Wolfgang Koch<sup>*</sup>

FGAN-FKIE, Sensor Networks and Data Fusion, Neuenahrer Strasse 20, D 53343 Wachtberg, Germany

Received 28 October 2004; received in revised form 16 August 2005; accepted 1 September 2005

Available online 25 October 2005

## Abstract

In various applications of target tracking and sensor data fusion all available information related to the sensor systems used and the underlying scenario should be exploited for improving the tracking/fusion results. Besides the individual sensor measurements themselves, this in particular includes the use of more refined models for describing the sensor performance. By incorporating this type of background information into the processing chain, it is possible to exploit �negative� sensor evidence. The notion of �negative� sensor evidence covers the conclusions to be drawn from expected but actually missing sensor measurements for improving the position or velocity estimates of targets under track. Even a failed attempt to detect a target is a useful sensor output, which can be exploited by appropriate sensor models providing background information. The basic idea is illustrated by selected examples taken from more advanced tracking and sensor data fusion applications such as group target tracking, tracking with agile beam radar, ground moving target tracking, or tracking under jamming conditions.

� 2005 Elsevier B.V. All rights reserved.

Keywords: Negative information/evidence; Target tracking; Sensor resolution; Local search; Adaptive beam positioning; GMTI sensor fusion

## 1. Introduction

### 1.1. The notion of �negative� evidence

For sophisticated sensor systems, under difficult operational conditions, and in advanced tracking and sensor data fusion applications all available information must be taken into account for improving the situation picture demanded by the user. Besides the processing of the current sensor measurements themselves, this task also includes the exploitation of all available background information on the targets� kinematical behavior, the underlying sensor environment, and the performance characteristics of the sensor systems involved.

> q A short version of this study was presented at the Seventh International Conference on Information Fusion (FUSION 2004) in Stockholm, Sweden [1].

> * Tel.: +49 228 9435 373; fax: +49 228 9435 685.

E-mail address: w.koch@fgan.de

In this paper we emphasize the practical use of background information on the sensor characteristics being formulated in terms of refined statistical models of the sensor performance. In particular, we discuss selected aspects of group target tracking, adaptive local search in the context of phased-array tracking, ground moving target tracking, and missile tracking in presence of main lobe jammer suppression (i.e. adaptive nulling).

By exploiting �negative� sensor evidence in target tracking and sensor data fusion applications we mean rigorous inference from expected but actually missing sensor measurements. Thus, the aim is to improve the position or velocity estimates for the targets currently kept under track. For the selected examples discussed in this paper we can show that also a failed attempt to detect a target in the field of view of a sensor is to be considered as a useful sensor output, which can be exploited by using appropriate sensor performance models. In terms of these models

1566-2535/$ - see front matter � 2005 Elsevier B.V. All rights reserved. doi:10.1016/j.inffus.2005.09.002

W. Koch / Information Fusion 8 (2007) 28–39

29

valuable background information is formulated which can assist the tasks of target tracking, sensor management, and sensor data fusion.

The technical term chosen here for denoting such pieces of evidence, i.e. �negative� evidence, seems to be accepted in the tracking and sensor data fusion community (see, e.g., Refs. [2,3]). Speaking of a �negated� sensor output in this context is perhaps a more appropriate way of expressing what is meant.

### 1.2. Bayesian approach to target tracking

In a Bayesian view track maintenance is an iterative updating of conditional probability densities pðxkjZ<sup>k</sup> Þ of the (joint) kinematical target state xk at time tk given all accumulated sensor data Z<sup>k</sup> and available a priori information on the target dynamics and the sensor performance in terms of statistical models. Each update consists of a prediction, pðxk�1jZ<sup>k�1</sup> Þ ! pðxkjZ<sup>k�1</sup> Þ; which is determined by the target dynamics model. The prediction is followed by a filtering step, which exploits the current sensor data and the sensor model. The mk sensor data Zk ¼ fzkg<sup>m</sup> j¼<sup>k</sup> 1 at each scan k as well as the sensor models are the constituents of the likelihood function p(Zk, mkjxk). According to Bayes� rule the conditional density pðxkjZ<sup>k</sup> Þ is proportional to:


up to a normalizing constant. In many cases the sensor data Zk are ambiguous; i.e. there exists a set of exhaustive and mutually exclusive data interpretations Ek. We thus have to deal with densities obeying the following structure:


Evidently, the conditional densities pðxkjZ<sup>k</sup> Þ prove to be finite mixtures, weighted sums of individual densities. This is a consequence of ambiguities inherent in the data or the models used. From the densities optimal estimators can be derived according to particular cost functions.

### 1.3. �Negative� evidence and Bayes� formalism

The discussion of practical examples in the subsequent sections of this paper makes evident that a missing but expected, i.e. �negative� or �negated� sensor output can well convey quantitative information on the current target position or, in general, a more abstract function of the kinematical target state. In particular, this special type of sensor information can well be included into the sensor data fusion chain within the rigorous framework of Bayes� formalism—-there is no need for recourse to ad hoc or empirical schemes.

The basic prerequisite for processing �negative� sensor evidence is a more refined model of the sensor performance. In other words, the formulation of an appropriate, problem specific likelihood function is required. By this,

additional background information is quantitatively described, which needs to be exploited for adequately explaining the current sensor output.

According to our experience in applying the proposed idea to real world applications, it does not seem to be necessary to deal with highly sophisticated sensor models. For obtaining practically useful results it is in many cases sufficient to model the relevant sensor characteristics in a merely qualitatively correct way; i.e. the sensor model must be more or less a mirror of the basic physical principles relevant to the problem considered.

As the discussion of the examples shows, �negative� evidence often appears in the form of an artificial measurement, characterized by a corresponding measurement matrix and measurement error covariance. This ficticious error covariance is characterized by application specific sensor parameters such as sensor resolution, radar beam width, or minimum detectable velocity.

For the sake of simplicity, we consider approximations of the underlying probability densities pðxkjZ<sup>k</sup> Þ by normal mixtures, i.e. by a weighted sum of Gaussians. This in particular implies certain ‘‘Gaussian type’’ restrictions in the formulation of the various sensor models. We believe that by this the inherent structure of our dealing with �negative evidence� becomes more visible. Other, perhaps more obvious sensor models, require techniques like particle filtering in order to exploit the likelihood structure [21,20].

## 2. �Negative� evidence in group tracking

Due to the limited resolution capabilities of every physical sensor, closely-spaced objects moving as a group will continuously transition from being resolved to unresolved and back again. For the sake of simplicity let us consider a medium range radar producing range and azimuth measurements for a target formation consisting of two targets with state vectors xk<sup>1;2</sup> given in polar coordinates.

### 2.1. Sensor resolution model

In case of a resolution conflict we interpret an unresolved plot z<sup>g</sup> k<sup>at time tkas a measurement of the group cen-</sup> ter, i.e.


where u<sup>g</sup> k<sup>�Nð0; RgÞdenotesthemeasurementerrorchar-</sup> acterized by a corresponding group measurement error covariance matrix Rg [16]. Let H be the underlying measurement matrix defined by Hx<sup>i</sup> k<sup>¼ ðri</sup> k<sup>; ui</sup> k<sup>Þ,i = 1,2,with</sup> ri and ui denoting the range and azimuth angle of target i with respect to the sensor. In the previous measurement equation both targets enter with equal weight. For a more general approach see [6].

W. Koch / Information Fusion 8 (2007) 28–39

30

We expect that the resolution performance of the sensor strongly depends on the current sensor-to-group geometry and the relative orientation of the targets within the group. For physical reasons the resolution in range and azimuth will be independent from each other. The sensor�s resolution capability also depends on the particular signal processing used and on the random target fluctuations. As a complete description is rather complicated, we are looking for a simplified, but qualitatively correct and mathematically tractable model.

In any case the resolution capability in range and azimuth is limited by the band- and beam-width of the sensor characterized by the parameters ar, au. These radar specific parameters must explicitly enter into any processing of possibly unresolved plots. The typical size of resolution cells in a medium distance radar is about 50 m (range) and 500 m (cross range). As in target formations the mutual distance may well be 50–500 m or even less, the limited sensor resolution is a real problem in target tracking [7].

Resolution phenomena will be observed if the range and angular distances are small compared with ar, au: Dr/ar < 1, Du/au < 1. The targets within the group are resolvable if Dr/ar � 1 or Du/au � 1. Furthermore we expect a narrow transient region. A more quantitative description is provided by introducing a resolution probability Pr = Pr(Dr, Du) depending on the sensor-to-group geometry. It can be expressed by a corresponding probability of being unresolvable Pu. Let us describe Pu by a Gaussian-type function of the relative range and angular distances:


See Refs. [16,14,11] for a more detailed discussion of this model. Evidently, this simple model for describing resolution phenomena reflects the previous, more qualitative discussion. We in particular observe that Pu is reduced by a factor of 2 if Dr is increased from zero to ar. Due to the Gaussian character of its dependency on the state vector xk the probability Pu can be written in terms of a normal density:


Here the resolution matrix A is defined by A ¼ diagða<sup>2</sup> r<sup>; a2</sup> u<sup>Þ,</sup> while the quantity Huxk ¼ Hðx<sup>1</sup> k<sup>�x2</sup> k<sup>Þcanbeinterpreteda</sup> measurement matrix for distance measurements.

Up to a constant factor the resolution probability probability Pu(xk) might formally be interpreted as the ficticious likelihood function of a measurement 0 of the distance Hðx<sup>1</sup> k<sup>�x2</sup> k<sup>Þbetweenthetargetswithacorrespondingficti-</sup> cious measurement error covariance matrix Ru defined by the resolution parameters ar, au.


According to a first order Taylor expansion around the predicted range r<sup>g</sup> kjk�1<sup>andazimuthug</sup> kjk�1<sup>ofthegroupcen-</sup> ter, the resolution matrix Ac describing the resolution cells in Cartesian coordinates proves to be time dependent and results from the matrix A by applying a rotation Ru<sup>g</sup> around u<sup>g</sup> kjk�1<sup>andadilatationdiag½1; rg</sup> kjk�1<sup>�:</sup> kjk�1


### 2.2. Impact of the sensor-to-target geometry

As an example let us consider the simplified situation in Fig. 1a. A formation with two targets is passing a radar. We here consider d1 = d2, i.e. an echelon formation. R is the minimum distance of the group center from the radar. Fig. 1b shows the resulting resolution probability Pu depending on the range between the group center and parameterized by R = 0, 10, 30, 60 km. The solid lines refer to a formation approaching the radar (r_ < 0), the dashed lines to r_ > 0. For R 5 0 both flight phases differ substantially. Near R the probability Pu varies strongly (.85 ! .15 !). For a radial flight (R = 0) we observe no asymmetry and Pu is constant over a wide range (r � rc). Obviously, the sensor�s resolution capability strongly depends on the underlying sensor-to-target geometry and the relative position of the targets. This dependence is reflected by the resolution model previously introduced.

### 2.3. Update by exploiting �negative� evidence

The targets to be tracked can produce a single unresolved group measurement, which is detected or not, or they are resolved and each target is detected (or not). According to the discussion in the introduction we have to formulate an explicit expression for the components of the likelihood function in Eq. (2):


Firstly, let us introduce the data interpretation E<sup>ii</sup> k<sup>denoting</sup> that both objects have not been resolved but were detected as a group producing the group measurement z<sup>i</sup> k<sup>2 Zkand</sup> all other sensor plots in Zk being false returns, assumed to be uniformly distributed over the sensor�s field of view. Under this interpretation we obtain:

W. Koch / Information Fusion 8 (2007) 28–39

31


<!-- Start of picture text -->
(a)<br><!-- End of picture text -->


<!-- Start of picture text -->
(b)<br><!-- End of picture text -->

Fig. 1. Resolution (effect of sensor-to-target geometry): (a) scenario and (b) resolution.


In this expression pF(m) is the probability of having m false returns, jFoVj denotes the volume of the field of View, and P<sup>u</sup> D<sup>isthedetectionprobabilityforunresolvedtargets.By</sup> exploiting Eq. (10) we can write pðZk; mk; E<sup>ii</sup> k<sup>jxkÞuptoa</sup> constant factor as:


Hence under the hypothesis E<sup>ii</sup> k<sup>two measurements are to be</sup> processed: the (real) plot z<sup>i</sup> k of the group center H<sup>g</sup> k<sup>xk¼</sup> <u>12</u><sup>Hðx</sup> k<sup>1þ x2</sup> k<sup>Þanda(ficticious)measurement�zero�</sup> of the distance Huxk ¼ Hðx<sup>1</sup> k<sup>�x2</sup> k<sup>Þbetweentheobjects.</sup> We speak of �negative� sensor evidence, as the lack of a second target measurement conveys information on the

target position. For in case of a resolution conflict the relative target distance must be smaller than the resolution.

Let it be emphasized that the constant in the previous equation is by no means unimportant. It has to be used in the full Bayesian calculation to produce the posterior density pðxkjZ<sup>k</sup> Þ. Explicitly it is given by


In the last equation we assumed the number of false returns in the sensor�s field of view to be Poisson-distributed with a spatial false return density qF.

Secondly, let E<sup>00</sup> k<sup>denotetheinterpretation�bothobjects</sup> are neither resolved nor detected; all plots in Zk are false�. We obtain for the likelihood function:


Even under the hypothesis of a missing unresolved plot at least a ficticious distance measurement 0 is being processed with a measurement error given by the sensor resolution.

Finally, let us consider E<sup>ij</sup> k<sup>denotingthattheobjectsare</sup> resolved and detected, z<sup>i</sup> k<sup>; z</sup> k<sup>j2 Zkareconsideredtobethe</sup> measurements (mk � 2 false returns). We obtain for the likelihood function (PD: detection probability):


<u>1</u> According to the factor 1 � P uðxkÞ ¼ 1 �j2pRuj2 Nð0; Hux; RuÞ the likelihood function becomes a mixture, in which negative weighting factors can occur. Nevertheless the coefficients sum up to one and, due to the factor j2pRuj<sup>1/2</sup> , P ðE<sup>ij</sup> k<sup>jxkÞ P 0.ThedensitypðxkjZkÞisthus</sup> well-defined. This reflects the fact that in case of a resolved group the targets must have a certain minimum distance between each other which is given by the sensor resolution. Otherwise they would not have been resolvable.

The discussion for remaining cases E<sup>0</sup> k<sup>j,Ei</sup> k<sup>0</sup> (target resolvable, but only one was detected) and E<sup>0</sup> k<sup>o</sup> (target

W. Koch / Information Fusion 8 (2007) 28–39

32


Fig. 2. Radar raw data of a formation flight.

resolvable, but none detected) follows the same lines. For details see [16].

### 2.4. Verification with real radar data

Fig. 2 shows a characteristic detail taken from a set of raw (real) data that were collected at the plot level from a typical 2D L-band medium-range radar. The antenna is rotating with a scan period of 5 s; the corresponding pulse width is 1 ls, the beam-width 1.5<sup>�</sup> , and the detection probability about 80%. As in this example the spatial false return density is low, JPDA-type filtering [4] is applied.

The sensor model used for tracking is characterized by the following parameters: sensor resolution in range and azimuth ar = 150 m, au = 1.5�, measurement error rr = 30 m, ru = .2�, measurement error for unresolved returns r<sup>u</sup> r<sup>¼ 75 m,ru</sup> u<sup>¼ .75�,detectionprobabilityP D¼ P u</sup> D<sup>¼ .8,</sup> and spatial false return density qF = 10<sup>�4</sup> /km<sup>2</sup> .

The example demonstrates that the limited sensor resolution must explicitly be taken into account as soon as the targets become close and thus illustrates the practical use of �negative� evidence in the sense previously discussed.

For this purpose Fig. 3a and b show the estimation error ellipses for two targets (red, white)<sup>1</sup> that result from JPDA filtering. While in Fig. 3a perfect sensor resolution wrongly was assumed, i.e. ar = au = 0, in Fig. 3b the above resolution parameters were used.

JPDA filtering without considering resolution phenomena evidently fails after a few frames as indicated by diverging tracking error ellipses. This has a simple explanation: Without modeling the limited sensor resolution, an actually

> 1 For interpretation of color in Fig. 3, the reader is referred to the web version of this article.


Fig. 3. Tracking of possibly unresolved targets: (a) without exploiting �negative� evidence and (b) with exploiting �negative� evidence.

produced unresolved plot can only be treated as a single target measurement along with a missed detection. In consequence the related covariances increase in size. This effect is further intensified by subsequent unresolved returns.

If hypotheses related to resolution conflicts are taken into account, however, the tracking remains stable. The error ellipses in Fig. 3a and b have been enlarged to make their data-driven adaptivity more visible. The ellipses shrink, for instance, if both targets are actually resolved in a particular scan. The transient enlargement halfway during the formation flight is caused by a crossing target situation. The corresponding track for the third target involved is not displayed in the figure.

W. Koch / Information Fusion 8 (2007) 28–39

33

## 3. �Negative� evidence in ESA tracking

For electronically scanned array radar (ESA, phasedarray radar), basic sensor parameters are variable over a wide range and can be chosen individually for each track. This increased flexibility calls for combined tracking and sensor control for optimizing the time and energy management.

Let us consider air situations typical of military air surveillance. Even agile targets will not always maneuver. Nevertheless, abrupt transitions to high-g turns can occur. For describing this behavior IMM models are well suited. They are defined by multiple dynamics models with predescribed transition probabilities for the switching between these models [5,9]. Due to the local target illumination by a pencil beam, however, the abrupt onset of strong maneuvers is challenging for phased-array tracking. Track loss must be avoided as far as possible, because each reinitiation is highly time and energy consuming. For this reason, we have to consider adaptive beam positioning techniques for local search [13].

### 3.1. Radar pencil beam model

Before each sensor allocation the tracking system must select the appropriate revisit time tk, the beam position bk at this time, and the transmitted energy proportional to the time on target [22]. If no detection occurs, we consider repeated dwells until the sensor allocation delivers measurements of the direction cosines dk = (uk, vk)<sup>></sup> and the range of the target. The adaptive calculation of the revisit time tk is determined by the minimum track quality required, while the corresponding beam position is usually given by the predicted direction cosines of the target: bk = (ukjk�1, vkjk�1)<sup>></sup> .

For a ESA radar the signal-to-noise ratio SNR strongly depends on the correct beam positioning which is in the responsibility of the tracking system. Therefore, any sensor model for ESA tracking has to provide a functional relationship between the expected SNRk at time tk and the sensor/target parameters. Assuming a Gaussian beam form and using the radar equation [8], we model the mean SNR by a simple Gaussian-type function:


b is the one-sided 3dB beam width, i.e. SNR is reduced by a factor 2 in case of an illumination error of jdk � bkj = b. The radar parameter SNR0 depends on the transmitted energy and the target�s radar cross section.

For the sake of simplicity let us consider a simple quadrature detector deciding on target detection if the received signal exceeds a certain threshold. For a Swerling I fluctuation model of the radar cross section of the targets, the detection probability is a function of the signal-to-noise ratio SNR and the false alarm probability PFA determined

by the detection threshold. We obtain the well-known relationship:


Detection probabilities depending on the target state are also discussed in [17].

### 3.2. Search by exploiting �negative� evidence

Intelligent algorithms for beam positioning and local search are crucial for IMM-type phased-array tracking. Too simple strategies may easily destroy the benefits of the adaptive dynamics model, because track loss immediately after a model switch can easily occur. To avoid this phenomenon, we adapt the optimal approach based on the predicted densities pðxkjZ<sup>k�1</sup> Þ proposed in [8] to IMM tracking [13].

1. The beam position b<sup>1</sup> k<sup>ofthefirstdwellattimetkissim-</sup> ply given by the predicted direction dkjk�1 to be derived from the predicted density function pðxkjZ<sup>k�1</sup> Þ.

2. If no detection occurs in the first dwell, this very result provides useful information on the target. We thus have to calculate the conditional density of the target state given the event :D<sup>1</sup> k<sup>: �no detection at time tk in the direc-</sup> tion b<sup>1</sup> k<sup>�.</sup>

3. An application of Bayes� Rule directly yields:

   - pðdkj:D<sup>1</sup> k<sup>; Zk�1Þ /</sup> �<sup>1 �P Dðdk; b1</sup> k<sup>Þ</sup> �pðdkjZ<sup>k�1</sup> Þ ð27Þ

   - up to a normalizing factor. In this expression the detection probability PD depends on the expected SNR (Eq. (25)) and thus on the current beam and target position bk, dk.

4. The two dimensional density pðdkj:D<sup>1</sup> k<sup>; Zk�1Þcaneasily</sup> be calculated on a grid. The beam position for the next dwell is then simply provided by its maximum.

5. This computational scheme for Bayesian local search is repeated until a detection occurs. Since the maximum of the densities pðdkj:D<sup>1</sup> k<sup>; :D2</sup> k<sup>; . . . ; Zk�1Þissearched,the</sup> computation of the normalization integral is not required. Numerically efficient realizations are possible.

Alternatively, pðdkj:D<sup>1</sup> k<sup>; Zk�1Þmightbeusedforcalculat-</sup> ing the expected SNR in a certain direction bk:


Searching the maximum of SNR(bk) results in a different local search strategy. In the examples considered below, however, no significant performance improvements were observed. Nevertheless, there might be applications where the maximization of SNR(bk) is advantageous (e.g. for track recovery in case of intermittent operating modes).

This local search scheme exploits �negative� evidence, as also here the lack of an expected measurement carries information on the current target position. We here in

W. Koch / Information Fusion 8 (2007) 28–39

34

particular observe a direct impact on adaptive sensor management. Again, the prerequisite for dealing with negative evidence is an adequate sensor performance model. As in the case of resolution phenomena (Section 2), the processing of negative sensor evidence implies mixture densities with possibly negative mixture coefficients, i.e. not each mixture component has a direct probabilistic interpretation. As

the mixture coefficients sum up to one, the overall density nevertheless has a well-defined probabilistic meaning.

- 3.3. Discussion of a simulated example

Fig. 4 illustrates this scheme of Bayesian local search for a particular example. In Fig. 4a the predicted pdf


Fig. 4. Bayesian local search (exploitation of �negative� evidence).

W. Koch / Information Fusion 8 (2007) 28–39

35

pðdkjZ<sup>k�1</sup> Þ, a mixture density, is shown for some time tk. With high probability the target is expected to be in the bright region, the true target position being indicated by a green dot. The blue dot denotes the beam position of the next dwell. The related detection probability is 26%. However, no detection occurred during the first dwell. We thus calculate the conditional pdf pðdkj:D<sup>1</sup> k<sup>; Zk�1Þ</sup> given that event. As visible in Fig. 4b, it differs significantly from pðdkjZ<sup>k�1</sup> Þ. The previous maximum decreased in height, while the global maximum is at a different location. Again no detection occurred; the resulting density pðdkj:D<sup>1</sup> k<sup>; :D2</sup> k<sup>; Zk�1Þreflectingthetwopiecesof�negative�</sup> evidence :D<sup>1</sup> k<sup>and :D2</sup> k<sup>is shown in Fig. 4c. Now the search</sup> algorithm decides to look again near the position at dwell 1. Although wrong in this case, this does not seem to be unreasonable. In addition, two smaller local maxima appear that increase in size as in the next dwell also no detection occurred. According to Fig. 4d the next decision is ambiguous. We finally obtain a decision which leads to success. The last picture shows the updated pdf (Fig. 4f).

## 4. �Negative� evidence in GMTI tracking

Airborne GMTI radar provides estimates of the kinematical parameters of ground moving vehicles along with related measurement errors and certain technical sensor parameters (GMTI: Ground Moving Target Indicator). In such applications the phenomenon of Doppler blindness occurs as a direct consequence of the GMTI clutter notch. It can be interpreted in terms of �negative� evidence in the sense of the previous discussion. In our discussion we stress its particular relevance to sensor fusion for ground surveillance and sensor scheduling.

### 4.1. GMTI detection model

Even after platform motion compensation by STAP filtering low-Doppler targets can be masked by the clutter notch of the GMTI radar [10]. Let e<sup>p</sup> k<sup>¼ ðrk�p</sup> k<sup>Þ=jrk�p</sup> k<sup>j</sup> denote the unit vector pointing from the platform position pk at time tk to the target at the position rk moving with the velocity r_k. The kinematical target state is thus given by xk ¼ ðr<sup>></sup> k<sup>; _r></sup> k<sup>Þ>. Doppler blindness occurs if the radial veloc-</sup> ities of the target as well as of the surrounding main-lobe clutter return are identical, i.e. if the function


is close to zero. In other words, hc(xk; pk) � 0 holds if the target�s velocity vector is nearly perpendicular to the sensor-to-target line-of-sight. For this reason, the equation hc(xk; pk) = 0 defines the location of the GMTI clutter notch in the state space of a ground target and as such reflects a fundamental physical/technical fact without implying any further modeling assumptions. The detection model must thus reflect the following phenomena:

1. The detection probability PD depends on the target state and the sensor/target geometry.

2. PD is small in a certain region around the clutter notch characterized by the Minimum Detectable Velocity (MDV), being an important sensor parameter, which must enter into the tracking process.

3. Far from the clutter notch, the detection probability depends only on the directivity pattern of the sensor and the target range.

4. There exists a narrow transient region between these two domains.

This qualitative discussion of the observed detection phenomena related to the GMTI clutter notch is very similar to that of resolution effects in Section 2. For the same reasons as before, the following simple model for the detection probability reflecting the current sensor-to-target geometry seems to be reasonable and reflects the basic underlying physical/technical facts [12,15]:


with P<sup>n</sup> d<sup>andarelated�variance�Rngivenby</sup> P<sup>n</sup> d<sup>¼ P d</sup> pf2 **f** i fp **f** i f **f** i fR **f** i fn **f** and Rn ¼ MDV<sup>2</sup> =ð2 log 2Þ. ð31Þ

### 4.2. GMTI-specific likelihood function

According to the introductory discussion, the filtering update is driven by the likelihood function. Under standard assumptions well-accepted in the literature [4,11] (false returns being uniformly distributed in the sensor�s field of view and Poisson distributed in number, Gaussian measurement errors), the likelihood is given by the following expression (single vehicle, mild residual clutter density qF, mk plots in each sensor scan Zk ¼ fz<sup>j</sup> k<sup>gm</sup> j¼<sup>k</sup> 1<sup>):</sup>


where p0 = p0(Zk, mkjxk) denotes the standard likelihood without considering clutter notches:


while pn = pn(Zk, mkjxk) is the part of the overall likelihood function characteristic of the GMTI problem:


W. Koch / Information Fusion 8 (2007) 28–39

36


### 4.3. Update by exploiting �negative� evidence

By using the predicted density pðxkjZ<sup>k�1</sup> Þ and the likelihood function p(Zk,mkjxk) introduced above the filtering step is performed according to Bayes� rule:


Evidently, the likelihood depends on the sensor data, the sensor model�s functional form and sensor parameters. A first order Taylor-expansions of the non-linear functions h(xk) and hn(xk; pk) around the predicted target state xkjk�1 yields:


With this approximation the likelihood function proves to be a Gaussian Mixture. Explicitly the ficticious measurement matrix Hn(xkjk�1; pk) is given by


This particular structure of the approximated likelihood function makes the mathematical treatment of the filtering update tractable. Also here pðxkjZ<sup>k</sup> Þ proves to be a Gaussian mixture. For the same reasons as in case of tracking a possible unresolved group target (Section 2) we have to be aware of possibly negative mixture coefficients. This reflects the fact that in case of a detection the target must have a certain minimum distance from the clutter notch. Otherwise it could not have been detected at all. Nevertheless also the possibly negative coefficients sum up to one. The density pðxkjZ<sup>k</sup> Þ is well-defined.

Following the spirit of the techniques used in standard PDA or IMM methods [4], the number of mixture components can be kept under control.

### 4.4. Fusion of �negative� sensor evidence

From the previous discussion it becomes evident, the �negative� sensor evidence, i.e. the lack of an expected sensor measurement, can convey information on the kinematical state of the target: the target seems to move in such a way that it is buried in the clutter notch. According to the

GMTI specific part of the likelihood function (Eq. (32)) this information is equivalent to an abstract ficticious measurement, which at least provides some information. As the measured quantity hn(xk; pk) explicitly depends on the current platform position, we expect that the fusion of this ficticious, abstract measurement from sensors at different platform positions p<sup>i</sup> k<sup>willhelptodetectstoppingtargets.</sup> One might view this a form of �triangulation� with �negative� evidence.


<!-- Start of picture text -->
(a)<br>(b)<br>(c)<br><!-- End of picture text -->

Fig. 5. Simplified scenario for GMTI tracking: (a) target and sensor platforms, (b) detection probability and (c) radial velocity (ground, target).

W. Koch / Information Fusion 8 (2007) 28–39

37

#### 4.4.1. Scenario

Let us consider a simplified example typical of ground surveillance. Fig. 5a shows two airborne sensor platforms observing a ground moving target (stand-off surveillance, gap-filling mission). The revisit intervals are 15 and 10 s, respectively. Fig. 5b shows the detection probability for both sensor platforms as a function of the tracking time. In both cases the detection probability shows a deep notch. In the second part of the time axis PD is zero for both sensors over several minutes. This behavior is explained by Fig. 5c showing the radial velocities of the target and the main-lobe clutter for both sensor platforms. When both radial velocities are identical, the target can not be separated from the ground by Doppler processing. For a centralized fusion architecture we obtain a mean cumulative revisit interval of 6 s.

The mean cumulative revisit interval DT c ¼ ð<sup>P</sup> i¼1<sup>DT �</sup> i<sup>1Þ�1resultsfromtheindividualrevisitintervals</sup> DTi of the sensors. Here we have DTc = 6 s. The mean cumulative detection probability P<sup>c</sup> D<sup>referringtoDTcis</sup> given by P<sup>c</sup> D<sup>¼ 1 �Q</sup> i¼1<sup>ð1 �P i</sup> D<sup>ÞDT c=DT iwithP i</sup> D<sup>denoting</sup> the detection probabilities of the individual sensors, which depend on the corresponding sensor-to-target geometries. Evidently, the corresponding revisit intervals DTi enter into this overall detection performance to be expected by sensor

data fusion. The larger DTi, the smaller is the effect of sensor i on the collective performance, even if P<sup>i</sup> D<sup>is large. DTc</sup> and P<sup>c</sup> D<sup>are averaged quantities, by which the expected per-</sup> formance improvement can be predicted in an overall sense. The solid line in Fig. 5b denotes the mean cumulative detection probability with reference to cumulative revisit interval for the example discussed.

After about 14 min the target stops for several minutes. For this reason it is invisible to both GMTI sensors. The early detection of a stopping event can be of military interest as it might initiate a sensor request for a spot-light SAR picture (sensor scheduling) in which a stationary scene can be analyzed.

#### 4.4.2. Discussion

The probability densities shown in Fig. 6a and b are related to the position of the single vehicle (Cartesian ground coordinates) and have been calculated at a time when the target has stopped for several minutes (see Fig. 5a). The density in Fig. 6a is based on the processing of data from sensor 1 (including �negative� evidence in the above sense), while in Fig. 6b data from sensor 2 only have been processed. Evidently, the dissipation of both density functions is confined to a particular direction as a consequence of processing �negative� sensor evidence. I.e. instead


Fig. 6. GMTI tracking (fusion of �negative� evidence): (a) sensor 1 (stand-off), (b) sensor 2 (gap-filling) and (c) fusion result.

W. Koch / Information Fusion 8 (2007) 28–39

38

of actual sensor data the very information that several successively missing detections occurred was processed. This event provides a hint to the filter that the kinematical target state probably obeys a certain relation determined by the clutter notch. Apparently, this piece of evidence proves to be as valuable as a measurement of one of the abstract components of the target state. The exploitation of the GMTI sensor model can thus be considered as some kind of information fusion. In the situation previously discussed the densities are slightly rotated against each other. We thus expect that their combination will provide some �fusion� gain. Fig. 6c shows the probability density obtained by sensor data fusion. We observe a significant fusion gain. It is a consequence of the different orientation of the density functions and leads to improved state estimates. In the present example the orientation of the densities is only slightly different. An even higher gain would be observed in case of an �orthogonal� intersection of the target pdfs. Since the target stopped for 3 min, this result is particularly remarkable. Though no sensor data are available from both sensors, the very fusion of the sensor output �target under track is no longer detected� implies an improved target localization. As no �sensor data� in a proper sense are involved, this result is also due to information fusion and a direct consequence of the different target/sensor geometries.

## 5. �Negative� evidence and jamming

The degrees of freedom available in phased-array radar applications enable main-lobe jammer suppression by adaptive array processing techniques [18]. Following the spirit of the previous discussions the current position of the resulting jammer notch as well as information on the distribution of the related monopulse measurements [18] can be incorporated into a more sophisticated sensor performance model of a fighter radar, for example.

By this approach more detailed a priori information on the sensor specific properties can be exploited also at the tracking level; in particular expected but missing sensor information can be interpreted as negative evidence in terms of ficticious measurements. This does not only improve target tracking in the vicinity of a jammer notch in terms of a shorter extraction delay, improved track accuracy/continuity, e.g. for tracking an attacking missile. It also has strong impact on strategies for adaptive sensor control. For details see [19].

The sensor model is based on an expression for the signal-to-noise + jammer ratio after completing the signal processing chain. The following simple formula seems to mirror all relevant phenomena observed:


The vectors bk and jk denote the angular position of the current beam and the jammer, respectively (assumed to be known). b is a measure of the beam width, while j indicates the width of the jammer notch produced by adaptive nulling. The matrix Hd extracts the target�s direction xk. D(Hdxk) reflects the antenna�s directivity pattern.

In case of Swerling I fluctuations of the target�s radar cross section and for a simple detection model, the detection probability is a function of xk, bk, and jk:


Pd can be approximated by using Gaussians linearly depending on the target state and enter into a likelihood function analogous to Eq. (32). The filtering is as sketched above.

## 6. Summary and conclusions

From our discussion of selected examples several conclusions can be drawn.

We observed that missing but expected (i.e. �negative�) sensor data can convey information on the current target position or a more abstract function of the kinematical target state. This type of �negative� evidence can be included in data fusion within the rigorous Bayesian structure—there is no need for recourse to ad hoc or empirical schemes.

The prerequisite for processing �negative� evidence is a refined sensor model, which provides additional background information for explaining its data. As a consequence, �negative� evidence often appears as an artificial sensor measurement, characterized by a corresponding measurement matrix and a measurement error covariance. The particular form of the ficticious measurement equation involved to be used is determined by the underlying model of the sensor performance, while the ficticious measurement error covariance is characterized by sensor parameters such as sensor resolution, radar beam width, or minimum detectable velocity.

�Negative� evidence implies well-defined pdfs of the target states that prove to be Gaussian mixtures with possibly negative coefficients summing up to one. Intuitively speaking, these components reflect that the targets keep a certain distance from each other, from the last beam position, or the clutter/jammer notch. If the ficticious measurement depends on the underlying sensor-to-target geometry, we can introduce �triangulation� with �negative� evidence in some sense.

We in particular observed benefits of processing �negative� sensor evidence for improving tracking of possibly unresolved group targets, local search for IMM-tracking (ESA radar), early detection of stopping ground targets, and tracking in case of radar with adaptive nulling.

W. Koch / Information Fusion 8 (2007) 28–39

39

## References

- [1] W. Koch, On �negative� information in tracking and sensor data fusion: discussion of selected examples, in: Proceedings of the Seventh International Conference on Information Fusion (FUSION 2004), Stockholm, Sweden, July 2004, pp. 91–98.

- [2] K.J.S. Agate, Utilizing negative information to track ground vehicles through move-stop-move cycles, in: Proceedings of Signal Processing, Sensor Fusion, and Target Recognition XIII, vol. 5429, SPIE, Orlando, FL, 2004.

- [3] H. Sidenbladh, Multi-target particle filtering for the probability hypothesis density, in: Proceedings of the Seventh International Conference on Information Fusion (FUSION 2003), Cairns, Australia, 2003, pp. 800–806.

- [4] Y. Bar-Shalom, X.-R. Li, T. Kirubarajan, Estimation with Applications to Tracking and Navigation, Wiley & Sons, 2001.

- [5] S. Blackman, R. Populi, Design and Analysis of Modern Tracking Systems, Artech House, 1999.

- [6] K.C. Chang, Y. Bar-Shalom, Joint probabilistic data association for multitarget tracking with possibly unresolved measurements and maneuvers, IEEE Transactions on Automatic Control AC 29 (7) (1984) 585–594.

- [7] F.E. Daum, R.J. Fitzgerald, The importance of resolution in multiple target tracking, in: Proceedings of SPIE 2235, Signal & Data Processing of Small Targets, vol. 329, 1994.

- [8] G. van Keuk, S. Blackman, On phased-array tracking and parameter control, IEEE Transactions on Aerospace and Electronic Systems (AES) 29 (1) (1993).

- [9] T. Kirubarajan, Y. Bar-Shalom, W.D. Blair, G.A. Watson, IMMPDAF solution to benchmark for radar resource allocation and tracking targets in the presence of ECM, IEEE Transactions on Aerospace and Electronic Systems (AES) 35 (4) (1998).

- [10] R. Klemm, Principles of Space–Time Adaptive Processing, IEE Publishers, London, UK, 2002.

- [11] W. Koch, Target tracking, in: S. Stergiopoulos (Ed.), Advanced Signal Processing Handbook: Theory and Applications for Radar, Sonar, and Medical Imaging Systems, CRC Press, 2000 (Chapter 8).

- [12] W. Koch, GMTI-tracking and information fusion for ground surveillanceProceedings of Signal & Data Processing of Small Targets, vol. 4473, SPIE, San Diego, 2001, pp. 381–393.

- [13] W. Koch, On adaptive parameter control for phased-array tracking, in: Proceedings of Signal & Data Processing of Small Targets, vol. 3809, SPIE, Denver, USA, 1999, pp. 444–455.

- [14] W.m. Koch, On Bayesian MHT for formations with possibly unresolved measurements—quantitative results, in: Proceedings of SPIE 3163, Signal and Data Processing of Small Targets, vol. 417, 1997.

- [15] W. Koch, R. Klemm, �Ground target tracking with STAP radar�, in: IEE Proceedings Radar, Sonar and Navigation Systems, Special Issue: Modeling and Simulation of Radar Systems, 2001, vol. 148 (3), invited paper.

- [16] W. Koch, G. van Keuk, Multiple hypothesis track maintenance with possibly unresolved measurements, IEEE Transactions on Aerospace and Electronic Systems (AES) 33 (2) (1997).

- [17] S. Mori, C.-Y. Chong, E. Tse, R.P. Wishner, Tracking and classifying multiple targets without a priori identification, IEEE Transactions on Automatic Control, AC-31 401 (1986).

- [18] U. Nickel, Performance measure for monopulse with space–time adaptive processing, in: Proceedings of the RTO-SET Symposium on Target Tracking and Data Fusion for Military Observation Systems, Budapest, October 2003.

- [19] W. Blanding, W. Koch, U. Nickel, On adaptive phased-array tracking in presence of main-lobe jammer suppression, FGAN-FKIE Research Report Nr. 97 (available from the author). To be presented at SPIE Signal and Data Processing of Small Targets (SPIE SMT 2006), April 17–21, 2006, Orlando, FL, USA.

- [20] B. Ristic, S. Arulampalam, N. Gordon, Beyond the Kalman Filter: Particle Filters for Tracking Applications, Artech House Radar Library, 2004.

- [21] D. Salmond, N. Gordon, Group tracking with limited sensor resolution an a finite field of view, Signal & Data Processing of Small Targets, vol. 4048, SPIE, 2000, pp. 532–540.

- [22] P.W. Sarunic, R.J. Evans, Adaptive update rate tracking using IMM nearest neighbour algorithm incorporating rapid re-looks, in: IEE Proceeding on Radar, Sonar, and Navigation, vol. 144 (4), 1997.
