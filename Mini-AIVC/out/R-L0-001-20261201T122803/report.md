# Mini-AIVC report: l0

- created_at: `2026-12-01T12:28:03.600624+00:00`
- runtime_sec: `0.014`

## Metrics

| metric | value |
|---|---|
| `majority_accuracy` | 0.3333 |
| `majority_macro_f1` | 0.1667 |
| `pca_accuracy` | 1.0000 |
| `pca_macro_f1` | 1.0000 |
| `pca_ari` | 1.0000 |
| `pca_nmi` | 1.0000 |

## Run info

| key | value |
|---|---|
| `n_cells` | 120 |
| `n_genes` | 60 |
| `n_hvg` | 40 |
| `n_train` | 90 |
| `n_test` | 30 |
| `model` | pca_logreg |

## Reproduction

```bash
python scripts/run_stage.py --stage l0
```

> This report is generated automatically. Do not edit by hand.
