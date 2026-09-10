# An Optimal Online Algorithm for Half Plane Intersection

> Text recovered with English OCR. Mathematical symbols and pseudocode require checking against the original PDF. Page headings use physical PDF page numbers.

> Limited manual review corrected only the explicitly checked symbols. Remaining equations, pseudocode, tables, figures, variables and subscripts still require checking against the original PDF.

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

## Page 2

296               WU Jigang, JI Yongchang et  al.                            Vol.15

2   Definitions and Preparatory Algorithms

The intersection of N halfplanes  is a convex area in 2D plane. This convex area may be
unclosed.  But, for the sake of stating our main idea clearly, we mainly discuss the closed
convex area.  For the unclosed area, our algorithm can also be used after being slightly
modified. In this paper, we use the vertex set of the convex polygon to indicate the convex
polygon. In this section we give some definitions and then get the vertices of convex polygon
in order.
Definition  1.  Let  1  be a line for equation ax + by+c =  0.  For a =  0, Po{zo,ya)  is
located in the left(right) side of| if and only if yo   > —c/b (yo < —c/b). Fora #0, Po(zo, yo)
is located in the left(right) side of| if and only if a(axo + byp      +c) < 0 (> 0).
In this definition, a(arg+byo+c) > 0 indicates that the signs of a and azg+byo+c are the
same. Such definition tells us that the two different lines (in their directions) ar + by+c =0
and —axr — by — c = 0 are the same line.  If the given point Py (xo, yo)  is not on the line  J,  it
must be located in the left or right of / and only at one side.  It is easy to decide which side
the given point belongs to.
Definition 2.  The perimeter of conver polygon C(Po,P,,...,Pn-—1)  is  N which  is the
number of vertices; P; ~~» P;  is the vertex set in the convez polygon from P, clockwise to P;,
that is P;, Pizi,...,Pk,Pr+i,...,P;, andk =k modN fork >N-—1.
The main ideas for giving the order of the vertex set are as follows. Select the highest ver-
tex Pi(a:, yz) and the lowest vertex Pa(ra,ya) from the vertex set V = {Po, P,,...,Pn-1},
where y, = max{y;} and yg = min{y;},        0 <i< N—1. The line F..2,; which js determined
by P, and P, splits V into two subsets V; and V2, where 1 = {P,|P;  is located in the left
of P,Pa}, V2 = {P;|P;  is located in the right of P,Pz}.  According to {y;}, we sort V; into
increasing order and sort V2 into decreasing order ai the same time, record their subscripts
and link them into a new permutztion. The following definition is necessary for stating our
algorithm.
Definition  3.  Lei m, = {t1,72,...,th}, m2 = (91, j2,---,jr}, where is # jr,  1 <8 <k,
Ll<l<r.  The inverse of 1,  ts ™? = {tk,ip—1,...,t1},  the connection of 1, and 7  is
T= {11,72} — {21, i2, wee tk, JiyJ2) we dr}.
Let S = {0,1,...,N —1} be the set of the subscripts of the elements in the vertex set
V.  5, = {yi|Fi (i,yi) is located in the  left side of P;Pa}, S2 = {y:|Pi(x:,yi)  is located
in the right side of  P,Pa}, Sy = {yo,y1,..-,yn-1}, SELECT(W, maz, min)  is a procedure
used to select the maximum and the minimum from the set W, where maz and min are the
subscript of the maximum and the minimum of the set W, respectively. Function flag(P, !)
has three values:  0, left and right, which indicate that vertex P  is located on the line  J, in
the left and in the right of  1, respectively.  Procedure FSORT(S,7) can sort the elements
in S into increasing order, where 7  is the new permutation of subscripts according to the
increasing order. The procedure for giving the order of the vertex set Vcan be described as
follows.
Procedure REORDER(V, 7); /* give the new order 7 of the vertex set V «/
BEGIN
1.   Sy, := S2:= $; Sy := {yo,y1,---,yn-1}; /* initial «/
2.  SELECT(S,,t,d); /* select the highest and the lowest vertex */
Let Idx := {0,1,...,N — 1} — {t, d};
3. Create the line    P, Pg     : ax + by+c=0;
IF a = 0 THEN write ‘error’; /* convex polygon does not exist «/
4. FOR i € Idx DO
IF flag(P;,P:Ps)=left  THEN add y; into S;  ELSE add y; into S2;
ENDFOR
5. FSORT(S, 71); FSORT(S2,72);
6. Write(m := {t, 7',d,™});

## Page 3

No.3           An Optimal Online Algorithm for Halfplane Intersection                 297


END
The Steps 1, 2, 4, 6 in the procedure can be completed in O(N), Step 3 in O(1) time, Step
5 in O(N log N) time by using sorting.  Obviously, the complexity of the whole procedure
is O(N log N).  That  is our preparing procedure, which  is used only one time before the
beginning of online operation.  If we use only online operations from the beginning to the
end, this preparing procedure is not needed.


3  Online Algorithm and Its Complexity


3.1  Main Idea

Suppose 2 is the convex area which is the intersection of N halfplanes, and the N vertices
have been reordered by using procedure REORDER. Their order is Po, Pi,..., Pnw—1.  Let
7 be an arbitrary halfplane: az + by +c ≤ 0, the boundary be the line !: ar + by+c=0,
then the convex area 2 and the halfplane 7 will enclose the new convex area 1’. The key to
create 1’ is to find the two points of intersection of the line  | and the boundary of  2 which
is a convex polygon. The main idea of our algorithm is as follows:  if P;, P; are located in
different sides of  / respectively, there is one and only one intersection point of the line  / and
the boundary of 2 from P; clockwise to P;; there is another point of the intersection from
P; counterclockwise to P;. We can use binary search method to determine the line segment
which has intersection with line  / in the vertex set from P; clockwise to P;.  If P; and 7; are
located in the same side of J, the main idea and correctness of our algoritlim are based on
the following theorem, where d(P,1) indicates the distance from the point P to the line  /.
Theorem. Let C = (Po, Pi,...,Pn-—1)  be @ conves polygon,  P; aad P;  be two arbitrary
vertices,                                                 7   > i+2.  Suppose P;..;,P;,Pi41  and P;  are located 1: the same side of line
l,d(P;,1) > d(P,,0).   Uf 20Pi21,1) > d(Pigi,l), then  all vertices from P;  clockwise to Pi+1
are located in  the same  side of tine  l; otherwise,  all vertices from P;  counterclockwise to
P;_-, are located in the same side of line l.
Proof.  Accorcing to the assumption of the theorem, there are two possible conditions:
the vertices P;_,,P;,P;41,P;  are located in the  left of the  line   J or in the right of the
line  1.  Assume without  loss of generality that they are  all in the  left of line  J.  In this
condition, d(P;-1,1) > d(P;41,!). Through the vertex P;, we drawa  line  l’||1. Because C is
a convex polygon and d(P,,1) > d(P;,1), we get d(P;,l’) > 0 from d(P;_1,!) > d(Pi41,/), and
P,_,, Pi41 are in different sides of line  l’. We can also get d(P;-1,1) > d(P;,l) > d(Pi41,0),
that  is d(P,-1,l') >  0.  Therefore,  all vertices from P; clockwise to P; through P;_, are
located in the left of line  I’. Because of l’||1, all vertices from P; clockwise to P; are in the
left of line  1. According to the assumption that P;1, is in the left of 1, we get that all vertices
from P; clockwise to P,,, are in the left of line  1. That is what we want to prove. 0
The framework of our algorithm can be described in the following.  Get a vertex P;
at random as the head vertex from the convex polygon  (initially,   P,; may be Py).  Let
t = ({N/2] +72) mod N, i.e., P; is the midpoint of the boundary of the convex polygon. For
the given line  /, we decide in which side P;, P; are located.  There are the following three
conditions for P;, P;     :
1. There  is at least one vertex on the line  /; 2.  P,, PF; are located in the different sides of
line  1; and 3.  P;, P; are located in the same side of line  J.
For the conditions  1 and 2, it is easy to find the line segment which has intersection with
the line  / by using the binary search method in the vertex set from P; clockwise to P; or from
P; counterclockwise to P;. For the condition 3, according to the theorem, we decide which
vertex (P; or P;)  satisfies the hypothesis of the theorem, construct new convex polygon
recursively, whose perimeter is only a half of that of the old one, and find the intersections.

## Page 4

298               WU Jigang, JI Yongchang et al.                            Vol.15

3.2.  Description and Analysis of the Algorithm

We give the following notations and procedures in to describe our algorithm in brief.
1. BISEARCH(P; ~ P;,Q):  the procedure to find the intersection Q by using binary search
method in the boundary consisting of P; ~ P,.
2. In the following procedure, all operations on subscripts need to do calculation mod W, where
W   is defined in the procedure. For the sake of reading easily, we also use j + 1 to indicate (j + 1)
mod W.

The main procedure and algorithm are as follows:
Procedure  SEARCH ((P;, P;), (A,r), (s, u))
/* In Pj ~ P;, find P, ~ P, and P, ~ P, which have intersection with line  | */
BEGIN

IF j —1 < 4 THEN decide the related positions of P;, P; to the line  J, directly,
and give Ph, P,, P;, Pu or report “no intersections”
ELSE BEGIN
t:=it+ [(j-1)/2],w:=j-3;
CASE
1.(flag(Pi,1) = 0) and (flag(Pi,l) =0):   hs=rs=tjs:=ui=t;
2.(flag(Pi,l) = 0) and (flag(Pi,l)    40): hi=r:=i;
IF flag(/,l) =left THEN {s:=i,u:=t} ELSE {s:=t,u:= 7};
3.(flag(P,,l) #0) and (flag(Pr,!) = 0):   h:=r:=t;
IF flag(Pi,/) =left THEN {s:=i,u:=t} ELSE {s:=t,u:= 7};
4, flag(Pi,l) 4 flag(Pi,     Yi hi=irs=tps:stu:=y
5. flag(P.,l) = flag(Pi,l):
5.1 IF d(Pi,l1) > d(P,,l) THEN {near := t,m:= i} ELSE {near = i,m:=t};
5.2 IF there is one vertex in {Prear—1, Pnear+i} which is located in
the different side of1 from Pree, THEM
let k be the subscript <f that vertex
his myrve kos] kyu  m
ELSE BEGIN
IF dO? eaz—1,1) > d(Prear+1,!) THEN SEARCH ((Pnear+1; Pm), (Rh, 7), (8, %))
ELSE SEARCH ((Pm,Pnear—1); (hy), (8, %));
&NDIF

ENDCASE

ENDIF

END
/* The following  is the main algorithm. */
Algorithm RECONSTRUCT (V,1)
BEGIN

IF N <3 THEN construct new Vdirectly by deciding vertex’s relative side to  !, one by one
ELSE BEGIN
L.SEARCH((Po, Pn-1), (hr), (s,4));
2. IF there are intersections THEN
2.1 BISEARCH(Ph,~ P;,Q1);
2.2 BISEARCH(P.~ Pu, Q2);
2.3 Reconstruct the vertex set V of the convex polygon;
ENDIF

ENDIF

END

Now we can analyze the algorithm RECONSTRUCT. Suppose the basic operation is to
decide in which side of | the point is located.  It  is easy to analyze the procedure SEARCH.
Because t = i+[(j—7)/2], the perimeter of the convex polygon can be reduced by 1/2 in each
recursive step, and the complexity is O(log(j —7)). In the main algorithm RECONSTRUCT,
suppose the step  1  is executed d times recursively. The length of P, ~ P, and P, ~~ P,
is less than or equal to N/(2¢~!), hence, the steps 2.1,2.2 need at most  [log (N/(2?~1))]

## Page 5

No.3           An Optimal Online Algorithm for Halfplane Intersection                 299

time, that  is logN—d+ 2.  The step 2.3 does not need to decide in which side of  / the
points in the vertex set are located.  Hence, the complexity of the whole algorithm  is d+
2(logN — d+ 2) + O(1) = 2logN—d+O(1) = O(log N). Obviously,  if the intersection of
the convex polygon and m halfplanes needs to be determined online from the beginning to
the end, we can execute RECONSTRUCT ™m  times and get the intersection in O(mlogm).
The complexity O(m log m) equals that of the offline algorithm!?). Because of the optimality
of Preparata’s offline algorithm!?), our online algorithm is also optimal.


4  Conclusion


In this paper we have discussed the intersection of N halfplanes. An online algorithm for
this problem  is presented. The main idea of the algorithm  is using binary search method
in an ordered vertex set. Because the offline algorithm”!  is optimal and the complexity of
our online algorithm  is equal to that of the offline algorithm, our online algorithm  is also
optimal.
The online algorithm in this paper is simple and easy to be realized. In each reconstruc-
tion of the searching in vertex set, the next section to be deleted  is adjacent to the last
section deleted in storage. An array A[l     : N] can be used to store these vertices and to
realize our online algorithm. After the new vertices, which are the intersection points of the
convex polygon and the given line  /, are created, the maintenance of the convex polygon wili
cause some data moves, that is consistent with the equivalence between the intersection of
halfplanes and the sorting!?),


## References

[1] Megiddo N. Linear time 2!gorichin for linear programming in 3” and related problems. SIAM J. Com-
put., 1983, 12(4).  759-778.
[2] Preparata F  P, Shamos Mi  Compvtaticnal Geometry: An Introduction (Chinese version).  Beijing:
Science Press, i990, pp.257-402.
[3] Preparata  r' P, Muller D E. Finding the intersection of n half-spaces in time O(nlogn).  Theoretical
Computer Science, 1979, 8(1): 45-55.
[4] Milgram M S. Does a  point  lie inside a polygon?  J. Comput.  Phys., 1989, 84(1): 134-144.
(5) Kleinberg  J M. Online search  in a simple polygon.  In Proceedings of the Fifth Annual ACM-SIAM
Symposium on Discrete Algorithms, ACM, New York, 1994, pp.8-15.
{6} Frederickson G N, Rodger S. A new approach to the dynamic maintenance of maximal points in plane.
Discrete Comput.  Geometry, 1990, 51(4): 365-374.
{7] Manocha D, Krishnan S. Algebraic pruning: A fast technique for curve and surface intersection. Com-
puter Aided Geometric Design, 1997, 14(9): 823-845.

WU Jigang was born in April, 1963. He received the B.S. degree in computational mathematics
from Lanzhou University in 1983, and studied some M.S. degree courses in Southeast University in
1984. He was Assistant Professor, lecturer successively in Lanzhou University from 1983 to 1993.
He is an Associate Professor in Yantai University and a doctoral candidate in computer science and
technology at University of Science and Technology of China. His current research interests include
parallel computing, theorem of algorithm, computational geometry and artificial intelligence.

JI Yongchang was born in May, 1971. He received the B.S. degree in computer science from
Anhui University in 1993, the M.S. degree in parallel computing from University of Science and
Technology of China in 1996, and the Ph.D. degree in 1998. His research interests include parallel
computational models, design and analysis of algorithm.

CHEN Guoliang was born in June, 1938. He is a Professor and Ph.D. advisor in high perfor-
mance parallel computing at University of Science and Technology of China. He is the director of the
National High Performance Computing Center at Hefei.  His interests include parallel computing,
computer architecture and computational geometry.
