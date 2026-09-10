## Page 7

plane, this  is a nontrivial task  (see,  e.g.  [Tit],  [ST]).  Since the actual execution of this
statement  is much more costly than a simple containment  test, we are interested how
often we have to go through this basic step.  Let us consider the case of computing the
smallest enclosing ball in d-space. We denote by s;(n) the expected number of executions
of ‘D := b_md(@, R)’ for a call where there are n points to cover and 6— J points are forced
on the boundary,   6 = d+ 1. Then so(n) =  1, s;(0) =  1, and for all7 > 0 and n > 0, we
have                                                 .
J
sj(n) <sj(n—1)+ film —1).                                 (2)

We claim that
sj(n)<(1+Hn),                  1            ,                               Hy = lt 5 te +—.

This is obviously true for   7 = 0 and for n = 0 (with the convention Hp = 0). For j > 0
and n > 0 the claim follows from the induction step

sj(n)  <  (1+ Hna)i + Za 4+ Hy1)i
<     I        (3         j-kt    yk            1;                 j                S-  k   (1 + Hn-1)    (~)  = (1+ Hn-1+ >) = (1+ An)       }
k=0

the first inequality uses (2) and the induction hypothesis, and the second inequality holds
since the left hand side represents the first two summands of the sum on the right hand
side. Since H, <1+I1nn for n > 1, we conclude that the expected number of executions
of the basic case is bounded by (2 + Inn).


One permutation suffices.  We investigate how many random choices our algorithm
needs and show that  it suffices to choose one random permutation of 1...n in the be-
ginning of the computation. The following considerations — although technical — will
further simplify the algorithm and lead us to a heuristic which considerably speeds up the
algorithm in practice — in particular, in higher dimensions.
Let us, in a  first step, change the view of our procedure B_MINIDISK(P, R) by assuming
that the argument P  is actually a (randomly) ordered sequence of points; the ‘else’—part
of procedure B_MINIDISK is reformulated as follows.




choose last p in P;
D := BMINIDISK(P — {p}, R);
if   p¢D then
choose a random permutation 7 of 1...(|P|—1);
D := B_MINIDISK(1(P — {p}),     RU {p});


The operation ‘P — {p}’ removes the element p in the sequence P and leaves the order
of the remaining elements unchanged. We let MINIDISK also choose a random permutation
of the points before it calls BMINIDISK:





7
