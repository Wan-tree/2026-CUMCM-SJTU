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
