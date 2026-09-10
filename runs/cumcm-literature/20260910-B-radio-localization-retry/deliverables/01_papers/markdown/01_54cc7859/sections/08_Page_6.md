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
