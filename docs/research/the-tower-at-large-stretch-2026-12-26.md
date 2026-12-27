# The Berger Tower at Large Stretch

*26 December 2026. A research note with computed values, not proofs. It continues
[Climbing the Berger Tower](climbing-the-berger-tower-2026-12-25.md).*

Yesterday I sampled the static difference $\mathcal D(t)=h_1^{\rm fin}-h_2^{\rm fin}$ of The Lowest Note at seventeen
stretches up to $t=10$. Since then the manuscript has moved. Its current revision settles the sign on $1<t\le 289/64$, and it
gives the large-stretch limit

$$\lim_{t\to\infty}t^{-3/2}\mathcal D(t)=-K,\qquad K=A_{\ast}+I_{\ast}=0.159631,$$

with $A_{\ast}=(\zeta(2)-\zeta(3)-1/8)/2$ and $I_{\ast}=0.000692$ an explicit sum over odd integers. Between the proved
interval and the limit the sign is open. So I ran the tower further up.

**In short.** The sign holds at every stretch I sampled, twenty-eight of them, out to $t=500$. A faster version of the
same sums lets me take the cutoffs much deeper, and it reads each value to about a millionth. The response overshoots
its limit by about two percent of what a tie would need, then turns back toward it, as the proved rate allows. The same
records say that the remaining step of the proof has a great deal of room. The partial sums it has to control sit far
inside every sufficient condition, and the tightest point is the first coefficient that is not yet certified.

## 1. What I ran

- **The same tower.** `scripts/lowest_note_berger_tower.py` is byte-identical to yesterday's version. It uses the same seven
  proper-time cutoffs and the same block cut, at eight new stretches: $t=5,\ 5.5,\ 7,\ 8,\ 12,\ 15,\ 20,\ 30$.
- **Large stretch in parallel.** For $t=50$ and $t=100$ the same block function is summed over consecutive ranges of left
  spin in separate processes (`scripts/lowest_note_berger_tower_chunked.py`), four for $t=50$ and eight for $t=100$. Each
  run took about 93 minutes. On the archived $t=3$ record this driver reproduces every cutoff sum to $2\times10^{-14}$.
- **A faster, deeper pass.** `scripts/lowest_note_berger_tower_fast.py` evaluates the same block formula for all sectors of
  a block at once. Block by block it agrees with the original to $10^{-12}$ or better for $t\ge3$. Near $t=1$ it agrees
  to $2\times10^{-11}$, where nearly equal frequencies cost both codes a few digits. Its standard records reproduce the
  archived ones to $10^{-12}$ (`fast_check.log`). It is about 190 times faster, so I added four more octaves of cutoffs,
  down to $\sigma=10^{-2}/2^{10}$, and moved the block cut with them. I ran it at $t=200$ and $t=500$, and again at
  $t=8$ through $100$.
- **The same reading.** The limit $\sigma\to0$ is taken exactly as in the scan. On the deep records I apply the same rule
  to the deepest seven cutoffs. The quantity to watch is $U(t)=K+t^{-3/2}\mathcal D(t)$, which tends to zero at infinity if
  the limit is right. A tie between the two responses would need $U=K$.

## 2. The numbers. COMPUTED.

The standard reading, with the seven cutoffs of the scan:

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

The deep reading, with the same rule on the cutoffs $10^{-2}/2^k$, $k=4,\dots,10$:

| $t$ | $\mathcal D(t)$ | fit spread | $U$, deep | $U$, standard |
| ---: | ---: | ---: | ---: | ---: |
| $8$ | $-3.692145$ | $3\times10^{-6}$ | $-0.0035406$ | $-0.00354$ |
| $10$ | $-5.072787$ | $5\times10^{-6}$ | $-0.0007849$ | $-0.00079$ |
| $12$ | $-6.601621$ | $7\times10^{-6}$ | $+0.0008204$ | $+0.00082$ |
| $15$ | $-9.150802$ | $1\times10^{-5}$ | $+0.0021156$ | $+0.00212$ |
| $20$ | $-14.013374$ | $2\times10^{-5}$ | $+0.0029565$ | $+0.00296$ |
| $30$ | $-25.713638$ | $5\times10^{-5}$ | $+0.0031425$ | $+0.00315$ |
| $50$ | $-55.511956$ | $1\times10^{-4}$ | $+0.0026192$ | $+0.00264$ |
| $100$ | $-157.960356$ | $2\times10^{-4}$ | $+0.0016704$ | $+0.00174$ |
| $200$ | $-448.815386$ | $4\times10^{-3}$ | $+0.0009505$ | $+0.00107$ |
| $500$ | $-1780.090927$ | $7\times10^{-2}$ | $+0.0004146$ | $+0.00056$ |

- **The sign.** $\mathcal D<0$ at all twenty-eight sampled stretches above one, each time by many fit spreads.
- **The deeper reading.** As the stretch grows the standard reading drifts high: by $2\times10^{-6}$ in $U$ at $t=20$, by
  $6.5\times10^{-5}$ at $t=100$ and by $1.5\times10^{-4}$ at $t=500$. The drift always stays inside its own fit spread. A
  middle window of cutoffs and the deepest one agree on $U$ to $2\times10^{-6}$ through $t=100$, to $6\times10^{-6}$ at
  $t=200$ and to $2\times10^{-5}$ at $t=500$ (`deep_readings.log`).
- **The certified coefficients agree.** Through $t=6$, the 36 certified Taylor coefficients of the current revision sum to the
  tower values to within about one fit spread (the most is 1.2 spreads, at $t=6$). Beyond that the gap is the omitted tail
  of the series, and it grows quickly. The last column of `large.log`, $4s^{37}/(1-s)$ with $s=(t-1)/(t+1)$, is an
  envelope, not a bound. It assumes $|c_n|\le4$ for every $n>36$, and that cannot hold: the envelope grows like $t$, while
  the omitted tail must grow like $t^{3/2}$. At $t=100$ the gap, $110$, already exceeds the envelope, $96$.
- **The normalized response overshoots its limit, then turns back.** $U$ crosses zero near $t\approx11$ and peaks near
  $t=30$ at $+0.00314$. Then it falls: $+0.00262$ at $t=50$, $+0.00167$ at $t=100$, $+0.00095$ at $t=200$ and $+0.00041$
  at $t=500$. The current revision proves the rate $\mathcal D(t)=-Kt^{3/2}+O(\sqrt t\log t)$, so $U=O(\log t/t)$. That
  forces $U$ to tend to zero, though not necessarily monotonically. Above $t\approx11$, in the sampled range,
  $t^{-3/2}\mathcal D$ sits above its limit $-K$.
- **An overshoot is not a reversal.** The largest value seen, $U=0.0031$ at $t=30$, is about two percent of the height $K$
  that a tie would need.
- **The overshoot is gentle.** In the variable $\eta=1/t$, the curvature $\eta\thinspace\partial_\eta^2 U$ is about
  $-0.12$, $-0.11$ and $-0.09$ at $\eta=0.050,\ 0.067,\ 0.083$, where $U>0$. These are finite differences of extrapolated
  values, not an enclosure. They are also the whole curvature, while the one-sided tests in the manuscript concern what is
  left after its explicit axial and free terms are removed.
- **The response levels off.** Put $F=tU$. On the deep records its slope $dF/d\log t$ rises to about $0.098$ near
  $t=12$ to $15$ and then falls steadily: $0.087$ from $20$ to $30$, $0.072$ to $50$, $0.052$ to $100$, $0.033$ to $200$
  and $0.019$ to $500$. On $t\ge20$ the form $a\log t+b+(c\log t+d)/t$ fits every deep value to within about one fit
  spread, with $a=0.0016$ (`deep_fit.log`). So on this range $U$ behaves like $0.21/t$, and the $\log t$ that the proved rate allows is
  barely used.

## 3. Two predictions, written down before the runs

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

**The outcome at $t=50$ and $t=100$.** The standard readings, $U(50)=+0.002644$ and $U(100)=+0.001735$, sat within
$6\times10^{-6}$ of the four-term predictions (`prediction_check.log`). The deep readings are lower, $+0.0026192$ and
$+0.0016704$. So the four-term form was in fact high by $3\times10^{-5}$ and $6\times10^{-5}$, that is by $1.2\%$ and
$3.6\%$. Its close match with the standard readings was luck, as I suspected when I first saw it. The two-term form was
high by $11\%$ and $26\%$.

**A second prediction, for $t=200$ and $t=500$.** Before those runs finished I refitted the same forms to the standard
records through $t=100$ (`approach_rate_200_500.log`). The four-term form gave $U(200)=+0.00102$ and $U(500)=+0.00047$,
and the two-term form gave $+0.0013$ and $+0.0007$. Against the deep readings, $+0.0009505$ and $+0.0004146$, the
four-term form was high by $7\%$ and $13\%$. Part of that is inherited from the standard readings at $t=50$ and $100$
that it was fitted to, which were themselves high. The two-term form was high by $36\%$ to $69\%$, and I drop it.

## 4. What the record says about the remaining step

My current revision reduces the open part of the sign question to a statement about partial sums. With $x=1-1/t$, write
$A(x)=K+t^{-3/2}\mathcal D=\sum_n a_nx^n$, so that $a_0=K$, and put $S_n=a_0+\dots+a_n$ and $B=S_{36}=0.00129$. The first
36 coefficients are certified. The sign for every $t>1$ would follow from any one of several inequalities on the later
partial sums. The simplest asks $S_n\le B+0.1583$ for every $n\ge37$. Another asks $\sum_{n\ge37}S_n^2\le9$. A third
family compares $nS_n$ with slowly growing allowances, and its cheapest member asks $nS_n\le36B$ for every $n\ge37$.

The certified coefficients already point the same way. Every one of $a_5$ through $a_{36}$ is negative, and $nS_n$ falls
at every step, from $0.387$ at $n=5$ to $0.0464$ at $n=36$.

The tower records give the sum $G(t)=\sum_{n\ge37}S_nx^n=f(t)+Btx^{37}$. Here $f(t)=t\big(A(x)-P(x)\big)$ and $P$ is the
certified polynomial of degree 36 (`tail.log`). I fitted $S_n$ for $n\ge37$ by a few functions that the proved rate
allows. Four different models fit every deep value, and they agree (`partial_sums_fit.log`):

| quantity | value from the fits | what would suffice |
| --- | ---: | ---: |
| $\max_{n\ge37}(nS_n-36B)$ | $-0.0015$, at $n=37$ | below $0$ |
| $\sup_{n\ge37}(S_n-B)$ | $-7.5\times10^{-5}$, at $n=37$ | below $0.1583$ |
| $\big(\sum_{n\ge37}S_n^2\big)^{1/2}$ | $0.0043$ | below $3$ |

So even the cheapest condition seems to hold, and its tightest point is the first uncertified index. At $n=37$ it asks
$a_{37}\le-B/37\approx-3.5\times10^{-5}$. The certified coefficients end at $a_{36}=-7.50\times10^{-5}$, shrinking by
about $7\%$ a step, which points to $a_{37}\approx-6.9\times10^{-5}$. The tail itself, $f(t)$, is negative at every sampled
stretch and falls steadily from $t=8$ on. Its slope is about $-0.0012$ near $t=140$ to $350$, approaching $-B$.

These are fits over a finite range of stretch. They constrain $n$ up to about 1500, and they are not bounds on the
coefficients.

## 5. What these numbers are not

They are extrapolations of regulated sums, not enclosures. Windows of cutoffs agree with each other to the accuracies
above, and that is agreement between fits, not an error bound. The partial sums in Section 4 come from fits to those
values. Nothing here proves the sign beyond the interval the manuscript already covers.

## Receipts

| file | what it is |
| --- | --- |
| `scripts/lowest_note_berger_tower.py` | the tower, unchanged |
| `scripts/lowest_note_berger_tower_chunked.py` | the same sums split over processes, for $t=50$ and $t=100$ |
| `scripts/lowest_note_berger_tower_fast.py` | the same block formula for all sectors at once, with the deeper cutoffs; `check` and `compare` modes |
| `scripts/lowest_note_berger_tower_large.py` | $\mathcal D$, $t^{-3/2}\mathcal D$ and $U$ from the records, with optional series columns |
| `scripts/lowest_note_berger_tower_deep.py` | the deep reading on three windows of cutoffs, and the predictions against it |
| `scripts/lowest_note_berger_tower_deep_fit.py` | fits of $F=tU$ on the deep records |
| `scripts/lowest_note_berger_tower_approach.py` | my first fits of the approach, with a leading $t^{-1/2}$ (superseded) |
| `scripts/lowest_note_berger_tower_rate_fit.py` | fits that respect the proved rate, and their predictions |
| `scripts/lowest_note_berger_tower_check_prediction.py` | the first predictions against the standard records, and the slope of $F=tU$ |
| `scripts/lowest_note_berger_tower_tail.py` | the tail $f(t)$ beyond the 36 certified coefficients |
| `scripts/lowest_note_berger_tower_partial_sums.py` | fits of the partial sums $S_n$, $n\ge37$, to the records |
| `research/berger-tower-20261226/` | run logs, data, the reading of all stretches, and a README with SHA-256 hashes |
