## VII. Experimental Results

We perform two bearing-only target localization experiments using a `sphero SPRK` robot [17] in order to verify realtime execution of Algorithm 1 and showcase the robustness of the algorithm in bearing-only localization. In addition to the robot, the experimental setup involves an overhead projector and a camera, and is further explained in Fig. 7. The overhead camera is used to acquire sensor measurements


<!-- Start of picture text -->
Time to localization of first target Robot trajectories across trials<br>80<br>60 1 2 3 4 5<br>40<br>20 6 7 8 9 10<br>Time to localization of second target 11 12 13 14 15<br>80<br>60 16 17 18 19 20<br>40 a<br>20 Distance from<br>true target position<br>0.6<br>Relative time between<br>first- and second-target localizations<br>80<br>60<br>40 0 criterionSuccess<br>20<br>0 Time (s) 50<br>c b<br>% of trials 0s-20s 20s-40s<br>% of trials 20s-40s 80s-100s<br>0s-20s 40s-60s 60s-80s<br>% of trials<br>0s-20s 20s-40s 40s-60s 60s-80s 80s-100s<br><!-- End of picture text -->

Fig. 8. Twenty trials of localizing 2 random targets using the `sphero SPRK` robot at a 1m×1m terrain with simulated limited sensor range of 0.2m. a) Top-view snapshots of the robot trajectories (black) across trials. The algorithm robustly localizes random pairs of static targets (shown in red) by performing cyclic trajectories around the targets (as required for useful bearing-only measurements), without path specification—the behavior results naturally from the objective of improving ergodicity with respect to the expected information density. b) The distance of the mean target estimate from true target position over time across all trials that were complete by the first 50 seconds. Distance remains constant for as long as the target is outside of the sensor range or it has not be detected yet. c) Bar graphs showing time to localization of first target (top), of second target (center) and relative time that the second target was localized after the first target (bottom), across trials. The localization of a target is defined to be successful when the ℓ<sup>2</sup> -norm of the difference between the target’s position belief and the real target position falls below 0.05, i.e., ∥α _belief_ − α _true_ ∥2 < 0.05. In 100% of the trials, the first target is localized within 40 seconds. In 80% of the trials, both targets are localized by the first 40 seconds. In 75% of the trials, the waiting time between localizing the first and second target is less than 20 seconds. Even when target detection is delayed or the EKF fails to converge in a few iterations, the robot is successful in localizing all the targets by 100 seconds.


<!-- Start of picture text -->
t = 0s 40s 80s 120s 160s 200s 240s 280s<br>0 1<br>1 target<br>2 targets<br>3 targets<br><!-- End of picture text -->

Fig. 9. The `sphero SPRK` robot robustly localizes increasing number of moving targets with bearing-only measurements. The targets’ belief— represented as a black-and-white spatial distribution—remains close to the actual targets’ location for all 280 seconds. The robot trajectories of a 40second time window are also shown in red.

of current robot and target positions that are subsequently transformed to bearing-only measurements as in (27). We

additionally simulate a limited sensor range as a circle of 0.2 m radius around the current robot position. As in the quadrotor simulation examples, we use an Extended Kalman Filter for bearing-only estimation. In all the following experiments, the ergodic controller runs at approaximately 10Hz frequency, i.e., _ts_ = 0.1 _s_ in Algorithm 1.
