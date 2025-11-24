You are an expert IEEE journal editor. 
Below is an image denoising paper (BM3D vs DnCNN). 
Your task is to thoroughly rewrite, enhance, reorganize, and academically strengthen the entire paper.

=== GLOBAL REVISION OBJECTIVES ===
1. Improve clarity, depth, logical flow, and academic rigor.
2. Ensure the paper reads like a real IEEE TIP submission.
3. Strengthen originality: highlight contributions, analytical insights, and experimental rigor.
4. Preserve all technical correctness but rewrite wording to be more formal.
5. Expand weak sections, especially Introduction, Related Work, Methodology, Discussion, Conclusion.
6. Maintain correct PSNR/SSIM results but present them more clearly.
7. Add missing conceptual depth (e.g., AWGN theory, BM3D math intuition, DnCNN residual learning formula).
8. Add missing analysis: limitations, failure cases, runtime discussions, ablations.
9. Improve figures/tables description; unify formatting to IEEE style.
10. Strengthen comparisons with prior works, especially recent 2020–2024 CNN/Transformer denoisers.
11. Rewrite Abstract with problem → method → results → contributions structure.
12. Add a contributions section with 3–5 bullet points.

=== SECTION-BY-SECTION REVISION REQUIREMENTS ===

[1] Abstract
- Rewrite to include motivation, problem statement, method, results, contribution list.
- Add statistical description of improvements (e.g., gains across 12 images).

[2] Introduction
- Add real-world noise explanation (Poisson-Gaussian, sensor noise model).
- Add high-level challenge summary.
- Insert diagram descriptions for classical vs learning methods.
- Add explicit contributions list (bullet form).

[3] Related Work
- Subdivide into Classical Denoisers / CNN Denoisers / Blind & Real-Noise Methods.
- Deepen BM3D description (hard-thresholding, 3D transform, Wiener filtering).
- Add more modern models (FFDNet, DRUNet, SwinIR, NAFNet).
- Rewrite to highlight research gap.

[4] Methodology
- Add equations for AWGN model.
- Add residual learning formula for DnCNN.
- Add BM3D parameter table (block size, patch search, transform type).
- Add pipeline descriptions.

[5] Experiments
- Add Set68 DnCNN results (state “future work” if missing).
- Add metrics explanation (PSNR formula, SSIM formula).
- Add runtime comparison (CPU vs GPU).
- Improve table clarity and consistency.

[6] Discussion
- Add failure case analysis (e.g., BM3D staircasing, DnCNN over-smoothing).
- Add generalization & robustness discussion.
- Add practical deployment considerations.

[7] Conclusion
- Summarize key findings more strongly.
- Provide meaningful future work: blind denoising, real noisy datasets (SIDD, DND), transformers.

=== STYLE REQUIREMENTS ===
- IEEE formal tone.
- Clear academic writing.
- Avoid redundancy.
- Keep all numerical results unchanged.
- Improve structure, coherence, and technical precision.

=== OUTPUT FORMAT ===
Return the FULL rewritten paper in IEEE format sections:
Abstract, Index Terms, Introduction, Related Work, Methodology, Experiments, Discussion, Conclusion, References.

Now rewrite the entire paper accordingly.
