## **Algorithm 1** RSSI Guidance Controller

- **Require:** _M, N, E, G,_<sup>ˆ</sup> **_x_** 1: **Initialize:** 2: _∀w ∈_ [1 _, MN_ ] _, wi_ = ( _MN_ )<sup>_−_1</sup> 3: _k_ = 1 4: **loop** 5: **_z_**<sup>_k_</sup> _←_ OBSERVATION( _G,_<sup>˜</sup> _G,_<sup>ˆ</sup> **_x_**<sup>_k_</sup> ) 6: _L_<sup>_k_</sup> _←_ LIKELIHOOD( **_z_**<sup>_k_</sup> ) 7: _P_<sup>_k_</sup> _←_ BAYESESTIMATE( _P_<sup>_k−_1</sup> _, L_<sup>_k_</sup> ) 8: **_x_**<sup>_∗_</sup> _←_ PLAN( _P_<sup>_k_</sup> ) 9: **_x_**<sup>_k_+1</sup> _←_ **_x_**<sup>_∗_</sup>

- 10: _k ← k_ + 1

- 11: **end loop**

Equation (2) is the ideal case; dBi is gain relative to a standard half-wave dipole antenna, however with a non-infinite ground plane and inaccuracy in manufacturing and vibrations, the actual pattern is distorted. Further, in Sec. V we introduce an analog circuit to directly sample the RSSI. This causes a distortion of the gain pattern _G_ ( _ψ_ ). The actual gain pattern _G_ ˆ( _ψ_ ) is empirically evaluated in Sec. VI-A1. The theoretical gain pattern (presented later in Fig. 7(a)) is sampled from Eq. (2) and shows the directionality of the antenna in the foreaft asymmetry.
