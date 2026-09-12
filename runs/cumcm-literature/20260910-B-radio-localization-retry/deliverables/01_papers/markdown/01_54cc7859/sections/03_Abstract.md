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
