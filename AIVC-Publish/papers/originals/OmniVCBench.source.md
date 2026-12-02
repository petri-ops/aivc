# OmniVCBench — source snapshot

- Paper: OmniVCBench
- Local PDF: `OmniVCBench_arXiv2026.pdf`
- PDF SHA256: `cc8cc4f621c309e0e47d41c5172e21bb0b3f68651579ffbd8d134b7f5d38d1c1`
- Extracted text: `../OmniVCBench_extracted.txt`
- Rendered original pages:
  - `../content/素材/papers/010-omnivcbench/originals/paper-page-02.png`
    - SHA256 `f642f60968a0ad5c847f35b2d56a24b33db5251fcbdecb82e4160a6901355da0`
    - Contains Figure 1: interpretation component within the AIVC workflow.
  - `../content/素材/papers/010-omnivcbench/originals/paper-page-05.png`
    - SHA256 `46aa9b276dddfb627b09070793287fdb763bd9ff11ac67d9445dd43d4c2a5310`
    - Contains Figure 2: construction and paired evaluation pipeline.
  - `../content/素材/papers/010-omnivcbench/originals/paper-page-08.png`
    - SHA256 `a501e23a22bf6033ceff77abd403010dd6511a9facbbf7abc0e6ecb67a484a63`
    - Contains Table 2: paired MCQ accuracy and AIVC-Judge scores.

## Key claims checked for 010

- Benchmark size: 6,077 questions.
- Task layers: L1 2,576 / L2 1,763 / L3 1,738.
- Strongest closed model: GPT-5.6-sol, MCQ 55.1%, open-response 3.28/5.
- Open-weight MCQ range: 15.9%–33.8%.
- L2 → L3 drop for GPT-5.6-sol: open-response 3.68 → 2.76.
- Qwen3-VL-8B MCQ 33.8%; Qwen3-VL-4B 30.5%. Old note's 30.5% upper bound is deprecated.

## Boundaries

- This snapshot verifies source-level claims from the paper PDF.
- The 6,077-item dataset and AIVC-Judge scoring were not re-run.
