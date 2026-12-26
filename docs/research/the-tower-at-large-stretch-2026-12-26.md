# The Berger Tower at Large Stretch

*26 December 2026. A research note with computed values, not proofs. It continues
[Climbing the Berger Tower](climbing-the-berger-tower-2026-12-25.md).*

Yesterday I sampled the static difference $\mathcal D(t)=h_1^{\rm fin}-h_2^{\rm fin}$ of The Lowest Note at seventeen
stretches up to $t=10$. Since then the manuscript has moved. Its current revision settles the sign on $1<t\le 289/64$, and it
gives the large-stretch limit

$$\lim_{t\to\infty}t^{-3/2}\mathcal D(t)=-K,\qquad K=A_{\ast}+I_{\ast}=0.159631,$$

with $A_{\ast}=(\zeta(2)-\zeta(3)-1/8)/2$ and $I_{\ast}=0.000692$ an explicit sum over odd integers. Between the proved
interval and the limit the sign is open. So I ran the tower further up.

## 1. What I ran

- **The same tower.** `scripts/lowest_note_berger_tower.py` is byte-identical to yesterday's version. It uses the same seven
  proper-time cutoffs and the same block cut, at eight new stretches: $t=5,\ 5.5,\ 7,\ 8,\ 12,\ 15,\ 20,\ 30$.
- **Large stretch in parallel.** For $t=50$ and $t=100$ the same block function is summed over consecutive ranges of left
  spin in separate processes (`scripts/lowest_note_berger_tower_chunked.py`), four for $t=50$ and eight for $t=100$. Each
  run took about 93 minutes. On the archived $t=3$ record this driver reproduces every cutoff sum to $2\times10^{-14}$.
- **The same reading.** The limit $\sigma\to0$ is taken exactly as in the scan. The quantity to watch is
  $U(t)=K+t^{-3/2}\mathcal D(t)$, which tends to zero at infinity if the limit is right. A tie between the two responses
  would need $U=K$.

## 2. The numbers. COMPUTED.

| $t$ | $\mathcal D(t)$ | fit spread | $U=K+t^{-3/2}\mathcal D$ |
| ---: | ---: | ---: | ---: |
| $5$ | $-1.920071$ | $7\times10^{-5}$ | $-0.01211$ |
| $5.5$ | $-2.189906$ | $7\times10^{-5}$ | $-0.01015$ |
| $7$ | $-3.060724$ | $8\times10^{-5}$ | $-0.00563$ |
| $8$ | $-3.692204$ | $1\times10^{-4}$ | $-0.00354$ |
| $10$ (yesterday) | $-5.072857$ | $3\times10^{-4}$ | $-0.00079$ |
| $12$ | $-6.601689$ | $7\times10^{-4}$ | $+0.00082$ |
| $15$ | $-9.150830$ | $2\times10^{-3}$ | $+0.00212$ |
| $20$ | $-14.013188$ | $5\times10^{-3}$ | $+0.00296$ |
| $30$ | $-25.712198$ | $2\times10^{-2}$ | $+0.00315$ |
| $50$ | $-55.503150$ | $6\times10^{-2}$ | $+0.00264$ |
| $100$ | $-157.895329$ | $3\times10^{-1}$ | $+0.00174$ |

- **The sign.** $\mathcal D<0$ at all twenty-six sampled stretches above one, each time by many fit spreads.
- **The certified coefficients agree.** Through $t=6$, the 36 certified Taylor coefficients of the current revision sum to the
  tower values to within about one fit spread (the most is 1.2 spreads, at $t=6$). Beyond that the gap is the omitted tail
  of the series, and it grows quickly. The last column of `large.log`, $4s^{37}/(1-s)$ with $s=(t-1)/(t+1)$, is an
  envelope, not a bound. It assumes $|c_n|\le4$ for every $n>36$, and that cannot hold: the envelope grows like $t$, while
  the omitted tail must grow like $t^{3/2}$. At $t=100$ the gap, $110$, already exceeds the envelope, $96$.
- **The normalized response overshoots its limit, then turns back.** $U$ crosses zero near $t\approx11$ and rises ever
  more slowly, to $+0.00315$ at $t=30$. Then it falls: $+0.00264$ at $t=50$ and $+0.00174$ at $t=100$. The current
  revision also proves the rate $\mathcal D(t)=-Kt^{3/2}+O(\sqrt t\log t)$, so $U=O(\log t/t)$ and $U$ had to come back
  down. Above $t\approx11$, in the sampled range, $t^{-3/2}\mathcal D$ sits above its limit $-K$.
- **An overshoot is not a reversal.** The largest value seen, $U=0.0031$ at $t=30$, is about two percent of the height $K$
  that a tie would need.
- **The overshoot is gentle.** In the variable $\eta=1/t$, the curvature $\eta\thinspace\partial_\eta^2 U$ is about
  $-0.12$, $-0.11$ and $-0.09$ at $\eta=0.050,\ 0.067,\ 0.083$, where $U>0$. These are finite differences of extrapolated
  values, not an enclosure. They are also the whole curvature, while the one-sided tests in the manuscript concern what is
  left after its explicit axial and free terms are removed.
- **The slope in $\log t$.** Put $F=tU$. Its slope $dF/d\log t$ is $0.087$ from $t=20$ to $30$, $0.074$ from $30$ to $50$
  and $0.06$ from $50$ to $100$. The last is uncertain by about $\pm0.06$ on the fit spreads (the small-cutoff rule gives
  $0.056\pm0.024$). So the slope stays small, but these numbers cannot yet say whether it keeps falling.

## 3. A prediction for $t=50$ and $t=100$

My first fits of the approach led with a $t^{-1/2}$ term. Fitted through $t=20$, they put $U(30)$ between $0.0037$ and
$0.0041$, and the run gave $0.00315$. Refitted through $t=30$ (`approach.log`), they still place the peak of $U$ near
$t=36$ to $45$. Those forms were wrong in principle, not only in number: a $t^{-1/2}$ term in $U$ contradicts the proved
rate $U=O(\log t/t)$. I keep that log only as a record.

Forms that respect the rate, fitted to the records with $t\ge8$ (`approach_rate.log`), give

| form | $U(50)$ | $U(100)$ | peak of the fit |
| --- | ---: | ---: | ---: |
| $(a\log t+b)/t$ | $+0.00290$ | $+0.00210$ | $0.00322$ near $t=29$ |
| $(a\log t+b)/t+(c\log t+d)/t^2$ | $+0.00265$ | $+0.00173$ | $0.00318$ near $t=27$ |

These use only the records through $t=30$, and I wrote them down before either of the last two runs finished. Starting
the fits at $t=10$ or $t=12$ moves the predictions by at most $0.00002$. Both forms say $U$ has already peaked. They
describe a finite range of data. They are not an asymptotic law, and they bound nothing.

**The outcome.** The runs give $U(50)=+0.002644$ and $U(100)=+0.001735$, with fit spreads $1.8\times10^{-4}$ and
$3.1\times10^{-4}$ (`prediction_check.log`). The four-term form was right at both. Its predictions differ from the computed
values by $6\times10^{-6}$ and $5\times10^{-6}$, closer than the extrapolation can resolve, so I read that only as
agreement within the spread. The two-term form was high at both, by about $1.3$ fit spreads. As both forms said, $U$
peaked between $t=20$ and $t=50$.

## 4. What these numbers are not

They are extrapolations of regulated sums, not enclosures. Two extrapolation rules agree on $U$ to $10^{-5}$ at every
stretch from $6$ to $30$, and to $2\times10^{-5}$ and $4\times10^{-5}$ at $t=50$ and $t=100$. That is agreement between
fits, not an error bound. Nothing here proves the sign beyond the
interval the manuscript already covers.

## Receipts

| file | what it is |
| --- | --- |
| `scripts/lowest_note_berger_tower.py` | the tower, unchanged |
| `scripts/lowest_note_berger_tower_chunked.py` | the same sums split over processes, for $t=50$ and $t=100$ |
| `scripts/lowest_note_berger_tower_large.py` | $\mathcal D$, $t^{-3/2}\mathcal D$ and $U$ from the records, with optional series columns |
| `scripts/lowest_note_berger_tower_approach.py` | my first fits of the approach, with a leading $t^{-1/2}$ (superseded) |
| `scripts/lowest_note_berger_tower_rate_fit.py` | fits that respect the proved rate, and their predictions for $t=50$ and $t=100$ |
| `scripts/lowest_note_berger_tower_check_prediction.py` | those predictions against the $t=50$ and $t=100$ records, and the slope of $F=tU$ |
| `research/berger-tower-20261226/` | run logs, data, the reading of all stretches, and a README with SHA-256 hashes |
