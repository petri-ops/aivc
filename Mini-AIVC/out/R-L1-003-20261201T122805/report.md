# Mini-AIVC report: l1

- created_at: `2026-12-01T12:28:05.181335+00:00`
- runtime_sec: `0.0`

## Metrics

| metric | value |
|---|---|
| `no_change_mse` | 0.4011 |
| `no_change_mae` | 0.3811 |
| `no_change_pearson_delta` | 0.0000 |
| `no_change_pds` | 0.5000 |
| `no_change_deg_overlap` | 0.1111 |
| `mean_delta_mse` | 0.4091 |
| `mean_delta_mae` | 0.4578 |
| `mean_delta_pearson_delta` | 0.3101 |
| `mean_delta_pds` | 0.5000 |
| `mean_delta_deg_overlap` | 0.1438 |

## Run info

| key | value |
|---|---|
| `dataset` | synthetic |
| `n_cells` | 120 |
| `n_genes` | 60 |
| `n_hvg` | 40 |
| `n_train_cells` | 98 |
| `n_val_cells` | 0 |
| `n_test_cells` | 22 |
| `n_control_cells_train` | 39 |
| `train_perturbations` | ['pert_1', 'pert_2', 'pert_3', 'pert_6', 'pert_7', 'pert_8'] |
| `val_perturbations` | [] |
| `test_perturbations` | ['pert_4', 'pert_5'] |
| `deg_k` | 10 |
| `baselines` | ['no_change', 'mean_delta'] |
| `note` | L1 baseline floor; additive/linear/kNN baselines require perturbation-side features and land with GearsMini/CpaMini. |

## Reproduction

```bash
python scripts/run_stage.py --stage l1
```

> This report is generated automatically. Do not edit by hand.
