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
