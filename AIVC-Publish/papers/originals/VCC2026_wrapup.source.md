# VCC 2026 official wrap-up — source snapshot

- Source: Arc Institute
- Title: Virtual Cell Challenge 2026: Winners and Wrap-Up
- URL: https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up
- Published: 2026-11-20
- HTML snapshot: `VCC2026_wrapup.html`
- HTML SHA256: `afcce0ec6081f0333647818ac666e6d5346485306a38ad4563985e753b48551e`
- Fetched: 2026-12-02
- Verification method: `web_fetch` read article text; `pipeline/fetch_official_source.py` saved raw HTML; `pipeline/fetch_official_images.py` downloaded official images.

## Key passages used in 001 / 004

### Scale and winner

> More than 5,441 people registered, 1,469 teams posted 26,827 submissions to the validation leaderboard, and 805 teams made a final entry.

> The winning entry, CellularAI Algorithm from Illumina, scored 0.440 on these three held-out lines. On our scale, 0 corresponds to the cell context mean (i.e. the average response observed across knockdowns) and 1 corresponds to an independent replicate of the experiment. Averaged over six metrics and three cell lines, the winning predictions therefore covered 44% of the distance between the cell context mean and a replicate. It should be noted that this number does not represent accuracy and that individual metrics vary widely around this average.

### Zero-shot definition and target coverage

> This year's Challenge had no training set. For each cell line, we released only the unperturbed control cells (18,400 cells from 46 non-targeting guides) along with the list of genes to knock down, and models had to predict the expression profiles of 400 cells for each knockdown.

> zero-shot means that the Challenge provided no perturbation data from these six lines; it does not mean that the models had never seen the perturbed genes, since teams were free to train on any public or private dataset. All but one of the 300 test targets had public perturbation data in some other cell line: 277 in the genome-wide K562 screen of Replogle et al. (2022) and 298 in the X-Atlas/Orion screens of HCT116 and HEK293T. In addition, 21 were targeted in U-87MG by the kinome screen of McFaline-Figueroa et al. (2024).

### Six metrics

> In collaboration with NVIDIA, we developed cell-eval2, which uses six metrics that collectively cover perturbation discrimination, expression error and the recovery of differentially expressed genes.

> Each metric is scaled within its own cell line between the cell context mean (0) and the mean of five random half-splits of the real data (1), and the overall score is the unweighted average across six metrics and three lines. Because the replicate reference uses only half of the cells, a prediction can score above 1 on a given metric, whereas a score below 0 indicates that the prediction performed worse than the cell context mean. The exception is MSE, which is clamped between 0 and 1 in each line.

### Top-3 breakdown

| Metric | BioInsight AI Lab | FlowState | X-team |
|---|---:|---:|---:|
| Overall | 0.4399 | 0.3348 | 0.3263 |
| PDS | 0.8313 | 0.8363 | 0.7346 |
| MSE | 0.6842 | 0.3632 | 0.4681 |
| NMAE | 0.4399 | 0.3286 | 0.3038 |
| FIDELITY | 0.1908 | 0.1695 | 0.0659 |
| REACH | 0.4288 | 0.3128 | 0.3186 |
| JACCARD | 0.0642 | -0.0018 | 0.0667 |

### Winning methods

> Notably, all three winning entries were modular pipelines rather than single end-to-end models that map a control state and a perturbation to a population of cells.

> reference data and how carefully it is transferred to a new context matter at least as much as model architecture.

### Cross-line similarity and DEG calls

> the cosine similarity between the predicted responses to a target in different lines ranged from 0.77 to 0.89, compared with 0.55 for the measured responses and 0.91 to 0.95 for two independent samples of cells from the same line, and the line-specific component of the response that the models did predict was small (a slope of 0.02 to 0.13, compared with 1.02 for a replicate).

> the measured responses yield a median of 22 to 44 significant genes per target, whereas the predictions from X-team called 122 to 136, those from BioInsight AI Lab about 500, and those from the rest of the top ten ranged between 340 to 4,200.

## Official images downloaded

- `../content/素材/research/001-vcc-baseline/originals/evaluation-metrics.png`
  - SHA256 `5f3a19e0ad69654a0bb1925412e5d743e3ead02b1805586b157e21e8f94cdfb3`
- `../content/素材/research/001-vcc-baseline/originals/bioinsight-ai-lab.png`
  - SHA256 `82e168a83ce061e83f1fc480373a8571518fc5e10e1a0da84b57066693d31d7b`
- `../content/素材/research/001-vcc-baseline/originals/flowstate.png`
  - SHA256 `3913c046a041ffd32e095fe8622483c502fa25d5bcb36778737908ec457a6b25`
- `../content/素材/research/001-vcc-baseline/originals/x-team.png`
  - SHA256 `fa6e4fb51629c80b880ed3377feb866af1e6219bff6e44aaaeabb936092ed748`

## Boundaries

- The official page provides textual tables and embedded images; no downloadable cell-eval2 test set was used.
- This snapshot verifies article-level claims, not an independent re-run of the Challenge.
