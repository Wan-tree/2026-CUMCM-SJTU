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
