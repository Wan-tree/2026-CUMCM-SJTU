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
