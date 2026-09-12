> **Transcription note (added by the reviewer, not part of the paper).** This reading transcript retains the English text of the six-page Chalmers author-version PDF. It restores the two-column reading order and the omitted displayed equations after page-by-page visual inspection. Equations (11)–(12) have ambiguous sign placement in the source and are reproduced only as visible characters, with an explicit warning; other source-notation caveats are listed at the end. Figure labels and captions are retained from the original text extraction; consult the PDF for the graphical panels. The simulations described in the article are the authors' reported experiments; this conversion performs no new simulation.

# **Chalmers Publication Library**

### **Characterizing the Worst-Case Position Error in Bearing-Only Target Localization**

This document has been downloaded from Chalmers Publication Library (CPL). It is the author´s version of a work that was accepted for publication in:

#### **Workshop on Positioning, Navigation and Communication (WPNC)**

Citation for the published paper:

Gholami, M. ; Gezici, S. ; Wymeersch, H. et al. (2015) "Characterizing the Worst-Case Position Error in Bearing-Only Target Localization". Workshop on Positioning, Navigation and Communication (WPNC)

Downloaded from: http://publications.lib.chalmers.se/publication/218784

Notice: Changes introduced as a result of publishing processes such as copy-editing and formatting may not be reflected in this document. For a definitive version of this work, please refer to the published source. Please note that access to the published version might require a subscription.

Chalmers Publication Library (CPL) offers the possibility of retrieving research publications produced at Chalmers University of Technology. It covers all types of publications: articles, dissertations, licentiate theses, masters theses, conference papers, reports etc. Since 2006 it is the official tool for Chalmers official publication statistics. To ensure that Chalmers research results are disseminated as widely as possible, an Open Access Policy has been adopted. The CPL service is administrated and maintained by Chalmers Library.

(article starts on next page)

## Characterizing the Worst-Case Position Error in Bearing-Only Target Localization

Mohammad Reza Gholami<sup>♮</sup> , Sinan Gezici<sup>∗</sup> , Henk Wymeersch<sup>♭</sup> , Erik G. Str¨om<sup>♭</sup> , and Magnus Jansson<sup>♮</sup>

♮ ACCESS Linnaeus Center, Electrical Engineering, KTH–Royal Institute of Technology, Stockholm, Sweden

- ∗ Department of Electrical and Electronics Engineering, Bilkent University, 06800, Ankara, Turkey

- ♭ Department of Signals and Systems, Chalmers University of Technology, Gothenburg, Sweden

Emails: mohrg@kth.se, gezici@ee.bilkent.edu.tr, {henkw, erik.strom}@chalmers.se, janssonm@kth.se

**_Abstract_ —The worst-case position error provides valuable information for efficiently designing location based services in wireless networks. In this study, a technique based on a geometric approach is investigated for deriving a reasonable upper bound on the position error in bearingonly target localization. Assuming bounded measurement errors, it is first observed that the target node location belongs to a polytope. When a single estimate of the target location is available, the maximum distance from the estimate to extreme points of the polytope gives an upper bound on the position error. In addition, a technique based on outer approximation is proposed to confine the location of the target node to an ellipsoid. Simulation results show that the proposed upper bound is tight in many situations. It is also observed that the proposed techniques can be effectively used to derive sets containing the location of target nodes.**

**Index Terms– Angle of arrival (AOA), position error, upper-bound, outer-approximation, extreme points.**

#### I. INTRODUCTION

Position information plays a vital role for many location-aware services in next generation wireless systems [1]. In the absence of GPS signals, e.g., due to lack of access to GPS satellites in indoor-type scenarios, the position information can be extracted from a network consisting of a number of reference nodes at known locations via some type of measurements between different nodes such as time-of-flight or angle of arrival (AOA) [2]. In AOA-based localization, the angles estimated between a target and anchor nodes are used to estimate the location of the target node. Different algorithms, e.g., based on maximum likelihood or least squares, can be developed to estimate the location of the target node [3], [4].

Various approaches have been suggested to study the performance of positioning algorithms. For example under some regularity conditions on the distribution of measurement errors, the Cram´er-Rao lower bound (CRLB) provides a lower limit on the variance of any unbiased estimator [5]. It is noted that the CRLB and other performance metrics studied in the literature generally depends on the true location of the target node; hence, they may face some drawbacks for practical applications. In addition, available benchmarks such as the CRLB are useful in the statistical sense, i.e., on average. For example, if only a single estimate of the location is available, it is not clear how existing approaches can provide useful information [6].

Besides the lower bounds on the position estimation error, in some situations we may need to characterize the worst-case position error. The worst-case position error can be useful for designing and offering services in, e.g., position based recommender systems. In this study, we investigate the lowest tractable upper bound (in terms of complexity) on the position error based on a geometric interpretation. To do that, we consider a technique, originally investigated in the previous work for distance based positioning [6], [7], in which the target location is trapped to a closed bounded set (feasible set) and then an upper bound on a single position error is defined with respect to the feasible set. We formulate the problem of obtaining an upper bound on the position error as finding the maximum distance from the estimate to the feasible set, which is a nonconvex problem and in general might be difficult to solve. A relaxation technique can be used to solve the nonconvex problem. Alternatively, assuming the feasible region is bounded, we instead find the _extreme points_ of the feasible set (a polytope) and caculate the maximum distance to those points. Using the estimate and an upper bound, we can also find a ball that contains the location of target node. In addition, when the extreme points of the polytope are available, we can also obtain a minimum volume ellipsoid containing the location of the target node.

In summary, the main contributions of this study are

- an extension of the idea of upper bound to AOAbased localization,

- an upper bound based on the maximum distance from a single estimate to the extreme points of a polytope derived from AOA measurements,

- a minimum volume ellipsoid covering the polytope that contains the location of the target node (without having any estimate of the target location).

The remainder of the paper is organized as follows. Section II explains the signal model considered in this study. In Section III, an upper bound on the position error is investigated. Simulation results are presented in Section IV. Finally, Section V makes come concluding remarks.

#### II. SYSTEM MODEL

Consider a 2D wireless network<sup>1</sup> consisting of N anchor nodes located at zi = [xi yi]<sup>T</sup> ∈ R<sup>2</sup> , i = 1, . . . , N . The angle estimate between the anchor nodes and a target node at unknown location s = [xs ys]<sup>T</sup> ∈ R<sup>2</sup> (in radians) is given by [8]

$$
\hat\theta_i=\underbrace{\operatorname{atan}\frac{y_s-y_i}{x_s-x_i}}_{\triangleq\theta_i}+n_i,\qquad i=1,\ldots,N.\tag{1}
$$

where the measurement error ni is modeled by some proper distributions [9].

_Assumption 1:_ For the rest of the paper, we assume that ys ≥ yi; hence 0 ≤ θi ≤ π.

To avoid ambiguities due to noise, we modify the estimate in (1) as

$$
\hat\theta_i=\min\{\pi,\max\{\check\theta_i,0\}\},\qquad i=1,\ldots,N.\tag{2}
$$

We also assume that the angle θ<sup>ˆ</sup> i is computed with respect to a global coordinate systems, meaning that the orientation is known in every anchor node.

Based on AOA measurements in (1), we can develop a localization algorithm to estimate the location of the target node. Suppose an estimate of the target location, say sˆ, is available. We are then interested in characterizing the position error defined by

$$
e(\boldsymbol s)\triangleq\|\hat{\boldsymbol s}-\boldsymbol s\|.\tag{3}
$$

It is clear from (3) that the position error depends on the true unknown location s; hence, it may be difficult to characterize the position error. Instead, we may consider the worst-case position error. As mentioned earlier, the worst-case position error provides useful information for various location based services. To study the worst-case position error, we can consider the following optimization problem:

$$
\begin{aligned}\underset{w}{\operatorname{minimize}}\quad &w\\ \text{subject to}\quad&e(\boldsymbol s)\le w,\\ &\boldsymbol s\in\mathcal S.\end{aligned}\tag{4}
$$

where S is a feasible set containing the possible values of the location of the target node.

Determining a suitable feasible set in (4) can be quite challenging. We now consider a simple approach to obtain a useful feasible set S. We first make the following assumption [10].

_Assumption 2:_ The measurement errors in (1) is assumed to be distributed over a bounded set, i.e., ni ∈ {Li, Ui}.

Assumption 2 implies that the measurement error in the AOA estimate in (1) cannot be arbitrarily large. This assumption can, at least approximately, be valid in some practical scenarios, e.g., in cases with high signal-to-noise ratios (SNRs).

We assume that the lower and upper bounds $L_i$ and $U_i$ are _a priori_ known. If $L_i$ and $U_i$ are unknown, they can be estimated from measurements. For example, if there are multiple measurements $\hat\theta_i^k$, $k=1,\ldots,K$ ($K$ is the number of AOA estimates in the anchor node $i$) and if $K$ is sufficiently large, we can use the following approach to estimate $L_i$ and $U_i$:

$$
\hat L_i=\min_k\overline{\hat\theta}_i^k,\qquad \hat U_i=\max_k\overline{\hat\theta}_i^k.\tag{5}
$$

where $\overline{\hat\theta}_i^k\triangleq\hat\theta_i-(1/K)\sum_{i=1}^{K}\hat\theta_i$. From Assumption 2 and the relation in (1), we can conclude that

$$
\underbrace{\max\{\hat\theta_i-U_i,0\}}_{\triangleq m_{Li}}\le\theta_i\le\underbrace{\min\{\hat\theta_i-L_i,\pi\}}_{\triangleq m_{Ui}}.\tag{6}
$$

> **Source-index note — PDF page 3.** The centered-angle definition preceding (6) is transcribed as printed, including its repeated summation index and missing measurement superscript on the right-hand side; its indexing has not been silently corrected.

meaning that the true θi belongs to an interval defined by the estimate θ<sup>ˆ</sup> i and bounds Li and Ui.

We first define the following halfplanes:

$$
\mathcal H_i^L\triangleq\bigl\{\boldsymbol s\mid \boldsymbol a_{li}^{T}\boldsymbol s\ge b_{li}\ \text{if }m_{Li}\le\pi/2\ \&\ \boldsymbol a_{li}^{T}\boldsymbol s\le b_{li}\ \text{if }m_{Li}\ge\pi/2\bigr\}.\tag{7}
$$

$$
\mathcal H_i^U\triangleq\bigl\{\boldsymbol s\mid \boldsymbol a_{ui}^{T}\boldsymbol s\ge b_{ui}\ \text{if }m_{Ui}\le\pi/2\ \&\ \boldsymbol a_{ui}^{T}\boldsymbol s\le b_{ui}\ \text{if }m_{Ui}\ge\pi/2\bigr\}.\tag{8}
$$

where

$$
\boldsymbol a_{li}\triangleq[-\tan(m_{Li})\ \ 1]^T.\tag{9}
$$

$$
\boldsymbol a_{ui}\triangleq[-\tan(m_{Ui})\ \ 1]^T.\tag{10}
$$

> **Unresolved source notation — PDF page 3, right column, equations (11)–(12).** The source visibly places a minus sign between each $b$ symbol and the definition sign. The following two displays retain that placement literally. They are **not verified usable formulas**; consult the PDF before interpreting or implementing them. No sign correction has been inferred.

$$
b_{li}-\;\triangleq\;\tan(m_{Li})x_i+y_i.\tag{11}
$$

$$
b_{ui}-\;\triangleq\;\tan(m_{Ui})x_i+y_i.\tag{12}
$$

We then define the following set (cone):

$$
S_i\triangleq\mathcal H_i^L\cap\mathcal H_i^U.\tag{13}
$$

From the expressions above, it is clear that the location of the target node belongs to the following convex set:

$$
\boldsymbol s\in\mathcal S=\bigcap_{i=1}^{N}S_i.\tag{14}
$$

As an example, Fig. 1 shows how upper and lower bounds on the AOA estimate can help define a feasible set –a _polytope_ – containing the location of the target node.

> 1In 3D networks both azimuth and elevation angles should be considered, but the approach can be similarly extended.

<!-- Start of picture text -->
s<br>mUi<br>θi mLi<br>zi<br><!-- End of picture text -->

Fig. 1. An example of AOA localization. The feasible set defined by the red polytope contains the location of the target node.

_Remark 1:_ It may happen that the polyhedron S is unbounded, e.g., if the target is very far from anchor nodes. But if the target is close to anchor nodes, the polyhedron (polytope) S is closed.

_Remark 2:_ Considering the polytope containing the location of target node, a simple positioning algorithm to obtain a coarse estimate of the location can be designed based on (serial or parallel) projection onto halfplanes $\mathcal H_i^L$ and $\mathcal H_i^U$. Projection onto a halfspace is simple operation [11] and the resulting algorithm would be of low complexity [12].

#### III. AN UPPER BOUND ON A SINGLE POSITION ERROR

We now employ the approach proposed in [6] to find an upper bound on the position error e(s). Namely, we consider the following optimization problem:

$$
\begin{aligned}v_b:\quad\underset{\boldsymbol s}{\operatorname{maximize}}\quad&\|\boldsymbol s-\hat{\boldsymbol s}\|\\ \text{subject to}\quad&\boldsymbol s\in\bigcap_{i=1}^{N}S_i,\\ &\|\boldsymbol s-\boldsymbol z_i\|\le d_{\max},\quad i=1,\ldots,N.\end{aligned}\tag{15}
$$

where a constraint is added based on the maximum distance from a target to an anchor node in order to make sure that the feasible region is bounded. Note that such a constraint makes sense in practice since for detecting and estimating the appearance of the target node and the AOA, respectively, we need a minimum level of SNRs, which in turn depends on the distance between two nodes. In fact, when the polytope is unbounded, the last constraint helps have a bounded solution. The optimal value vb gives an upper bound on the position error, that is, e(s) ≤ vb.

The problem in (16) is nonconvex and can be difficult to solve [13], [14]. One way to approximately solve the nonconvex problem in (16) is to employ a well-known convex relaxation technique. For details of the approach, see [6], [13].

We now assume that S is bounded and use another approach to find an upper bound on the position error. Suppose the set of k extreme points of the polytope are denoted by P = {p1, . . . , pk} (the vertices of the polytope). It is easy to conclude that the worst-case position error with respect to the ploytope S is given by

$$
v_b=\max_i\|\hat{\boldsymbol s}-\boldsymbol p_i\|.\tag{16}
$$

Note that finding the extreme points of the polytope S is not difficult if N is not large, specially for 2D networks. Now, if we form a ball with center sˆ and radius vb, i.e.,

$$
\mathcal B=\{\boldsymbol x\in\mathbb R^2\mid\|\boldsymbol x-\hat{\boldsymbol s}\|\le v_b\}.\tag{17}
$$

we can conclude that s ∈B.

Another approach to find a set containing the location of the target node is to find the minimum volume ellipsoid containing the polytope S. To find the (L¨owner-John) ellipsoid, we consider an ellipsoid defined by [15], [16]

$$
\mathcal E=\{\boldsymbol x\mid\|B\boldsymbol x+\boldsymbol d\|\le1\}.\tag{18}
$$

where B is a 2×2 symmetric positive definite matrix and d ∈ R<sup>2</sup> . The minimum volume ellipsoid is then computed by solving the following convex optimization problem [16]:

$$
\begin{aligned}\underset{B,\boldsymbol d}{\operatorname{minimize}}\quad&\log\det B^{-1}\\ \text{subject to}\quad&\|B\boldsymbol p_i+\boldsymbol d\|\le1,\quad i=1,\ldots,N.\end{aligned}\tag{19}
$$

It is noted that the sets in (17) and (19) are derived differently. For ball defined in (19), an estimate of the location is required, while for the second approach, i.e., minimum volume ellipsoid, no prior estimate of the location is required. It is clear that the second approach is more complex than the first technique.

The performance of the proposed approaches is evaluated through computer simulations for a moving target in a 2D network.

#### IV. SIMULATION RESULTS

In this section, we evaluate the performance of the proposed techniques for a network consisting of 11 anchor nodes at zi = [5(i−1) 0], i = 1, . . . , 11 and a target node moving on a trajectory according to a quadratic curve y = 0.001x<sup>2</sup> − 0.01x + 10. We consider a truncated Gaussian distribution over [−πT/180, πT/180] radians dramatized with T degress. To find the extreme points, we first calculate all the crossing points between every pair of lines and then check which points belong to the intersection of halfplanes.

We set the variance of noise ni equal to 1. In every position of the target, anchor nodes measure AOA and then a least squares (LS) technique is used to find an estimate of the location. For details of the LS algorithm, see, e.g., [17].

<!-- Start of picture text -->
1 20<br>Target location s<br>0.9 18<br>T = 1 o Estimate sˆ<br>0.8 T = 10 o 16 MinVolEllip<br>T = 15 o UppBall<br>0.7 14 Anchor node<br>0.6 12<br>0.5 10<br>0.4 8 11<br>0.3 6<br>10.5<br>0.2 4<br>0.1 2 10<br>19.619.82020. 2 0.420.6<br>0 0<br>0 1 2 3 4 5 6 7 8 0 5 10 15 20 25 30 35 40 45 50<br>Relative tightness x [m]<br>CDF<br>[m]y<br><!-- End of picture text -->

Fig. 2. The CDF of relative tightness for different noise interval.

To evaluate the tightness of the proposed technique, we consider the relative tightness as τv ≜ (vb − e(s))/e(s) [6]. We study the cumulative distribution function (CDF) of τv, i.e., Pr {τv ≤ x}. In the following, we generate e(s) from LS estimation.

Fig. 2 shows the relative tightness for different values of the lower and upper bound on the measurement noise. In every position of the target node, we consider 100 realization of measurement errors. As expected increasing the interval makes the feasible polytope S larger; hence the bound will be larger. As stated in [6], for a relatively fixed estimation error, the relative tightness degrades with increasing (the volume of) the intersection.

Fig. 3 shows how the location of the target node can be confined to feasible sets, a ball and an ellipsoid derived from the upper bound (UppBall) and the minimum volume ellipsoid (MinVolEllip). In this simulation, we set T = 5. In general, MinVolEllip is smaller than UppBall. It is also observed that the geometry of the network plays an important role in the size of the intersection and consequently on the volumes of UppBall and MinVolEllip.

Fig. 3. Moving target and feasible sets containing the location of target nodes via outer approximation and upper bound concept. The black dashed line shows the trajectory of the moving target.

#### V. CONCLUSIONS

In this study a technique has been investigated to find an upper bound on the position error. Assuming that measurement errors in AOA estimates are bounded, the location of the target node can be confined to the intersection of a number of halfplanes (a polytope). Then, the maximum distance from an estimate of the location to the polytope determines an upper bound on the position error. In addition, a minimum volume ellipsoid has been derived that contains the location of the target node. Simulation results show that the proposed bound is relatively tight in many situations.

## REFERENCES

- [1] H. Celebi, I. Guvenc, S. Gezici, and H. Arslan, “Cognitive-radio systems for spectrum, location, and environmental awareness,” _IEEE Antennas and Propagation Magazine_ , vol. 52, no. 4, pp. 41–61, 2010.

- [2] G. Mao and B. Fidan, _Localization Algorithms and Strategies for Wireless Sensor Networks_ . Information Science reference, Hershey. New York, 2009.

- [3] A. H. Sayed, A. Tarighat, and N. Khajehnouri, “Network-based wireless location: challenges faced in developing techniques for accurate wireless location information,” _IEEE Signal Process. Mag._ , vol. 22, no. 4, pp. 24–40, Jul. 2005.

- [4] S. Gezici, “A survey on wireless position estimation,” _Wireless Personal Communications_ , vol. 44, no. 3, pp. 263–282, Feb. 2008.

- [5] S. Gezici, Z. Tian, G. B. Giannakis, H. Kobayashi, A. F. Molisch, H. V. Poor, and Z. Sahinoglu, “Localization via ultra-wideband radios: A look at positioning aspects for future sensor networks,” _IEEE Signal Process. Mag._ , vol. 22, no. 4, pp. 70–84, Jul. 2005.

- [6] M. R. Gholami, E. G. Str¨om, H. Wymeersch, and M. Rydstr¨om, “On geometric upper bounds for positioning algorithms in wireless sensor networks,” _Signal Processing_ , vol. 111, pp. 179–193, 2015.

- [7] M. R. Gholami, E. G. Str¨om, H. Wymeersch, and S. Gezici, “Upper bounds on position error of a single location estimate in wireless sensor networks,” _EURASIP Journal on Advances in Signal Processing_ , vol. 2014:4, no. 1, 2014.

- [8] R. M. Vaghefi, M. R. Gholami, and E. G. Str¨om, “Bearing-only target localization with uncertainties in observer position,” in _Proc. IEEE International Symposium on Personal, Indoor and Mobile Radio Communications (PIMRC)_ , September 2010, pp. 238–242.

- [9] M. Gavish and A. J. Weiss, “Performance analysis of bearing-only target location algorithms,” _IEEE Transactions on Aerospace and Electronic Systems_ , vol. 28, no. 3, pp. 817–828, 1992.

- [10] Y. He, A. Behnad, and X. Wang, “Accuracy analysis of the two-reference-node angle-of-arrival localization system,” _IEEE Wireless Communications Letters_ , 2015.

- [11] Y. Censor and S. A. Zenios, _Parallel Optimization: Theory, Algorithms, and Applications_ . Oxford Unversity Press, New York, 1997.

- [12] M. R. Gholami, M. Rydstr¨om, and E. G. Str¨om, “Positioning of node using plane projection onto convex sets,” in _Proc. IEEE Wireless Communication and Networking Conference (WCNC)_ , Apr. 2010.

- [13] D. P. Palomar and Y. C. Eldar, _Convex Optimization in Signal Processing and Communications_ . Cambridge University Press, 2010.

- [14] A. Ben-Tal and A. Nemirovski, “Lectures on modern convex optimization,” 2012. [Online]. Available: http://www2.isye.gatech.edu/~nemirovs/Lect_ModConvOpt.pdf

- [15] S. Boyd, L. E. Ghaoui, E. Feron, and V. Balakrishnan, _Linear Matrix Inequalities in Systems and Control Theory_ . SIAM, Philadelphia, PA, June 1994, vol. 15 of Studies in Applied Mathematics.

- [16] S. Boyd and L. Vandenberghe, _Convex Optimization_ . Cambridge University Press, 2004.

- [17] K. Ho and Y. Chan, “An asymptotically unbiased estimator for bearings-only and doppler-bearing target motion analysis,” _IEEE Trans. Signal Process._ , vol. 54, no. 3, pp. 809–822, Mar. 2006.

## Transcription audit and source-notation caveats

The following notes are additions by the reviewer; they are not claims made by the authors and are not mathematical corrections to the paper.

- All 98 non-empty blocks of the original native Markdown are retained once, with interrupted sentences joined and the two-column order restored. Four damaged inline-text blocks are retranscribed from the PDF: the multiple-measurement paragraph, the centered-angle definition, Remark 2, and reference [14]. The original native Markdown and original PDF remain unchanged.
- PDF page 1 is the repository cover, page 2 is the title/abstract/introduction, page 3 contains Section II and equations (1)–(14), page 4 contains Section III, equations (15)–(19), and the beginning of Section IV, page 5 contains figures/results/conclusion and references [1]–[12], and page 6 contains references [13]–[17].
- Equations (1)–(10) and (13)–(19) were visually transcribed. This checks agreement with the visible source, not the mathematical correctness of the source. In particular, the same inequality directions printed in (7) and (8) are preserved. The singular case involving a tangent at $\pi/2$ is not repaired here.
- **Equations (11)–(12), PDF page 3, remain unresolved for mathematical use.** Their minus signs visibly precede the definition sign in this author version. The displayed characters are a literal record, not a guessed correction. Read the original PDF and establish a consistent half-plane convention before implementing these expressions.
- Assumption 2 on PDF page 3 prints $n_i\in\{L_i,U_i\}$ while describing bounded errors; the braces are retained. The definition following (5) also has inconsistent-looking measurement indices; these are retained and identified rather than changed without evidence.
- On PDF page 4, the paragraph following (15) refers to “the problem in (16)”; the later paragraph refers to “the sets in (17) and (19)” and the “ball defined in (19)”. These references are present in the source and are not silently renumbered. Equation (19) uses $i=1,\ldots,N$ although the preceding vertex set was described using $k$ points; the printed $N$ is preserved.
- The original graph-label extraction combines labels from Figures 2 and 3. Their captions and discussion are preserved in their respective logical context, but the Markdown does not reconstruct the plots. Use PDF pages 4–5 for figure geometry, curves and legends.
- The rendering review is a document-conversion check only. It is neither a replication of the article's experiments nor a formal simulation or solution of the competition problem.
