# AIVC Notes

虚拟细胞的**学习与实践记录**，也是 MkDocs 出版的源头。工程执行在相邻的 `Mini-AIVC/` 完成；小红书图文发布在相邻的 `AIVC-Publish/` 完成；这里只保存编号化的知识块、实践记录和发布配置。

## 目录

- `content/knowledge/{bio,model,algo}/`：`K-*` 知识块
- `content/practice/L0..L4/`：`P-*` 实践记录
- `content/index.md`：所有编号的地图
- `content/timeline.md`：按时间排序的变更视图
- `templates/`：笔记与 lock 模板的**唯一来源**（项目级 skill 只引用这里）
- `scripts/new_block.py`：分配下一个 `K-*` / `P-*` 编号的唯一入口
- `mkdocs.yml`：发布配置

## 新增一条记录

```bash
python scripts/new_block.py K BIO "cell state"
python scripts/new_block.py P L1 "datlinger real data"
```

脚本只负责创建文件和编号；随后手动编辑内容，并在 `content/index.md` 与 `content/timeline.md` 登记。

## 实践记录的铁律

- 每条已完成的实践必须有 `run_id`，指向 `Mini-AIVC/out/<run_id>/reproduce.lock.json`；
- 指标以 lock 文件为权威，笔记里的表格只是阅读快照；
- 没有 run 的想法写成 `status: planned`，不要伪造结果。

## 发布

```bash
pip install mkdocs mkdocs-material
mkdocs build --strict
```

严格模式必须零错误通过。
