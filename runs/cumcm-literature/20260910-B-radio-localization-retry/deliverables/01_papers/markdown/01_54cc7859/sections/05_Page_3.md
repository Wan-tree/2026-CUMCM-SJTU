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
