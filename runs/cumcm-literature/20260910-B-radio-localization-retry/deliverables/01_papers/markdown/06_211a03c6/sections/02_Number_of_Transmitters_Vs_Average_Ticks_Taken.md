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
