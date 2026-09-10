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
