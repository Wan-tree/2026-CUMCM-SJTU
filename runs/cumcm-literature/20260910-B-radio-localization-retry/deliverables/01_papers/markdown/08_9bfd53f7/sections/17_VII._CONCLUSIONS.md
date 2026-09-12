## VII. CONCLUSIONS

In this paper, we addressed the problem of planning coverage paths for RFID tags discovery with a mobile robot equipped with an RFID reader. The solution we presented follows an online approach and uses MCDM to define a Next-Best-Sense strategy that chooses the next sensing pose by optimizing multiple criteria. Experimental evidence, both in real world and simulation, shows the potential of NBS in finding effective exploration strategies which lead to high tag localization precision (less than a meter). The main limitation of this work is linked with the resolution of the map which affects the computational time and the tags detection precision. Future work will address this trade-off, for example using a topological map [8] for the navigation and a finer resolution for the tag detection or by adapting the resolution in the areas

2377-3766 (c) 2020 IEEE. Personal use is permitted, but republication/redistribution requires IEEE permission. See http://www.ieee.org/publications_standards/publications/rights/index.html for more information. Authorized licensed use limited to: University of Lincoln -UK. Downloaded on June 12,2020 at 07:52:56 UTC from IEEE Xplore.  Restrictions apply.

and Automation Letters

8

This article has been accepted for publication in a future issue of this journal, but has not been fully edited. Content may change prior to final publication. Citation information: DOI 10.1109/LRA.2020.3001539, IEEE Robotics

IEEE ROBOTICS AND AUTOMATION LETTERS. PREPRINT VERSION. ACCEPTED JUNE, 2020


<!-- Start of picture text -->
3123<br>INB<br>NGE<br>INB<br><!-- End of picture text -->

Num. Configurations

Fig. 7: Map and RFID coverage results obtained in the Gazebo simulator and with a prototype robot.

of interest. Another extension is to scale the exploration to the spatiotemporal dimension [25], to find tags which change position over time (inventory management applications) in an environment with moving obstacles [26], [27]. Moreover, we will work on improving the tag detection precision. For example, allowing variable transmitted power can reduce the number of required robot configurations, reducing overlapping in exploration. Finally, the probabilistic sensor model of the RFID tag detection could be extended to take into account also the phase of the received signal. This, together with a finer resolution map, would allow an even more precise tag localization.
