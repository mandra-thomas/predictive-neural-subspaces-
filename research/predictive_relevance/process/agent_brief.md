# Shared brief for the literature agents (written 2026-12-06)

This file is the common context given to every literature agent. Each agent covers one body of literature,
named in its own prompt. The coordinating agent synthesises.

## The project in one page

A neuroscience project fitted *lagged reduced-rank ridge regression* (RRR) to binned, square-root-transformed,
per-unit z-scored spike counts from mouse secondary motor cortex (IBL Brain-Wide Map). For activity x_t in R^p,
horizon h, rank k and ridge lambda, the encoder is the k-dimensional input-side subspace of the rank-k ridge
regression of x_{t+h} on x_t (Mukherjee and Zhu 2011 reduced-rank ridge). In population terms, with
C(0) = Cov(x_t), C(h) = E[x_t x_{t+h}^T] and C_l = C(0) + lambda I, the output-side subspace is the top-k eigenspace
of C(h)^T C_l^{-1} C(h) and the input-side (encoder) subspace is span(C_l^{-1/2} U_k), U_k the top-k eigenvectors of
C_l^{-1/2} C(h) C(h)^T C_l^{-1/2}. (This is reduced-rank regression with identity output weighting, i.e. redundancy
analysis; CCA is the version with whitened outputs.)

The hypothesis was that longer prediction horizons would isolate slowly varying, computationally meaningful latent
variables, specifically the mouse's Bayesian *block prior* (a slowly varying belief about which side the stimulus
will appear). It failed: the prior explains about 0.2% of activity variance, while a slow "session-time" mode
(recording drift and/or slow brain state such as satiety or engagement) explains about 23%. Longer horizons favoured
the slow nuisance, which is slower than the prior. The prior is decodable from the full population but not from the
predictive subspaces.

Simulations (linear-Gaussian latent AR(1) processes, x_t = L s_t + noise) show that, for independent latents with
orthogonal unit-norm loadings, each latent i contributes one eigenvalue to each objective:
- RRR: (sigma_i^2 rho_i^h)^2 / (sigma_i^2 + sigma_eps^2 + lambda)
- CCA: sigma_i^2 rho_i^h / (sigma_i^2 + sigma_eps^2 + lambda)  (canonical correlation)
- PCA: sigma_i^2 + sigma_eps^2
with rho_i the lag-1 autocorrelation, and a rank-k encoder recovers a latent iff its eigenvalue is in the top k.
Whitening (CCA) did not help; regressing out a noisy measurement of the nuisance helped more than whitening.

The emerging *methodological* thesis is the distinction between **predictive relevance** (how much a latent
contributes to predicting future observations) and **computational or behavioural relevance** (how much it matters
for a downstream computation or decision), and two obstacles:
- **Identifiability**: do the observations distinguish the latent from alternatives at all?
- **Recoverability**: does a given learning objective, under a representation budget, actually select the latent,
  even if it is identifiable? (Further split into population-objective selection versus finite-sample estimation.)

## Candidate claims whose novelty must be challenged

1. Predictive objectives favour statistically predictable structure, not necessarily task-relevant structure.
2. Strong slow nuisance variables can dominate weak relevant variables.
3. Changing prediction horizons does not guarantee recovery of relevant latents.
4. More data cannot fix a population-objective limitation.
5. Better predictive performance can coincide with worse downstream representation quality.
6. Multi-horizon prediction can fail to resolve nuisance competition.
7. Noisy nuisance proxies can improve recovery.
8. Diversity across environments can improve relevant-latent recovery.
9. Identifiability and recoverability are distinct obstacles.
10. Weak computational signals can be overlooked by predictive neural population subspace methods.

The author *expects* several to be well known and wants that established explicitly. The goal is to find what
remains interesting after removing everything established or straightforward. Treat a lack of identical phrasing
as no evidence of novelty: look for the same mathematics under other names.

## Verification standards (mandatory)

- Verify every bibliographic detail (authors, title, year, venue, volume/pages where available, DOI or arXiv id)
  against a primary source you actually fetched: the arXiv abstract page, the DOI landing page, the publisher page,
  PubMed/PMC, the proceedings page, or the author's PDF. If you cannot verify a detail, say so; never fill it from
  memory.
- For each important source, read the relevant sections (not just the abstract) when the full text is reachable
  (arXiv, PMC, proceedings, author pages). Name the specific theorem, proposition, equation or section you read, and
  only cite a theorem number if you saw it.
- Tag every source with its reading level:
  - **[FULL]** relevant sections of the full text read this session;
  - **[ABSTRACT]** only the abstract, landing page or metadata checked;
  - **[UNVERIFIED]** known from background only and not fetched (avoid; list separately if you must mention).
- Do not invent theorem numbers, equations or paper contents. If you are recalling something, check it.
- Prefer a smaller number of deeply understood, directly relevant papers over a long list.
- Follow citation trails backward to foundational work and forward to recent developments.

## Output format (each agent)

Write two files (paths in your prompt):
1. A markdown notes file. Structure: (a) an overview of the area and how it maps onto the project's setting;
   (b) one entry per key source: full reference, link, reading level, the specific result(s) relevant here (with
   section/theorem/equation pointers), its assumptions compared with ours, what it establishes and what it does not;
   (c) a section "Bearing on the candidate claims" going through whichever of claims 1-10 the area touches, saying
   whether the area already establishes it (and where), makes it straightforward, or leaves it open; (d) "Open
   problems and gaps" specific enough to be a research question; (e) "Terminology map": the area's names for our
   concepts (e.g. our 'nuisance' = their 'exogenous noise'/'style'/'immaterial variation').
   Write in connected prose with full sentences. Write equations in LaTeX ($...$ inline, $$...$$ display) and keep
   them out of bullet points and tables.
2. A BibTeX file with only the entries you verified, each with a `note` field giving the reading level and the URL
   you verified against. Use keys of the form `firstauthorlastnameYEARfirstword` (lowercase).

Do not modify any file outside the two paths you are given. Do not run computations on the project's data.
