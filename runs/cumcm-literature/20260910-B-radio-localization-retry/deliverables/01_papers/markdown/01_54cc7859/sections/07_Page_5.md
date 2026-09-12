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
