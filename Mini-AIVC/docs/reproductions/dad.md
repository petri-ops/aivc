# Deep Adaptive Design (DAD) — Mini reproduction

> 状态：planned（v0.5）  
> Stage：L4  
> 我们的模型：`DadMini`  
> 复现命令：`python scripts/run_stage.py --stage l4`

## 1. 论文与代码

- **Citation**：Foster, A., Ivanova, D.R., Malik, I., Rainforth, T. *Deep Adaptive Design: Amortizing Sequential Bayesian Experimental Design.* **ICML 2021**.
- **arXiv**：2103.02438
- **官方代码**：见论文作者项目页（若无可复现实现，则按论文公式自写）
- **许可证**：以官方仓库为准
- **只读参考**：论文第 3–4 节的 policy network / information gain / simulated histories

## 2. 原始架构

- **问题**：序列贝叶斯实验设计——每轮选择一个实验，观察结果，更新后验，再选下一个。
- **核心**：训练一个 amortized policy network，输入当前的 design history，输出下一个 design。
- **训练目标**：期望信息增益（expected information gain）的变分下界。
- **关键模块**：policy network、history encoder、information gain estimator、simulated design histories。
- **原始设定**：通用序列设计任务（不特指细胞）。

## 3. 我们复现什么

**必须保留：**

- 序列设计设定（多轮）；
- amortized policy；
- history encoder；
- 信息增益/替代奖励；
- 与 random/uncertainty 基线对比。

**可以缩放：**

- policy 网络大小；
- 轮数、每轮实验数；
- 候选扰动池；
- 训练模拟次数。

**明确不复现：**

- 论文的全部 benchmark；
- 大规模策略训练；
- 复杂先验/后验推断。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| policy | 较大 | 小型 MLP/Transformer | 缩小 |
| 轮数 | 多 | 5 轮 | 教学优先 |
| 每轮实验 | 可变 | 10 个扰动 | 小规模 |
| 候选池 | 大 | 50–100 扰动 | 公开 oracle |
| 训练模拟 | 多 | 较少 | 算力 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| sequential design | 有 | 有 | **Faithful** | 同设定 |
| amortized policy | 有 | 小型 policy | **Scaled** | 缩小 |
| history encoder | 有 | 有 | **Faithful** | 同机制 |
| information gain | 有 | 近似/替代奖励 | **Approximated** | 简化 |
| benchmark | 通用 | 细胞扰动 oracle | **Approximated** | 领域迁移 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| policy 缩小 | 算力 | 策略能力下降 | 是 |
| 信息增益近似 | 复杂度 | 奖励信号变弱 | 是，报告说明 |
| 通用 benchmark → 细胞 oracle | 领域 | 不能直接比较论文 | 是 |
| 轮数/实验数减少 | 教学 | 统计功效下降 | 是 |

## 7. 参考指标 / 评测计划

- **论文报告**：信息增益、设计效率（以论文为准）。
- **我们的目标**：与 random、uncertainty、UCB 基线比较；报告 hit rate@k、experiments-to-threshold。
- **是否可比**：不可直接比较（领域/规模不同）；报告 baseline-relative。
- **评测数据**：Norman 2019 留出扰动作为 oracle。
- **指标**：hit rate@k、experiments-to-threshold、校准、regret。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| policy network | `model/dad_mini.py` | v0.5 实现 |
| history encoder | `model/dad_mini.py` | v0.5 实现 |
| information gain | `model/dad_mini.py` | v0.5 实现/近似 |
| closed-loop simulation | `trainer/train_l4.py` | v0.5 实现 |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
