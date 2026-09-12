## Page 1

Vol.15 No.3                  J. Comput.  Sci. & Technol.           May 2000


An Optimal Online Algorithm for Halfplane Intersection

WU Jigang (U4KMI)!?, JI Yongchang (it7k #1)? and CHEN Guoliang (KKH R)*
1 Department of Computer Science, Yantai University,  Yantai 264005, P.R. China
2 Department of Computer Science and Technology
University of Science and Technology of China, Hefei 230026, P.R. China
3 National High Performace Computing Center
University of Science and Technology of China, Hefei 230026, P.R. China

E-mail: glchen@ustc.edu.cn
Received October 8, 1998; revised January 20, 1999.

Abstract   The intersection of N halfplanes is a basic problem in computational
geometry and computer graphics. The optimal offline algorithm for this problem runs
in time O(N log N).  In this paper, an optimal online algorithm which runs also in
time O(N log N)  for this problem is presented. The main idea of the algorithm is to
give a new definition for the left side of a given line, to assign the order for the points
of a convex polygon, and then to use binary search method in an ordered vertex set.
The data structure used in the algorithm is no more complex than array.

Keywords   computational geometry,  intersection of halfplanes,  online algo-
rithm, complexity


1  Introduction

The intersection of N halfplanes is a solution area of JV linear inequalities {a;r+byy+c ≤ 0,
i=0,1,2,...,N—1}.  It is one of the basic and important problems in computational geom-
etry and computer graphics and js also related directly to linear programming. In fact, the
intersection of halfplane:  is a feasible solution area of 2D linear programming.  Megiddol!]
has completely solved the linear programming in 2D and extended the offline algorithm to
nD. But an online algorithm is also needed for many problems of dynamic linear program-
ming such as the compact explanation of the feasible solution area of linear programming.
Preparata and Shamos!) systematically summarized the studies on computational geometry
in 1980s, presented an optimal offline O(N log N)! algorithm!®! based on divide-and-conquer
and proved the equivalence between the intersection of halfplanes and the sorting. In 1990s,
the computational geometry has developed in full flourish and the researches for online al-
gorithm have been reported in many fields. Milgram'4] has given the applications of online
point location in physics, Kleinberg!®! has stated that the online method is widely used by
robotics for solving problem in time because the robot must make decision quickly depend-
ing on what it has just seen. Moreover, the online algorithm is more widely used in dynamic
maintenance'®l of geometric graph.  Recently, Manocha and Krishnan!”) have given a fast
technique called algebraic pruning for curve and surface intersection, but have not given
online algebraic methods for low degree curve and surface intersection. The optimal online
algorithm for this problem is hard to design because of the directions of a given line which
cause difficulty in assigning the order for the points of a convex polygon.  In the following
sections, we first give a new definition, which  is not related to the line directions, for the
left(right) side of a given line and then assign the order for the points of a convex polygon
in order to implement the binary search method in the ordered point set. The complexity
of the online algorithm proposed in this paper  is O(N log N), where N  is the number of
halfplanes. This  is optimal according to Preparatal’).

This work  is supported by PH.D. Foundation of State Education Department of China.
tThe base of all logarithms in this paper is 2.
