# Smallest enclosing disks (balls and ellipsoids)

> Text recovered with English OCR. Mathematical symbols and pseudocode require checking against the original PDF. Page headings use physical PDF page numbers.

> Limited manual review corrected only the explicitly checked symbols. Remaining equations, pseudocode, tables, figures, variables and subscripts still require checking against the original PDF.

## Page 1

APPEARED IN “New Results and New Trends in Computer Science”, (H. Maurer, Ed.),
Lecture Notes in Computer Science 555 (1991) 359-370.

Smallest enclosing disks (balls and ellipsoids)



EMO WELZL*

Institut fiir Informatik, Freie Universitat Berlin
Arnimallee 2-6,  W 1000 Berlin 33, Germany
e-mail:  emo@tcs.fu-berlin.de





## Abstract

A simple randomized algorithm is developed which computes the smallest enclosing
disk of a finite set of points in the plane in expected linear time. The algorithm is
based on Seidel’s recent Linear Programming algorithm, and it can be generalized to
computing smallest enclosing balls or ellipsoids of point sets in higher dimensions in
a straightforward way. Experimental results of an implementation are presented.


1  Introduction


During the recent years randomized algorithms have been developed for a host of problems
in computational geometry. Many of these algorithms are not only attractive because of
their efficiency, but also because of their appealing simplicity.  This feature makes them
easier to access for non-experts in the field, and for actual implementation. One of these
simple algorithms is Seidel’s Linear Programming algorithm, [Seil], which solves a Linear
Program with n constraints and d variables in expected O(n) time, provided d  is constant;
see also [DyF] and [Cla] for randomized LP algorithms, where Clarkson [Cla] offers the best
constant in dependence on d. The expectation is not dependent on the input distribution;
it averages over random choices (‘coin flips’) made by the algorithm. In particular, there
is no input which may force the algorithm to perform badly (like a sorted sequence causes
an implementation of Quicksort to take quadratic time).
The goal of this paper is to show that the basic idea of Seidel’s LP algorithm can be
applied to a broader class of optimization problems, including the computation of smallest
volume enclosing balls (or ellipsoids) of point sets in d-space in expected linear time for
fixed d. The dependence of the constant in d is O(6 6!), where   6 = d +1   in the case of
balls, and 6 = (d+ 3)d/2 in the case of ellipsoids.
A deterministic linear time algorithm for computing smallest enclosing balls has already
been presented by Megiddo in [Meg]. However his method is not nearly as easy to describe
and to implement, and the dependence of the constant in d falls far behind the one achieved
by our method. In the plane, a simple O(n log n) algorithm can be found in [Sky]. There

*Work partially supported by the ESPRIT II Basic Research Action Program of the EC under contract
no. 3075 (project ALCOM)





1

## Page 2

are several other methods described in the literature, mostly without time analysis; see
e.g.  [DOF], where three approaches are compared.
The best previous method, due to Post [Pos], for computing smallest volume enclosing
ellipsoids has running time O(n”); see also [ST],  [Tit].
The presentation in Section 2 will concentrate on the case of smallest enclosing disks
in the plane, but the extensions will be obvious as soon as the principle is revealed.  In
Section 3 we describe a few variations; perhaps most important, we provide a heuristic
which leads to a significant improvement of the performance of the procedure and allows
to compute the smallest enclosing ball for a set of 5000 points in 10-space, say, which is
out of reach for the original method. Experimental results are presented.


2  The algorithm

Given a set P of n points in the plane, let md(P) denote the closed disk of smallest radius
containing all points in P. We allow also P =  0, when md(P) = 0, and P = {p}, when
md(P) = p.
It is easy to see that such a disk is unique: Suppose D, and Dp» are smallest enclosing
disks of equal radius r with centers z, and z9, respectively.  If   P  C D,; and P C Dg, then
PCD, N Dz», and D, MN Dz is contained in the disk D with center $(z1 + 22) and radius
Vr? — a”, where a is half the distance between z; and z. Hence a = 0, since otherwise
D has a radius smaller than r contradicting the fact that D, and D2 are smallest disks.
Consequently, D; and D2 coincide.
We will need also the fact that md(P) is already determined by at most three points in
P which lie on the boundary of md(P). That is, there is a subset S of P on the boundary
of md(P) such that |S| < 3 and md(P) = md(S); so ifp ¢ S, then md(P — {p}) = md(P),
or equivalently, if md(P — {p})  # md(P) then p € S andp  lies on the boundary of md(P).
These are known facts; a somewhat more general version of these claims as we need  it
here will be proved below.
For a set P of n points, we compute md(P) in an incremental fashion, starting with
the empty set and adding the points in P one after another while maintaining the smallest
enclosing disk of the points considered so far.  Let P = {p,po,...,pn} and suppose we
have already computed D = md({pi,po,...,pi})  for some  7,  1 <i <n.  If piyi € D,
then D is also the smallest enclosing disk of the first                                   2 + 1 points, and we can proceed to
the next point. Otherwise we use the fact that p;,1 has to lie on the boundary of D! =
md({p1,p2,---,Pi41})  (as claimed above), and we compute D’ bya  call to a procedure
b_minidisk(A,p) which computes the smallest disk enclosing A = {p1,po,...,pi;} with
p = pi41 on its boundary.
The intuition  is that the problem becomes easier as we fix a point p to be on the
boundary of the disk, since this can be seen as a decrease in the degrees of freedom we
have.  So, for the time being,  let us assume that b-minidisk exists already.  Then the
above algorithm can be formulated as a recursive procedure as follows.





2

## Page 3

function procedure minidisk(P);   comment:  returns md(P)

if        P=∅   then

D:=∅

else

choose  p€  P;
D :=minidisk(P — {p});
if   p¢D then
D := b-minidisk(P — {p},p);

return D;

Before we provide a description of b-minidisk(A,p), let us assume that it needs c|A|
steps to compute its output. What  is the time complexity of our algorithm? We choose
p € P randomly, each point in P with equal probability 1/|P|. Let t(n) be the expected
number of steps taken by minidisk(P) for |P| =n. Then t obeys

t(n)   <1+t(n —1) + Prob(p ¢ md(P — {p})) -e(n — 1),

where  ‘1’ accounts for the constant work required, and the two other terms refer to the
expected work caused by the calls to minidisk and b_minidisk, respectively. There are at
most three points p in P such that md(P) 4 md(P — {p}); for all other points we have that
p € md(P — {p}) and so Prob(p ∉ md(P — {p})) ≤ 3/n. We conclude that t(n) < (1+ 3e)n.
The algorithm for b_minidisk(A,p) follows roughly the same lines as minidisk pro-
vided above, but now we need as a subroutine a procedure that computes the smallest
disk enclosing a set of points with two specified points on its boundary, and so on. Before
we give a full description of these procedures, we introduce a notion and prove a basic
lemma.
For P and R  finite sets of points in the plane, let b:md(P, R) be the closed disk of small-
est radius which contains all points in P with all points in R on its boundary. Obviously,
b.md(P, ∅) = md(P), and b-md(P, R) may be undefined as soon as R is nonempty.

Lemma 1 Let P and R be finite point sets in the plane,   P nonempty, and letp be a point
in P.
(i) If there  exists a disk containing P with R on its boundary, then bmd(P, R)  is well-
defined (unique).
(ii) Ifp  ¢ b-md(P — {p},R) then p lies on the boundary of bsnd(P, R), provided it exists,
i.e., bamd(P, R) = b-md(P — {p},     RU {p}).
(iii) If bamd(P, R)  exists, there is a set S of at most max{0,3—|R|} points in P such that
b.md(P, R) = b-md(S, R).

Proof. We prepare the proof with a definition of a convex combination of two disks.
A closed disk with center z and radius r > 0 can be written as the set of points x
satisfying f(x) <1 for f(x) = +||a — z||?; the points on the boundary are those which
satisfy equality.  Let Do and D, be disks with defining functions fp and f1, respectively.
For each A, 0 < A <1, the set of points x satisfying

fr(z) = (1 — A) fo(z)   + Afi(z) <1

is again a disk D);  if Do and Dy; are distinct, then, for    0 < A <  1, the radius of D)  is
smaller than the maximum of the radii of Do and D,.  These facts can be checked by



3

## Page 4

elementary calculations.  Moreover,  it can be directly read off the definition of f, that
Dy  D> Do   ND, and that the boundary of D) contains the intersection of the boundaries
of Do and Dy.
For a proof of (i), let us first observe that the infimum of all radii which allow closed
disks containing P with R on the boundary can actually be realized by a closed disk.
Suppose now that there are two distinct disks Dp and D,; which attain this minimum.
Then Dy, defined for    \ = $ as above, is also a disk containing P with R on its boundary,
but with a smaller radius; contradiction.
The proof of (ii) assumes first that   p ¢ Do = bimd(P — {p}, R) and p does not lie on
the boundary of D; = b-md(P,R).  As D) continuously deforms Do into D; as X goes
from 0 to  1, there is a value \’ <  1 for which p lies on the boundary of Dy).  This disk
covers P, has p on its boundary (in addition to R), and  it has a radius smaller than the
one of D,; contradiction.
Finally  let us  settle  (iii).   If  |R| >  3, then b-md(P,R) = b_md(Q,R),  provided
bmd(P, R)  exists.  So  let us assume that R contains two points at most.  Note that
(ii) shows already, that b_md(P, R) = b_md(S, R), for S the set of points in P which lie
on the boundary of b-md(P, R). So if the points in P U R are in general position,  i.e., no
four cocircular, then we are done. Otherwise perform an infinitesimal perturbation on the
points in P, so that for the resulting point set P’, we have P’U R in general position (this
is possible, since |R| < 2). Then the preimages of the at most 3 — |R| points S’ on the
boundary of b-md(P’, R) provide the set S as required (details omitted).
Note that in general the set S  is not unique.  The important implication of  (iii)  is
that there are at most max{0,3 — |R|} points in P for which p ¢ b-smd(P — {p}, R). The
reader may find a shorter proof of the lemma (perhaps less ‘notational’), but the intention
was to allow an almost verbatim generalization to balls in higher dimensions (and even to
ellipsoids).
Point  (ii) of the lemma suggests how to compute b_md(P, R).  If  P = 0, the problem
is easy, and we compute b_-md(@, R) directly.  Otherwise we choose a random p € P and
compute D = b-md(P—{p}, R). Ifp € D, then b-md(P, R) = D; otherwise, b:md(P, R) =
b-md(P—{p}, RU{p}).  Ina   first reading of the following procedure, the reader is supposed
to neglect the bracketed part ‘or  |R| = 3’; but ‘D defined and’ should be observed.

function procedure B_MINIDISK(P,R);  comment:  returns b_md(P, R)
if    P=@  [or  |R| =3] then
D := b.md(9, R)

else

choose random pe P;
D := B_MINIDISK(P — {p}, R);
if [D defined and] p¢D then
D :=B_MINIDISK(P — {p},     RU {p});
return D;

Our original problem of computing md(P) can be solved by:

function procedure MINIDISK(P);  comment:  returns md(P)
return B_MINIDISK(P, 9);

Note that since b-md(P,9)  is always defined, in the whole computation initiated by
MINIDISK no call to B_MINIDISK returns an undefined result. What does that mean for



4

## Page 5

the case when we call B_MINIDISK with a boundary set R of cardinality 3? The disk  is
already determined by these points, so the only thing that remains to be done is to check
whether all points to be covered are in this disk.  If the test fails for a point p, we make
a call to BMINIDISK with boundary set RU {p} — four points which are not cocircular
— and the returned value will be undefined.  This cannot happen in a computation of
b_md(P,@). So there was no reason to check!
The conclusion is that  if we use procedure B_MINIDISK as a subroutine of MINIDISK
only, then we can speed it up by inserting the bracketed part ‘or  |R| = 3’, and leave out
the test for ‘D defined’.

It remains to analyze the procedure MINIDISK considering the version of B-MINIDISK
using the shortcut for |R| = 3. The analysis is basically identical to the one given in [Seil],
and it is an instance of backwards analysis of which many examples can be found in [Sei2].
We want to count the expected number how often we execute the test ‘p ¢ D’. The actual
number of steps will be a constant multiple of this value (as long as P is nonempty). To
this end, for 0 < j < 3, let t;(n) be this number for a call BMINIDISK(P, R) with |P| =n
and |R| = 3 — j. Then observe that to(n) = 0; this might be irritating, but the constant
amount of work needed in this case is accounted for by the test which lead to the respective
call. Obviously, also ¢;(0) = 0.
For      7 >  0 and n >  0, we do one  call BMINIDISK(P — {p},R) — p a random
point in P —, one test  ‘p ¢ D’, and one call B_MINIDISK(P — {p}, RU {p}), provided
b-md(P, R) # bamd(P — {p},  R). The probability that the latter happens  is at most L
as it follows from Lemma 1(iii): there is a set S of at most 3 — |R| = 7 points in P with
bmd(P, R) = b-md(S, R); so out of the n choices we have for p, at most 7 will cause this
second subroutine  call.  Note that not even all points p in such a set S need to satisfy
bimd(P, R) 4 b-md(P — {p}, R), and actually this probability may be as small as 0 (even
when R is empty), e.g., if the points are the vertices of a regular 6-gon.
We obtain the recursion

ti(n) <tj(n—1) +14 “tj a(n — 1),                              (1)

and so t1(n) < n, te(n) < 3n, and t3(n) < 10n.  ‘10’ is the constant observed for point sets
uniformly distributed in the unit disk (see experimental results in Section 3).


Theorem 2 MINIDISK computes the smallest enclosing disk of a set of n points in the
plane in expected O(n) time.


3   Variations, extensions

As indicated in the Introduction, we now can easily extend the algorithm to problems also
in higher dimensions, as smallest enclosing balls and ellipsoids.


Balls.  The algorithm of the previous section may be used for computing the ball of
smallest radius enclosing a set P of n points in IR¢.  The only difference (except  for
perhaps renaming the procedure to MINIBALL) is that the constant 3 is replaced by d+ 1,
since a sphere in IR¢  is determined by d+ 1 points. Of course, we have to redefine also
b.md(P, R) in the obvious way. Lemma 1 generalizes with ‘3’ replaced by ‘d+ 1’; actually,
its proof can be taken over almost verbatim, see also [Jun].



5

## Page 6

The recursion (1)  is still valid, with the difference that the running time is now deter-
mined by ts(n) (instead of t3(n)) for    6 =d+1. Note that a test for a point in a ball takes
now O(6) arithmetic operations. A simple proof by induction demonstrates
tj(n) < (3k=1J i)1).gin= |[(e—1)g!|n.

for                                     7 >  1. The bound can be shown to be tight (up to low order terms), e.g.  for sets of
n points in IR4, with buckets of n/(d +1) points clustered around the d+ 1 vertices of a
regular simplex.
Leaving the verification of our claims to the reader (perhaps via a second reading of
Section 2), we state our result.

Theorem 3 The smallest enclosing ball of a set ofn points in d-space can be computed
in expected time O(d6!n),          6 =d+1, by a randomized algorithm.


Ellipsoids.  An ellipsoid is the affine image of the unit ball centered at the origin.  So
we can define such an ellipsoid in IR@ as the set of points     c € R® satisfying f (x) <  1,
f(z) = (x—z)" A(x — z), where z is the center of the ellipsoid, and A  is a positive definite
matrix. Note that f does not change,  if we vary a pair of elements symmetric along the
main diagonal, as long as its sum remains the same. Consequently, we may as well assume
that A  is symmetric.  This leads to the known fact that an ellipsoid  is determined by
(d+ 3)d/2 points on its boundary.
For a point set P in JR¢ we define me(P) as the ellipsoid in the affine hull of P which
contains all points in P, and has smallest volume. Unicity of me(P) was proven in [Beh],
[DLL].  Again the algorithm from the previous section can be adapted to compute the
smallest ellipsoid enclosing a point set in a straightforward way. Now the ‘parameter  3’
has to be replaced by 6 = (d+ 3)d/2. Lemma 1 also generalizes, although a few facts in
its proof are somewhat more tedious to verify (see also [Pos], [Juh]).

Theorem 4 The smallest volume enclosing ellipsoid of a set of n points in d-space can
be computed in expected time O(66!n), 6 = (d+ 3)d/2, by a randomized algorithm.

It is perhaps worthwhile to mention here that the smallest volume enclosing ellipsoid
of a convex polytope P — also called Lowner—John ellipsoid — has the property, that if it
is scaled by a factor 4 about its center, then it is contained in P, [Joh],  [Lei]. This shows
that the Lowner—John ellipsoid approximates a polytope P with some guaranteed quality,
which makes it attractive for a bounding ‘box’—heuristic, e.g. in motion planning. Smallest
enclosing ellipsoids are also used in statistics for peeling off outliers in multidimensional
data, [Bar].
There are a number of other problems which can be solved with the method, as e.g.
computing the largest ball or ellipsoid in the intersection of halfspaces bounded by hy-
perplanes, or convex programming in general. The main ingredients needed are a notion
corresponding to ‘lies on the boundary’, and an analogue of Lemma 1.

Expensive operations.  When it comes to actually implementing the algorithm, most
of the effort goes to the solution of the basic case,  i.e., the realization of the statement
‘D := b_md(@,R)’;  in particular,  in higher dimensions, and already for ellipses in the



6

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

## Page 8

function procedure MINIDISK(P);  comment:  returns md(P)
choose a random permutation 7 of  1...|P|;
return B_MINIDISK(7(P), 6);

It is clear that nothing changes in the expected running time: choosing the last element
in a random order of the elements in a set is the same as choosing a random element in the
set. We want to argue that if the only random permutation is the one chosen in MINIDISK,
still nothing changes in the expected running time.
For a sequence P and a set R of points in the plane,  |R| <  3,  let T(P,R) be the
expected running time of the call B-MINIDISK(P, R) in the formulation above. Then the
expected running time of MINIDISK(P)  is


1
(P)=— > T(n(P),0),
TESyn

for n = |P| and S,, the set of all permutations of 1...n.
If P is nonempty andp  is the last point in r(P), then

T(n(P),R)  =  T(n(P) — {p},R) +1
1
+ hI* pESn-1>|  x(p ¢ bnd(P — {p},  R)) T(o(P — {p}), RU {p}),

where x(-)  is 1, if its argument is true, and 0, otherwise. We get

“(P) = a Uper     ~~    T(a(P),0)
p  last inn (P)
=hYper   YD  [TO(P- {p}),0) +1
oESn-1
+——1    YO xp ¢b.amd(P ~ {p}, 0) T(o(P — {P}), {P})]
(n — 1)! pESn-1
=hYper     |  Yo To(P - {P}).0)
aESn-1
+(n—-1)!
+ Y xp ¢bnd(P - {p},0))TP — {P}), {P})]
pESn-1
=AYver   YO  [P(r(P = {p}),0) +1
TESn_-1
+ x(p ¢ b-md(P ~ {p},0)) T(r(P — {p}),{e})].

The last expression in this derivation represents the expected time in case BMINIDISK(P, R)
does not choose a new permutation for its calls if   R = 9, and similar transformations show
the fact for R arbitrary.
Consequently, the revised version of MINIDISK has the same expected running time
in terms of the number of containment queries,  if it uses BMINIDISK with the following
‘else’—part.




8

## Page 9

choose last p in P;
D := BMINIDISK(P — {p}, R);
if   p¢D then
D :=B_MINIDISK(P — {p},     RU {p});



The actual running time of the procedure decreases, of course, since we save the gen-
eration of random numbers except for those needed for the first permutation.


A move-to-front heuristic.  Considering the just developed one-permutation-version,
what would be a good permutation to begin with? Of course, if the first elements are those
which determine the solution, then we have the optimal situation, and the algorithm
will not make more than n + O(1) containment queries.  Somewhat less ambitious, we
would like to have points early in the sequence which determine a disk with few points
outside. Although we are not given such a sequence, we can gradually update the sequence
during the computation by moving points to the front of the sequence which we consider
important.  Intuitively, these are the points p which satisfy the test  ‘p ¢ D’. This leads
us to the final iteration of our algorithm with the move-to-front heuristic implemented.
Here we assume that the point set  is stored in a global sequence, preferably in a linked
list which enables us to move points to the front in constant time.

function procedure MIFDISK(P);  comment:  returns md(P)
choose a random permutation 7 of  1...|P|;
return B_MTFDISK(7(P),0);

function procedure B_MTFDISK(P,R);  comment:  returns b_md(P, R)
if P=@ or  |R| =3 then
D := b_md(9, R)

else

choose last p in P;
D := BMTFDISK(P — {p}, R);
if   p¢D then
D :=B_MTFDISK(P — {p},     RU {p});

move p to the first position;

return D;

At this point we do not know how to analyze MTFDISK (see Discussion), but the im-
provement in the performance in experiments is striking.


Experimental results.  The one-permutation- and the move-to-front-versions of the
algorithm have been implemented for balls in arbitrary dimensions, and for ellipses in
the plane. Table 1 displays the number of containment queries divided by n (number of
points), both the average and the maximum over 100 runs  (* = only 40 runs) for points
randomly chosen in the unit ball (indicated by ‘OC’) and in the unit cube (indicated by
‘O’). The MINIBALL procedure reaches its limits in 5 dimensions, while MTFBALL allows to
compute smallest enclosing balls for 5000 points in 10 dimension. Another aspect we want
to point out is the high variance of MINIBALL compared to MTFBALL which we observed in



9

## Page 10

Smallest enclosing ball for n points in d dimensions —
Fa Puc ocev |  n PORBREERLE [Qnrvents [emacs [Crna
a               5000 [Tos [26 fay 87] 7s 35] 80

pio]          5000 [=a    | =axe7 [89 |  Te]  sao [err[TO]            6.resot   (5000 | =]    80] 87 =F]  |   4 |

Smallest enclosing ellipse for n points in the plane —

ja  mara  ra ea ar


Table  1:  Number of containment queries for one-permutation-version  (MINIBALL and
MINIELL) and move-to-front-version (MTFBALL and MTFELL).


our experiments.
Although little attempts have been made to tune the performance of the program, we
provide in Table 2 the average runtime on a personal computer (80386, 20MHz).   It  is
interesting to observe the ‘sublinear’ behaviour of the runtime for ellipses, which can be
explained by the fact that much of the time is spent for the basic case, which grows only
polylogarithmically in n, as we have shown. For example, for MIFELL, the average number
of executions of the basic case is 514, 725, and 816 for n = 1000, 5000, and 10000 random
points, respectively, in the unit disk. For MINIELL the corresponding numbers are 11700,
37000, and 50000, respectively.


4  Discussion


We have described algorithms for the computation of smallest enclosing balls and ellipsoids:
a simple algorithm with provably linear running time, and a heuristic which appears to run
fast in practice. The move-to-front heuristic has been developed in an interplay between
analyzing several features of the original algorithm on the one hand, and phenomena
observed in experiments on the other hand.
Clarkson’s algorithm for Linear Programming, [Cla], can also be turned in an algorithm
for computing smallest enclosing balls and ellipsoids, and the dependence of the constant




10

## Page 11

Smallest enclosing ball for 5000 points
in d dimensions — average runtime
a  Smnirsact    | Onreeatt    [ onwtear, | or@aL

sop  20min[min

Smallest enclosing ellipses for n points
in the plane — average runtime



7000

5000

10000


Table 2: Average runtime on a PC (80386, 20 MHz).


in the dimension is better than the one for Seidel’s method we have used here; however,
it is not as simple.  Nevertheless,  it would be interesting to compare implementations of
several methods including Clarkson’s or the ones described in [D6F], and we plan to pursue
this line in the future.

An interesting open problem is the analysis of the move-to-front heuristic. There are
first steps in this direction in [SW], where we show that a variant closely related to move-
to-front has expected running time O(52°n), with   6 = d+1  for balls; actually, this yields
a new ‘combinatorial bound’ also for Linear Programming for certain values of d and n.
In addition, the paper offers also a formal framework for the class of problems which can
be solved by these methods.


Acknowledgements.  The author thanks Raimund Seidel for several discussions on the
subject.  Special thanks also to Bernd Gartner for implementing the algorithms, and for
accepting my ongoing requests for new variants of the algorithm and new test data.


## References

[Bar]     V. Barnett, The ordering of multivariate data,  J. Roy.  Statist. Soc.  Ser. A 139 (176)
318-354

[Beh]      F. Behrend, Uber die kleinste umbeschriebene und die gréfte einbeschriebene Ellipse
eines konvexen Bereiches, Math. Ann. 115 (1938) 379-411

[Cla]     K. L. Clarkson, Las Vegas algorithms for linear and integer programming when the
dimension is small, manuscript (1989)

[DLL]     L. Danzer, D. Laugwitz and H. Lenz, Uber das Léwnersche Ellipsoid und sein Analogon
unter den einem Eikérper eingeschriebenen Ellipsoiden, Arch. Math. 8 (1957) 214-219





11

## Page 12

[DyF]    M. E. Dyer and A. M. Frieze, A randomized algorithm for fixed-dimensional linear pro-
gramming, manuscript (1987)

[D6F]      J. Dérflinger and W. Forst, Approximation durch Kreise: Verfahren zur Berechnung der
Hiillkugel, manuscript (1991)

[Joh]      F. John, Extremum problems with inequalities as subsidiary conditions,  in Courant
Anniversary Volume (1948) 187-204, New York

[Juhl]      F. Juhnke, Léwner ellipsoids via semiinfinite optimization and (quasi-) convexity theory,
Technische Universitat Magdeburg, Sektion Mathematik, Report 4/90 (1990)

[Jun]     H. Jung, Uber die kleinste Kugel, die eine raumliche Figur einschlieBt,  J. Reine Angew.
Math. 123 (1901) 241-257

[Lei]     K. Leichtweif, Uber die affine Exzentrizitat konvexer Kérper, Arch. Math. 10 (1959)
187-199

[Meg]     N. Megiddo, Linear-time algorithms for linear programming in JR? and related problems,
SIAM J. Comput. 12 (1983) 759-776

[Pos]    M. J. Post, Minimum spanning ellipsoids, in “Proc. 16th Annual ACM Symposium on
Theory of Computing” (1984) 108-116

[Seil]     R. Seidel, Linear programming and convex hulls made easy, in “Proc. 6th Annual ACM
Symposium on Computational Geometry” (1990) 211-215

[Sei2]     R. Seidel, Backwards analysis of randomized algorithms, manuscript (1991)

[ST]      B. W. Silverman and D. M. Titterington, Minimum covering ellipses, STAM J. Sci. Stat.
Comput. 1 (1980) 401 — 409

[SW]    M. Sharir and E. Welzl,  A new combinatorial bound for linear programming and related
problems, in preparation (1991)

[Sky]       S. Skyum, A simple algorithm for computing the smallest  circle, Aarhus University,
Report DAIMI PB-314

[Tit]      D. M. Titterington, Estimation of correlation coefficients by ellipsoidal trimming, Appl.
Statist. 27 (1978) 227-234





12
