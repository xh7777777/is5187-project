# Comparative Study of Traditional and Deep Learning Image Denoising: BM3D vs DnCNN

**Introduction:** 介绍图像噪声的来源，以及为什么去噪很重要。**Related Work:**
• 传统方法：提到高斯滤波（太简单），重点介绍 BM3D（当前最强传统算法）。
• DL 方法：介绍 CNN 在 Vision 的兴起，引出 DnCNN。**Methodology:**
• 解释实验设置：使用 Set12 数据集。
• 解释噪声模型：AWGN (Additive White Gaussian Noise), $\sigma=25$。
• 简单介绍 BM3D 原理（不需要写公式，画个流程图：Block Matching -> 3D Filtering）。
• 简单介绍 DnCNN 结构（画个图：Conv -> BN -> ReLU -> ... -> Residual）。**Experimental Results:**
• 展示 PSNR/SSIM 表格。
• **Discussion (加分项):** 分析运行时间。BM3D 在 CPU 上可能比 DnCNN 还要慢（因为 BM3D 计算量其实很大），这是一个很有趣的发现！你可以由此讨论：DnCNN 不仅效果好，而且在某些硬件上效率更高。**Conclusion:** 总结 DnCNN 的优势。

