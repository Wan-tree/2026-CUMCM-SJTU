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
