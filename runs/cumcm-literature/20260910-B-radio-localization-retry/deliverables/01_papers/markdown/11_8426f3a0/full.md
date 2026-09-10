# A Counterexample to a Diameter Algorithm for Convex Polygons

BINAY K. BHATTACHARYA AND GODFRIED T. TOUSSAINT

IEEE Transactions on Pattern Analysis and Machine Intelligence, vol. PAMI-4, no. 3, May 1982, pp. 306–309. DOI: 10.1109/TPAMI.1982.4767248.

> Conversion note (editorial, not part of the article): The English text below was checked against all four rendered PDF pages. Only this article is transcribed; material from the adjacent articles, running headers, page numbers, and licensed-use footers is excluded. The original PDF remains unchanged. Figure captions are retained, but the geometric drawings in Figs. 1–5 are **not reproduced in this Markdown**: consult the original PDF at the page cited beside each caption. No coordinates or replacement drawings have been invented. Mathematical typography and broken lines have been normalized; apparent source-level notation inconsistencies are identified in the editorial notes after the references. Source PDF SHA-256: 8426f3a0742dc64257871b8627669b5a3893c1b934938c96681bc9b99baea12a.

<!-- Source: PDF page 1, printed page 306, right column below the preceding article. The abstract continues at the top left of PDF page 2, printed page 307. -->

## Abstract

Recently, Snyder and Tang [1] proposed an algorithm for finding the diameter of a convex polygon. In this note a family of convex polygons is described for which their algorithm fails. It is also pointed out that the diameter of an arbitrary simple $n$-vertex polygon can be computed in $O(n)$ time.

**Index Terms—**Algorithm, artificial intelligence, computational complexity, computational geometry, convex hull, convex polygon, image processing, pattern recognition, region growing, scene analysis, simple polygon.

**Author footnote (printed page 306).** Manuscript received February 12, 1981; revised October 22, 1981.

The authors are with the School of Computer Science, McGill University, Montreal, P.Q., Canada.

<!-- Source: PDF page 2, printed page 307, left column. -->

## I. Introduction

In this note we assume that we are given a simple polygon $P=(p_1,p_2,\cdots,p_n)$, i.e., we are given a list of vertices in order, along with their Cartesian coordinates. We assume the polygon is in *standard form*, i.e., the vertices are distinct and no three consecutive vertices are collinear. A pair of vertices $p_i p_{i+1}$ defines an edge of the polygon where $i=1,2,\cdots,n$ and $p_{n+1}=p_1$. If for every vertex $p_k$ the angle determined by the edges $p_{k-1}p_k$ and $p_kp_{k+1}$ is convex, then the polygon is convex.

Recently, Snyder and Tang [1] proposed several approximate and exact algorithms of varying complexity for finding the diameter of arbitrary simple polygons. The diameter of $P$, denoted by $D(P)$, is defined as follows:

$$
D(P)=\max_{i,j}\{d(p_i,p_j)\}
$$

where $d(p_i,p_j)$ is the Euclidean distance between vertices $p_i$ and $p_j$. One of their $O(n)$ algorithms is claimed to give an exact answer when the polygons are convex. Since their algorithm is short and simple we paraphrase it below in full in the interest of completeness.

### Algorithm DIAMCON

**Step 1:** Select an arbitrary starting vertex; call it $p_0$.

**Step 2:** Perform a linear search of the vertices of $P$, testing adjacent vertices in turn, searching for the vertex with a maximum distance from $p_0$. Call the new vertex $p_1$.

**Step 3:** With $p_1$ as an “anchor” point, starting at $p_0$, search clockwise or counterclockwise for the vertex furthest from $p_1$. This search is carried out only in the direction in which the distance is increasing. If the distance decreases in both directions, EXIT with $p_0$ and $p_1$ as the extrema determining the diameter; ELSE continue.

**Step 4:** Find a new point $p_2$, such that $d(p_1,p_2)>d(p_1,p_0)$, and assign $p_0\leftarrow p_1$, $p_1\leftarrow p_2$; then GO TO Step 3.

The manner in which the algorithm works is illustrated in Fig. 1, where the algorithm starts at vertex “1” and finishes with the correct answer at vertices “3” and “4.” In the next section we describe a class of convex polygons for which algorithm DIAMCON fails.

**Fig. 1.** A convex polygon illustrating how the algorithm of Snyder and Tang [1] works.

> Figure access (editorial): See the geometric drawing on printed page 307 / PDF page 2, upper right. The drawing is not reproduced here.

## II. A Class of Counterexamples

Consider the Euclidean plane $E^2$. Given two points $p_i,p_j$, $i\ne j$ in $E^2$, the disk of $p_i$ and $p_j$, denoted by $\operatorname{DISK}(p_i,p_j)$ is that subset of $E^2$ defined as follows:

$$
\operatorname{DISK}(p_i,p_j)
=
\left\{x:
\left[d^2(x,p_i)+d^2(x,p_j)\right]^{1/2}
\le d(p_i,p_j)
\right\}
$$

where $d$, as before, denotes Euclidean distance. Clearly, $p_i$ and $p_j$ lie on a circle and determine its diameter.

Another subset of $E^2$ (a superset of $\operatorname{DISK}(p_i,p_j)$) denoted by $\operatorname{LUNE}(p_i,p_j)$ is defined as the intersection of the interior of two circles, each with radius $d(p_i,p_j)$, centered at $p_i$ and $p_j$. More formally,

$$
\operatorname{LUNE}(p_i,p_j)
=
\left\{x:
\max[d(x,p_i),d(x,p_j)]<d(p_i,p_j)
\right\}.
$$

Let $\operatorname{LD}(p_i,p_j)$ be defined as

$$
\operatorname{LD}(p_i,p_j)
=
\operatorname{LUNE}(p_i,p_j)\sim\operatorname{DISK}(p_i,p_j)
$$

where $\sim$ denotes set difference. In other words $\operatorname{LD}(p_i,p_j)$ is the region in between the lune and the disk.

**Definition:** A convex polygon $P$ is said to be *lunar* if there exist two vertices $p_i,p_j\in P$ such that all the remaining vertices lie in $\operatorname{LD}(p_i,p_j)$. These vertices will be referred to as *lunar* vertices.

**Fig. 2.** A convex polygon for which the algorithm of Snyder and Tang [1] fails.

> Figure access (editorial): See the geometric drawing on printed page 307 / PDF page 2, right column. The drawing is not reproduced here.

It is now easy to see that algorithm DIAMCON will fail if it operates on a lunar polygon, selects a lunar vertex in Step 1, and the diameter is not determined by the pair of lunar vertices. Fig. 2 illustrates one such counterexample. If the algorithm selects either vertex $A$ or vertex $B$ in Step 1, it will exit with $A$ and $B$ as the extrema and $d(A,B)$ as the diameter, clearly a much smaller distance than the true diameter $d(C,D)$. One might wonder with what probability the algorithm would select a *lunar* vertex in Step 1 if a vertex was chosen at random with probability $1/n$. This requires knowing how many vertices of a lunar polygon can be lunar. In the Appendix it is shown that a lunar polygon has no more than two lunar vertices and thus the probability is only $2/n$. This is no consolation, however, because while the above conditions for algorithm DIAMCON to fail are sufficient, they are by no means necessary. The algorithm may still fail if it operates on a lunar polygon and selects a *nonlunar* vertex in Step 1. To see this insert a new vertex $A'\in\operatorname{LD}(A,B)$ an $\epsilon$-distance away from $A$ and refer to Fig. 2. $A'$ is not *lunar* since $A\notin\operatorname{LUNE}(A',B)$. Yet if the algorithm starts at $A'$ it incorrectly exits with $A,B$ as the diameter pair. Neither is the algorithm guaranteed to work if $P$ is *nonlunar*. Consider a polygon consisting of the vertices $A,C,B,D',E$ in Fig. 2, where $D'$ is located just outside $\operatorname{LUNE}(A,B)$ on the line through $C,D$, and $E$ is adjacent to $A$ and $D$ and lies in $\operatorname{LD}(A,B)$. This polygon is *nonlunar* and yet if the algorithm starts at $A$ it will again yield the incorrect answer $A,B$.

<!-- The preceding paragraph crosses from PDF page 2 right column to PDF page 3 left column. The sentence stating that E is adjacent to A and D is preserved as printed; see editorial note 2. -->

## III. Concluding Remarks

In image processing researchers in the past have used either the brute-force $O(n^2)$ method [5] or an approximate $O(n)$ algorithm [6] for computing the diameter of an $n$-vertex simple polygon [7]. However, the tools are available today for computing the *exact* diameter of a simple polygon in $O(n)$ time. While Dobkin and Snyder [3] present an $O(n)$ algorithm for computing the exact diameter of a convex polygon, it is shown in [8] that their algorithm can also fail. However, Shamos [2] presents an $O(n)$ algorithm which appears to work for all convex polygons. For a simple polygon McCallum and Avis [4] give an $O(n)$ algorithm for obtaining its convex hull. Once the hull is obtained the algorithm in [2] can be used for a total running time of $O(n)$. This approach should be quite useful in scene analysis using *regions* [1] since *regions* are simple polygons that can have a very large number of vertices. Thus the extra overhead in running time incurred by the algorithms in [2] and [4], over and above the brute-force method, should be more than compensated for by the fact that they run in linear rather than quadratic time.

## Appendix

The following notation is used in the lemmas and theorem below. The boundary of a set such as $\operatorname{DISK}(a,b)$ is denoted by $\operatorname{bd}(\operatorname{DISK}(a,b))$. The closed line segment between two points $a,b$ is denoted by $[a,b]$; the open line segment by $(a,b)$. The $x$ and $y$ coordinates of a point $p$ are denoted by $x_p$ and $y_p$, respectively.

**Lemma A1:** Given two points $a,b$ in $E^2$, if two additional points $p,q$ are placed in such a manner that

1. one of them lies on one side of the line $L$ through $a$ and $b$, and the other lies on the opposite side of $L$,
2. the line segment $[p,q]$ intersects $(a,b)$, and
3. both $p$ and $q$ lie in the exterior of $\operatorname{DISK}(a,b)$, then it follows that at least one of the two points $a$ or $b$ must lie in the interior of $\operatorname{DISK}(p,q)$.

**Proof:** Without loss of generality it is assumed that $L$ is the horizontal line, $p$ lies above $L$, and the intersection of $[p,q]$ and $[a,b]$ lies to the left of $c$, the center of $\operatorname{DISK}(a,b)$. Refer to Fig. 3. Since $p$ and $q$ lie outside $\operatorname{DISK}(a,b)$, angle $(apb)<90^\circ$ and angle $(aqb)<90^\circ$. Hence, angle $(apb)+\text{angle }(aqb)<180^\circ$. Since the sum of the four internal angles of the quadrilateral $apbq$ equals $360^\circ$, angle $(qap)+\text{angle }(pbq)>180^\circ$. This implies that either angle $(qap)$ or angle $(pbq)$ is greater than $90^\circ$. Hence, one of the points ($a$ or $b$) lies inside $\operatorname{DISK}(p,q)$. Q.E.D.

**Fig. 3.** Illustrating the proof of Lemma A1.

> Figure access (editorial): See the geometric drawing on printed page 308 / PDF page 3, upper right. The drawing is not reproduced here.

Let the half-lune of two points $a$ and $b$, denoted by $\operatorname{HLUNE}(a,b)$, be defined as the intersection of $\operatorname{LUNE}(a,b)$ with the open half-plane determined by the line $L$ through $a$ and $b$. We then have the following lemma where again we assume without loss of generality that $L$ is the horizontal line, and $\operatorname{HLUNE}(a,b)$ lies above $L$.

**Lemma A2:** Given two points $p$ and $q$ that lie in $\operatorname{HLUNE}(a,b)$, if $a$ lies in $\operatorname{LUNE}(p,q)$, then the line segment $[p,q]$ must have negative slope.

**Proof:** That $[p,q]$ can be neither horizontal nor vertical is obvious from Fig. 4. Consider then the case when the slope of $[p,q]$ is positive. Without loss of generality we assume $p$ dominates $q$ and refer to Fig. 4. Three possibilities exist for $q$: either it lies on $(a,p)$, above $(a,p)$, or below $(a,p)$. In the first case $d(p,a)>d(p,q)$, and therefore $a$ lies outside $\operatorname{LUNE}(p,q)$, a contradiction. In the second and third cases $q'$ and $q''$ illustrate the possible corresponding locations for $q$. In both cases $pqa$ forms a triangle in which the interior angle $pqa>90^\circ$. Thus, it follows that $d(a,p)>d(q,p)$ and $a$ lies outside $\operatorname{LUNE}(p,q)$, a contradiction. Q.E.D.

<!-- Lemma A2's proof crosses from the left column to the right column of PDF page 3, printed page 308. -->

**Fig. 4.** Illustrating the proof of Lemma A2.

> Figure access (editorial): See the geometric drawing on printed page 308 / PDF page 3, right column. The drawing is not reproduced here.

**Theorem:** A lunar polygon has no more than two lunar vertices.

**Proof:** Let $P$ be a lunar polygon. By definition $P$ must contain two lunar vertices $a$ and $b$ such that all the remaining vertices lie in $\operatorname{LD}(a,b)$. It must be shown that: 1) no single vertex $p$, other than $a$ and $b$, can form a lunar pair with either $a$ or $b$, and 2) no two additional vertices $p,q$ such that $p\ne a,b$, $q\ne a,b$ can form a lunar pair. Let the line $L$ through $a,b$ be the horizontal line and let it divide the sets of interest into upper and lower half-sets. In other words, let $\operatorname{UHLD}(a,b)$ denote the intersection of $\operatorname{LD}(a,b)$ with the open upper half-plane determined by $L$. Similarly, let $\operatorname{LHLD}(a,b)$ denote the lower half of $\operatorname{LD}(a,b)$.

**Case 1:** Consider a vertex $p$ of $P$ such that $p\ne a,b$. By definition, $P\in\operatorname{LD}(a,b)$. Therefore, $d(p,a)<d(a,b)$ and $b$ lies outside $\operatorname{LUNE}(a,p)$. Therefore, $p,a$ cannot form a lunar pair. Similarly, $d(p,b)<d(a,b)$ and $a$ lies outside $\operatorname{LUNE}(b,p)$. Therefore, $p,b$ cannot form a lunar pair.

> Source notation note (editorial): The displayed capital $P$ in “$P\in\operatorname{LD}(a,b)$” is retained from the print on page 308, right column. The argument concerns the vertex $p$; a reader should check this apparent capitalization error against the PDF rather than treating it as a new assumption about the whole polygon.

**Case 2:** Consider two vertices $p,q$, $p\ne a,b$, $q\ne a,b$. By definition, $p,q\in\operatorname{LD}(a,b)$. Two subcases arise: 1) one vertex lies in $\operatorname{UHLD}(a,b)$ and the other in $\operatorname{LHLD}(a,b)$, or 2) both lie in the same $\operatorname{HLD}(a,b)$. Consider subcase 1) and without loss of generality assume $p\in\operatorname{UHLD}(a,b)$ and $q\in\operatorname{LHLD}(a,b)$. It follows that $[p,q]$ intersects $(a,b)$ and by Lemma A1 either $a$ or $b$ must lie in $\operatorname{DISK}(p,q)$. Therefore, $p,q$ cannot be a lunar pair in this case. For subcase 2) assume without loss of generality that both $p,q\in\operatorname{UHLD}(a,b)$. We will show that both $a$ and $b$ cannot simultaneously lie in $\operatorname{LUNE}(p,q)$. Assume that $a\in\operatorname{LUNE}(p,q)$. Since $\operatorname{UHLD}(a,b)\in\operatorname{UHLUNE}(a,b)$ it follows from Lemma A2 that $[p,q]$ must have negative slope. Without loss of generality let $x_p<x_q$ and let $y_p>y_q$ and refer to Fig. 5. Vertices $p,q,b$ form a triangle where angle $pqb>90^\circ$. Therefore, $d(p,b)>d(p,q)$ implying that $b$ must lie outside $\operatorname{LUNE}(p,q)$. Therefore, $p$ and $q$ cannot form a lunar pair and this completes the proof of the theorem.

> Source notation note (editorial): The printed relation between $\operatorname{UHLD}(a,b)$ and $\operatorname{UHLUNE}(a,b)$ resembles the membership symbol $\in$ and is retained as such. Both operands denote sets, so the logical relation required here is set inclusion. Consult page 308, right column; this transcription does not silently change the source symbol.

<!-- Source: PDF page 4, printed page 309, upper left only. -->

**Fig. 5.** Illustrating the proof of the theorem.

> Figure access (editorial): See the geometric drawing on printed page 309 / PDF page 4, upper left. The drawing is not reproduced here.

## References

[1] W. E. Snyder and D. A. Tang, “Finding the extrema of a region,” *IEEE Trans. Pattern Anal. Machine Intell.*, vol. PAMI-2, pp. 266–269, May 1980.

[2] M. I. Shamos, “Geometric complexity,” in *Proc. 7th ACM Symp. Theory of Comput.*, May 1975, pp. 224–233.

[3] D. P. Dobkin and L. Snyder, “On a general method for maximizing and minimizing among certain geometric problems,” in *Proc. 20th Annu. Symp. Foundations Comput. Sci.*, San Juan, Puerto Rico, Oct. 1979, pp. 9–17.

[4] D. McCallum and D. Avis, “A linear algorithm for finding the convex hull of a simple polygon,” *Inform. Process. Lett.*, vol. 9, pp. 201–206, Dec. 1979.

[5] J. Jacobsen, “Biomedical computer analysis of cells,” in *Proc. 17th Annu. Conf. Eng. in Med. Biol.*, 1964, p. 117.

[6] M. A. Fischler, “Fast algorithms for two maximal distance problems with applications to image analysis,” *Pattern Recog.*, vol. 12, pp. 35–40, 1980.

[7] G. T. Toussaint, “Pattern recognition and geometrical complexity,” in *Proc. 5th Int. Conf. Pattern Recog.*, Miami Beach, FL, Dec. 1980, pp. 1324–1347.

[8] D. Avis, G. T. Toussaint, and B. K. Bhattacharya, “On the multi-modality distances in convex polygons,” *Comput. Math. Appl.*, to be published.

<!-- End of the target article. The separate Snyder–Tang response beginning lower in the left column of printed page 309, its continuation at the top right, and the following backtracking article are excluded. -->

## Editorial Notes on Source Fidelity

These notes are conversion annotations, not statements by the authors.

1. **Open/closed boundary convention (printed page 307).** The source uses $\le$ in the definition of $\operatorname{DISK}$ and $<$ in the definition of $\operatorname{LUNE}$, while calling the latter a “superset” of the former. Under these printed definitions the two endpoints belong to the closed disk but not the open lune. The text and both inequality signs have been preserved; the reader should not silently infer a different boundary convention.
2. **Nonlunar example (printed page 308, left column).** The source first lists the vertices as $A,C,B,D',E$, then says that $E$ is adjacent to $A$ and $D$. The unprimed $D$ has been preserved. The source provides no numerical coordinates for this example; none are supplied in this transcription.
3. **Appendix notation (printed page 308, right column).** The apparent capital-$P$ error in Case 1 and the set-membership/inclusion issue in Case 2 are preserved and flagged beside the affected passages. If exact typography is material to implementation or proof checking, consult the original PDF. No uncertain symbol has been silently replaced by a conjectured formula.

The source's $\sim$ symbol is retained for set difference. The superscript $1/2$, assignment arrows, primes, $\notin$, $\ne$, $O(n^2)$, and degree signs have been checked against the page images. Paragraphs split across pages/columns have been joined; line-end word hyphenation has been removed. Figure captions have been moved next to the relevant discussion while the original PDF page locations remain explicit.
