# Adapters (optional)

这里放**可选的**第三方模型适配器，例如 scGPT、STATE、Tahoe-x1、TranscriptFormer。

## 原则

- 核心 stage **不依赖**任何第三方模型；
- 适配器用 optional dependency 安装；
- 统一实现 `ModelProtocol`；
- 下载脚本 + 校验；
- 失败时给出明确提示，不阻塞主流程。

## 计划

| Adapter | 目标 stage | 优先级 |
|---|---|---|
| scGPT | L0/L1 对比 | 低 |
| STATE | L1/L2 对比 | 中 |
| Tahoe-x1 | L1/L2 对比 | 中 |
| TranscriptFormer | L0 对比 | 低 |

> Phase 0 尚未实现任何适配器。
