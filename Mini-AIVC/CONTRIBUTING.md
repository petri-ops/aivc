# Contributing to Mini-AIVC

感谢你愿意参与！这个项目的第一目标是**可复现、可理解、适合教学**，而不是「更快刷到 SOTA」。

## 开始之前

1. 读一遍 [docs/PLAN.md](docs/PLAN.md)，确认你的改动属于哪个 stage。
2. 如果改动涉及数据切分、指标或评测，请先开 issue 讨论。
3. 每个 PR 只做一件事，避免把重构和新功能混在一起。

## 开发环境

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
ruff check .
```

## 分支与提交

- 分支：`feat/l1-gearsmini`、`fix/split-leakage`、`docs/update-plan`
- 提交信息建议使用 Conventional Commits：
  - `feat: add GearsMini skeleton`
  - `fix: prevent perturbation leakage in split`
  - `docs: add L1 stage report template`
  - `test: cover PDS edge cases`

## PR 检查清单

- [ ] `pytest -q` 通过
- [ ] `ruff check .` 通过
- [ ] 新增/修改的数据切分没有泄漏
- [ ] 新增指标有单元测试
- [ ] 新增 stage 有报告模板或文档
- [ ] 没有提交数据文件、checkpoint 或大文件
- [ ] PR 描述里附复现命令与结果摘要

## 数据与隐私

- 不要提交任何人类受试者数据、原始测序数据或未授权数据。
- 新增数据集前，请确认许可证，并在 `data/manifest.json` 与 `docs/DATA.md` 中记录。
- 不要提交模型权重；用下载脚本或 release asset。

## 代码风格

- Python 3.10+，类型标注优先；
- 行宽 100；
- 不要为了「高级」而引入不必要的依赖；
- 教学代码优先清晰，而不是最短。

## 行为准则

参与本项目即表示你同意遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
