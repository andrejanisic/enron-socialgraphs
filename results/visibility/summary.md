# Analysis 3: hidden vs public people

153 people with links; 14 named in Congress (mentions
hand-checked as wrong left out).

## RQ1: does centrality predict who was named?

AUC = chance that a named person is more central than an unnamed one (0.5 = no
difference; p one-sided, 5000 label shuffles). rho = Spearman correlation
with the number of mentions (2500 shuffles, two-sided). Top 20 = named
people among the 20 most central, against chance (hypergeometric).

| measure | AUC | p_AUC | rho | p_rho | named_in_top20 | expected_top20 | p_top20 |
|---|---|---|---|---|---|---|---|
| PageRank | 0.293 | 0.995 | -0.217 | 0.007 | 2 | 1.830 | 0.574 |
| Emails received | 0.321 | 0.988 | -0.192 | 0.016 | 2 | 1.830 | 0.574 |
| Emails sent | 0.455 | 0.719 | -0.053 | 0.497 | 1 | 1.830 | 0.872 |
| Betweenness | 0.460 | 0.699 | -0.053 | 0.523 | 2 | 1.830 | 0.574 |
| Eigenvector | 0.489 | 0.559 | -0.021 | 0.793 | 1 | 1.830 | 0.872 |

Where the named people rank (percentile 100 = most central; broker_z = betweenness
against shuffled graphs):

| full_name | role | mentions | PageRank percentile | broker_z |
|---|---|---|---|---|
| John Lavorato | Executive | 1 | 99.35 | -1.05 |
| Louise Kitchen | Executive | 1 | 98.04 | 2.55 |
| Rick Buy | Executive | 91 | 56.21 | -0.66 |
| Steven Kean | Executive | 4 | 47.06 | -0.14 |
| Kenneth Lay | Executive | 122 | 32.68 | -1.71 |
| Richard Sanders | Legal | 1 | 28.10 | -0.66 |
| Jeffrey Mcmahon | Unknown | 184 | 24.18 | -0.82 |
| Jeffery Skilling | Executive | 589 | 17.65 | -1.10 |
| James Derrick | Legal | 19 | 13.73 | -0.59 |
| Richard Causey | Unknown | 113 | 10.46 | -0.25 |
| Ben Glisan | Unknown | 62 | 6.54 | -0.51 |
| Jordan Mintz | Unknown | 76 | 4.58 | -0.60 |
| Sherron Watkins | Unknown | 241 | 1.96 | -0.32 |
| Andrew Fastow | Unknown | 538 | 1.31 | -0.30 |

## Roles

Share of each role named in Congress:

| role | people | named | named_share |
|---|---|---|---|
| Executive | 15 | 6 | 0.40 |
| Legal | 20 | 2 | 0.10 |
| VP / Director | 20 | 0 | 0.00 |
| Gov. & regulatory | 5 | 0 | 0.00 |
| Trading | 38 | 0 | 0.00 |
| Manager / staff | 27 | 0 | 0.00 |
| Unknown | 28 | 6 | 0.21 |

Executives: 6 of 14 named people vs
9 of 139 others (Fisher exact p
0.0006, odds ratio 10.8).

## RQ2: brokers

Broker = betweenness z-score >= 2.0 against 100 degree-preserving shuffled
graphs, and at least 5 links. 11 brokers; 10 never
named in Congress.

| full_name | role | community | broker_z | degree | named |
|---|---|---|---|---|---|
| Jeff Dasovich | Gov. & regulatory | 9 | 4.73 | 34 | False |
| Stacy Dickson | Legal | 5 | 4.65 | 9 | False |
| Barry Tycholiz | Trading | 6 | 4.22 | 32 | False |
| Tana Jones | Legal | 5 | 3.59 | 30 | False |
| Michael Grigsby | Trading | 2 | 3.52 | 42 | False |
| Larry Campbell | Manager / staff | 1 | 3.40 | 10 | False |
| Errol McLaughlin | Manager / staff | 8 | 2.80 | 15 | False |
| Steven Harris | VP / Director | 4 | 2.72 | 19 | False |
| Louise Kitchen | Executive | 1 | 2.55 | 58 | True |
| William Whalley Williams | Manager / staff | 3 | 2.53 | 24 | False |
| Kay Mann | Legal | 5 | 2.27 | 20 | False |

## Groups (central = top 20% by PageRank)

| group | Executive | Legal | VP / Director | Gov. & regulatory | Trading | Manager / staff | Unknown |
|---|---|---|---|---|---|---|---|
| Public faces | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hidden core | 1 | 9 | 3 | 3 | 7 | 5 | 1 |
| Public only | 4 | 2 | 0 | 0 | 0 | 0 | 6 |
| Others | 8 | 9 | 17 | 2 | 31 | 22 | 21 |

## Agreement with the full-corpus network

PageRank on this graph vs the full-corpus network, 142 people in
both: Spearman rho = 0.43.

## Figures

- `fig_visibility` (main): a, share of each role named in Congress (counts at the
  bar ends); b, each named person's PageRank percentile, against the median
  (line) and middle 50% (band) of everyone else.
- `fig_brokers` (main): the brokers by betweenness z-score; named people in black;
  dashed line = z = 2.0.
- `fig_si_named_ranks` (supplement): rank of each named person on all five
  measures (1 = most central; darker = more central), with AUC and p.
- `fig_si_agreement` (supplement): PageRank rank on this graph against the
  full-corpus network; named people in black.
