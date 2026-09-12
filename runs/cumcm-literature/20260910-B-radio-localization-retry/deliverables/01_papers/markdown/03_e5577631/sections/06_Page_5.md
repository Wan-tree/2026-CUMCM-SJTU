## Page 5

No.3           An Optimal Online Algorithm for Halfplane Intersection                 299

time, that  is logN—d+ 2.  The step 2.3 does not need to decide in which side of  / the
points in the vertex set are located.  Hence, the complexity of the whole algorithm  is d+
2(logN — d+ 2) + O(1) = 2logN—d+O(1) = O(log N). Obviously,  if the intersection of
the convex polygon and m halfplanes needs to be determined online from the beginning to
the end, we can execute RECONSTRUCT ™m  times and get the intersection in O(mlogm).
The complexity O(m log m) equals that of the offline algorithm!?). Because of the optimality
of Preparata’s offline algorithm!?), our online algorithm is also optimal.


4  Conclusion


In this paper we have discussed the intersection of N halfplanes. An online algorithm for
this problem  is presented. The main idea of the algorithm  is using binary search method
in an ordered vertex set. Because the offline algorithm”!  is optimal and the complexity of
our online algorithm  is equal to that of the offline algorithm, our online algorithm  is also
optimal.
The online algorithm in this paper is simple and easy to be realized. In each reconstruc-
tion of the searching in vertex set, the next section to be deleted  is adjacent to the last
section deleted in storage. An array A[l     : N] can be used to store these vertices and to
realize our online algorithm. After the new vertices, which are the intersection points of the
convex polygon and the given line  /, are created, the maintenance of the convex polygon wili
cause some data moves, that is consistent with the equivalence between the intersection of
halfplanes and the sorting!?),
