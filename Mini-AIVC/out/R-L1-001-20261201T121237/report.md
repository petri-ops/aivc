# Mini-AIVC report: l1

- created_at: `2026-12-01T12:12:37.725465+00:00`
- runtime_sec: `0.003`

## Metrics

| metric | value |
|---|---|
| `no_change_mse` | 0.0119 |
| `no_change_mae` | 0.0799 |
| `no_change_pearson_delta` | 0.0000 |
| `no_change_pds` | 0.1000 |
| `no_change_deg_overlap` | 0.0000 |
| `mean_delta_mse` | 0.0063 |
| `mean_delta_mae` | 0.0581 |
| `mean_delta_pearson_delta` | 0.6852 |
| `mean_delta_pds` | 0.1000 |
| `mean_delta_deg_overlap` | 0.2048 |

## Run info

| key | value |
|---|---|
| `dataset` | datlinger2021 |
| `n_cells` | 8200 |
| `n_genes` | 2000 |
| `n_hvg` | 2000 |
| `n_train_cells` | 6200 |
| `n_val_cells` | 0 |
| `n_test_cells` | 2000 |
| `n_control_cells_train` | 200 |
| `train_perturbations` | ['DOK2_1', 'DOK2_2', 'EGR1_1', 'EGR1_2', 'EGR3_1', 'EGR4_1', 'EGR4_2', 'FOS_1', 'FOS_2', 'JUND_1', 'JUND_2', 'JUN_1', 'JUN_2', 'LAT_2', 'LCK_2', 'NFAT5_1', 'NFAT5_2', 'NFATC1_1', 'NFATC1_2', 'NFKB1_1', 'NFKB2_1', 'NFKB2_2', 'NR4A1_2', 'PTPN11_1', 'PTPN11_2', 'PTPN6_2', 'RELA_1', 'RELA_2', 'RUNX2_1', 'ZAP70_1'] |
| `val_perturbations` | [] |
| `test_perturbations` | ['EGR2_1', 'EGR2_2', 'EGR3_2', 'LAT_1', 'LCK_1', 'NFKB1_2', 'NR4A1_1', 'PTPN6_1', 'RUNX2_2', 'ZAP70_2'] |
| `deg_k` | 10 |
| `baselines` | ['no_change', 'mean_delta'] |
| `note` | L1 baseline floor; additive/linear/kNN baselines require perturbation-side features and land with GearsMini/CpaMini. |

## Reproduction

```bash
python scripts/run_stage.py --stage l1
```

> This report is generated automatically. Do not edit by hand.
