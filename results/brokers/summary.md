# Analysis 2a: who bridges communities?

153 people with links; P and z averaged over the 50 Louvain runs
(`P_w_mean`) and from the main partition (`P_main`). The two can differ for
people in unstable communities (C7, parts of C1), where other runs split the
community differently; report `P_main` in the text. Runs saved by run_communities.
P = 1 - sum over communities of (share of a person's
email to that community)^2; 0 = all email inside one community, at most 0.875
with 8 communities. z = email inside one's own community, in SDs above the
community average. Weighted = email counts; unweighted = links only (Spearman
agreement between weighted and unweighted P: 0.76).
People with fewer than 5 links are flagged (`low_degree`) and left out of
the top list. Betweenness uses distance = 1 / emails.

## Top 10 bridges (highest P, at least 5 links)

| full_name | community | role | department | P_main | P_w_mean | P_w_sd | z_main | betweenness | constraint | mentions |
|---|---|---|---|---|---|---|---|---|---|---|
| Kim Ward | 6 | Trading | ENA Gas West | 0.796 | 0.786 | 0.035 | -0.359 | 0.058 | 0.142 | 0 |
| Kenneth Lay | 1 | Executive | Enron | 0.755 | 0.754 | 0.011 | 0.322 | 0.000 | 0.064 | 122 |
| Mike Swerzbin | 3 | Trading | ENA West Power | 0.749 | 0.751 | 0.006 | -0.604 | 0.000 | 0.172 | 0 |
| Peter Keavey | 7 | Unknown | ENA Gas East | 0.737 | 0.663 | 0.080 | -0.924 | 0.000 | 0.168 | 0 |
| Scott Neal | 7 | Trading | ENA Gas East | 0.735 | 0.687 | 0.054 | 0.133 | 0.071 | 0.129 | 0 |
| Vladi Pimenov | 8 | Manager / staff | ENA Gas East | 0.711 | 0.686 | 0.055 | -1.553 | 0.000 | 0.191 | 0 |
| Jim Schwieger | 1 | Trading | ENA Gas Texas | 0.709 | 0.697 | 0.046 | -0.475 | 0.000 | 0.160 | 0 |
| Sandra Brawner | 1 | VP / Director | ENA Gas East | 0.708 | 0.664 | 0.076 | -0.633 | 0.000 | 0.172 | 0 |
| Kevin Ruscitti | 6 | Trading | ENA Gas Central | 0.706 | 0.674 | 0.042 | -1.308 | 0.000 | 0.250 | 0 |
| Martin Cuilla | 2 | Trading | ENA Gas Central | 0.701 | 0.655 | 0.060 | -0.627 | 0.000 | 0.175 | 0 |

## How the measures relate (Spearman)

| measure | P_main | z_main | betweenness | constraint | effective_size | strength |
|---|---|---|---|---|---|---|
| P_main | 1.00 | -0.20 | 0.09 | -0.65 | 0.48 | -0.06 |
| z_main | -0.20 | 1.00 | 0.56 | -0.06 | 0.45 | 0.68 |
| betweenness | 0.09 | 0.56 | 1.00 | -0.23 | 0.59 | 0.66 |
| constraint | -0.65 | -0.06 | -0.23 | 1.00 | -0.61 | 0.04 |
| effective_size | 0.48 | 0.45 | 0.59 | -0.61 | 1.00 | 0.61 |
| strength | -0.06 | 0.68 | 0.66 | 0.04 | 0.61 | 1.00 |

## Are the people named in Congress the bridges?

People named in Congress (mentions hand-checked as wrong left out):

| full_name | community | role | mentions | P_main | P_w_mean | z_main | betweenness |
|---|---|---|---|---|---|---|---|
| Jeffery Skilling | 1 | Executive | 589 | 0.560 | 0.570 | -0.401 | 0.000 |
| Andrew Fastow | 1 | Unknown | 538 | 0.000 | 0.000 | -0.763 | 0.000 |
| Sherron Watkins | 1 | Unknown | 241 | 0.000 | 0.012 | -0.744 | 0.000 |
| Jeffrey Mcmahon | 1 | Unknown | 184 | 0.363 | 0.366 | -0.438 | 0.000 |
| Kenneth Lay | 1 | Executive | 122 | 0.755 | 0.754 | 0.322 | 0.000 |
| Richard Causey | 1 | Unknown | 113 | 0.330 | 0.330 | -0.271 | 0.013 |
| Rick Buy | 1 | Executive | 91 | 0.366 | 0.367 | 0.183 | 0.014 |
| Jordan Mintz | 1 | Unknown | 76 | 0.615 | 0.619 | -0.642 | 0.000 |
| Ben Glisan | 1 | Unknown | 62 | 0.185 | 0.188 | -0.679 | 0.000 |
| James Derrick | 1 | Legal | 19 | 0.478 | 0.484 | -0.336 | 0.000 |
| Steven Kean | 9 | Executive | 4 | 0.536 | 0.536 | -0.884 | 0.023 |
| John Lavorato | 1 | Executive | 1 | 0.634 | 0.647 | 3.235 | 0.085 |
| Louise Kitchen | 1 | Executive | 1 | 0.656 | 0.661 | 4.534 | 0.284 |
| Richard Sanders | 1 | Legal | 1 | 0.628 | 0.622 | -0.336 | 0.000 |

Spearman correlation between mention count and each measure
(10000 permutations, two-sided):

| measure | rho | p |
|---|---|---|
| P_main | 0.113 | 0.162 |
| z_main | -0.045 | 0.585 |
| betweenness | -0.053 | 0.522 |
| constraint | -0.236 | 0.0028 |
| effective_size | 0.089 | 0.271 |
| strength | -0.147 | 0.066 |

Named vs never named (Mann-Whitney):

| measure | named_n | named_median | others_median | U | p |
|---|---|---|---|---|---|
| P_main | 14 | 0.507 | 0.320 | 1210.000 | 0.134 |
| z_main | 14 | -0.369 | -0.230 | 899.000 | 0.642 |
| betweenness | 14 | 0.000 | 0.000 | 895.500 | 0.594 |
| strength | 14 | 78.500 | 191.000 | 707.500 | 0.094 |

Seniority controlled: mean of each measure among named people, with the
'named' label shuffled only within role groups (executives and VPs / traders /
lawyers / others):

| measure | named_mean | null_mean | p_greater |
|---|---|---|---|
| P_main | 0.436 | 0.320 | 0.021 |
| z_main | 0.198 | 0.000 | 0.220 |
| betweenness | 0.030 | 0.024 | 0.311 |
| strength | 223.714 | 324.955 | 0.848 |

Named people per community vs chance (hypergeometric, Benjamini-Hochberg):

| community | people | named | expected | mentions | p_more_than_chance | p_BH |
|---|---|---|---|---|---|---|
| C1 | 50 | 13 | 4.575 | 2038 | 0.000 | 0.000 |
| C2 | 23 | 0 | 2.105 | 0 | 1.000 | 1.000 |
| C3 | 18 | 0 | 1.647 | 0 | 1.000 | 1.000 |
| C4 | 17 | 0 | 1.556 | 0 | 1.000 | 1.000 |
| C5 | 11 | 0 | 1.007 | 0 | 1.000 | 1.000 |
| C6 | 11 | 0 | 1.007 | 0 | 1.000 | 1.000 |
| C7 | 9 | 0 | 0.824 | 0 | 1.000 | 1.000 |
| C8 | 8 | 0 | 0.732 | 0 | 1.000 | 1.000 |
| C9 | 6 | 1 | 0.549 | 4 | 0.443 | 1.000 |

Few people are named, so treat these tests as descriptive.

## Figures

- `fig_named_reach` (main text): one 100% bar per person showing where their
  email goes, coloured by community, own community first (outlined); P (main
  partition) on the right. Rows: the people named in Congress, the 3 strongest
  bridges who were never named, and a grey reference bar for the median of
  everyone else (share kept inside their own community, and median P).
- `fig_si_brokers_zp` (supplement): P (x) against within-community degree z (y)
  for everyone, averaged over runs with SD lines; colour = community, ring =
  named in Congress; the named people are labelled.
