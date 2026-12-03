# 第三方来源与许可

本仓库通过 Git 子模块引用 [VLSIDA/OpenRAM](https://github.com/VLSIDA/OpenRAM)，固定版本为 1.2.50、提交 `2f7b3866418ac1ce17ad959207a1489033d8c577`。

OpenRAM 的版权声明为：

> Copyright (c) 2019, Regents of the University of California and The Board of Regents for the Oklahoma Agricultural and Mechanical College (acting for and on behalf of Oklahoma State University)
> All rights reserved.

上游按 BSD-3-Clause 许可发布，完整文本保存在 [third_party/OpenRAM-LICENSE.txt](third_party/OpenRAM-LICENSE.txt)，子模块中也保留其原始许可及各文件版权声明。

`study/probe_source.py` 和 `study/audit_characterizer.py` 动态执行固定上游版本的选定方法，用于源码行为研究。`study/results/study_256x32_*.v` 由 OpenRAM 的行为模型 writer 输出；相关模板的第三方来源为上述 OpenRAM，许可文本随本仓库保留。这些生成模型未经过电路或 HDL 仿真验证。

研究文档中的布局图由 `study/draw_floorplan.py` 依据源码坐标关系绘制，不是上游生成的 GDS，也不是硅片测量数据。绘图使用操作系统提供的字体；仓库不包含字体文件。
