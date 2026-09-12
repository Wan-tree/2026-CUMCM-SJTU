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
