Acharyya's type B complement conjecture: a counterexample and a bijection for the distribution
Haobo Ma and Wenlin Zhang, 19 December 2026. CC BY 4.0.

Run tectonic note.tex with Tectonic 0.17.0 or pdflatex note.tex twice.
The bibliography is included. The PDF uses SOURCE_DATE_EPOCH=1797638400.

Theorem 1 is formalized in AcharyyaConjectureTwentyRefutation.result
https://github.com/the-omega-institute/trureturing/blob/54f8703855aabc3811eabb5784e8038e28572aa8/D5/S3/Combinatorics/QStirling/AcharyyaConjectureTwentyRefutation.lean#L124
The remaining results have written proofs in note.tex.

Run python3 check.py with Python 3.10 or later and compare with check.out.
The program enumerates signed labels in order of first appearance. For
0 <= k <= n <= 6 it compares the standard partitions with the digit
construction, verifies the counted pairs and failure ranges, and compares
distributions by reflected openers, zero positions and exponent. For
0 <= k <= n <= 5 it independently permutes and orients the pairs and
compares the left-opener polynomials by opener set and order.
