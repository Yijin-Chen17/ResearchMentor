# 从学生的问题到可检验的想法

**模拟学生**　给每张数字图加四个平移版本，是不是就可以把“学会平移不变性”当新贡献？

**带读**　先从一条训练图出发，手列五个坐标。再问训练库里有没有 (1,1)，以及新图平移后被截掉的笔画发生了什么。两个问题分别对应未覆盖的偏移与输入损失。

## 快速查新

实际做了定向检索与原文片段核对，未开展系统综述。以变换距离、平移泛化、四向扩充三个问题组织。使用英文组合词 “efficient pattern recognition new transformation distance Simard”、 “small image transformations Azulay Weiss augmentation” 和 “handwritten digits nearest neighbor augmented shift one pixel”，再在已知教程中查 shift_image。保留算法上最接近的教程，将仅说明插值工具的材料排除，不把博客当实验验证。

| 原件与位置 | 能核实什么 | 对选题的影响 |
|---|---|---|
| [Simard、Le Cun 与 Denker，Efficient Pattern Recognition Using a New Transformation Distance，§2 式 1–4](https://papers.nips.cc/paper/1992/file/26408ffa703a72e8ac0117e74ad46f33-Paper.pdf) | 用局部线性近似描述变换，再求两切平面之间的距离。 | 变换不变性已有研究。这里枚举离散副本，不实现切线距离。 |
| [Azulay 与 Weiss，JMLR 2019，§5.2 图 10 相邻正文](https://jmlr.org/papers/volume20/19-519/19-519.pdf) | 在 CNN 上讨论增强的收益怎样依赖图像与训练分布的相似性。 | 提醒分开报告不同扰动。网络上的结果不能直接应用于 1-NN。 |
| [Géron，Hands-On ML 第三版，第 3 章，单元 95、97–99](https://github.com/ageron/handson-ml3/blob/main/03_classification.ipynb) | MNIST 训练样本加入上下左右各一像素的副本，之后使用近邻分类器。 | 四向扩充配近邻直接重合。收回方法首创，把问题改成给定数据、模型与边界条件下的配对检验。 |

## 选择

方向一是只看原图平均准确率。它无法回答未加入训练的偏移是否改善。方向二是按同一底图配对，单独考察四个对角方向并保留原图保护线。选择后者。若仅轴向改善，收缩为对已覆盖偏移有效。即便两类都改善，也不能推出任意变换不改变预测。

数据来自 [Alpaydin 与 Kaynak，1998，UCI Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49)，使用 [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) 所带的原测试子集。本例在这个子集内重新划分，不与 UCI 原划分的成绩横比。
