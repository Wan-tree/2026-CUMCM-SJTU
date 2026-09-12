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
