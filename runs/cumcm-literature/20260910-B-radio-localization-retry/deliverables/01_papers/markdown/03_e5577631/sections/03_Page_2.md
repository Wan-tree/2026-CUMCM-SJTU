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
