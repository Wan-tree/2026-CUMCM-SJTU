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
