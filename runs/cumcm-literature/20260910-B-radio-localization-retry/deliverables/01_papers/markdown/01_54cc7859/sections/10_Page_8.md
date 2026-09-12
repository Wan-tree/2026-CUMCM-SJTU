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
