# SRAM 系统学习与 OpenRAM 源码研究

本项目以开源工具和公开 PDK 为基础，逐步覆盖 SRAM 的电路、版图、时序、表征、验证、良率及 IP release。当前已进入 OpenRAM 中期研究，重点是外围与阵列组织、版图布局、远近端时序裕量，以及 Liberty 表征的速度和准确性。

研究对象固定为 OpenRAM **1.2.50**，提交 [`2f7b3866418ac1ce17ad959207a1489033d8c577`](https://github.com/VLSIDA/OpenRAM/tree/2f7b3866418ac1ce17ad959207a1489033d8c577)。[OpenRAM](OpenRAM) 以 Git 子模块收录，本仓库没有修改上游源码。

## SRAM 设计与验证双语视频课

全长 **1 小时 12 分 52 秒**，共 16 章、98 节。中文旁白配中英字幕，从 6T 单元讲到外围、阵列、版图、控制时序、Liberty 表征、测试、良率和交付。

[下载完整 MP4](https://media.githubusercontent.com/media/zhanghao95hc/SRAM/main/course/media/SRAM.mp4) · [下载离线课程包](https://media.githubusercontent.com/media/zhanghao95hc/SRAM/main/course/SRAM-course.zip) · [章节与实验说明](course/README.md) · [中英逐句讲稿](course/transcript.md)

解压离线包后打开 `course/index.html`，可按章节、公式或中英文台词定位视频。用 Git 克隆时请先安装 Git LFS。已有仓库可运行 `git lfs pull --include="course/media/SRAM.mp4"` 仅获取播放所需的成片。

第 11 章使用 ngspice 47 和 FreePDK45 标称模型完成了 [6T 单元仿真](course/lab)。近远端读写图使用无量纲教学参数。完整宏生成、整阵列 PEX、DRC/LVS、STA 和签核级 `.lib` 验证仍待开展。

## 当前分析总结

### 外围与阵列组织

- 顶层 `sram_1bank` 组织输入 DFF、控制器和 bank；bank 内组织数据阵列、行译码/WL driver、列译码以及预充、mux、SA、WD。
- 以 256 words × 32 bits、单 bank、4:1 列复用、不含 spare 的逻辑核心为例，核心为 64 行 × 128 列，地址低两位选列，其余位选行，`D[i] ↔ core[row][4*i + column_select]`。
- 预充位于列 mux 的阵列侧；SA 输入与 WD 输出并联于 mux 后同一对线上。固定 32-bit 字宽时，mux1/2/4 的 SA 和 WD 数量均为 32，不能把增加列复用比理解为进一步减少它们的数量。
- replica、dummy、边界和 strap 要另外计入。默认 SKY130 Cypress 分支存在数组奇偶约束；64×128 的无 spare 逻辑示意不是已验证可直接编译的完整物理配置。

### 版图与时序裕量

- 默认 port0 的行译码/WL driver 在左、数据外围在下；WL 远端在右，BL 对 SA/WD 的远端在上。右上角是候选关键点，还需覆盖四角、中央、结构边界、各 mux way 和不同译码/供电条件。
- RBL 跟踪部分工艺和负载变化，但不自动保证所有位置的读写裕量。应在实际 cell、SA、WD 和预充器的局部引脚测量。
- 读操作同时检查 SAE 开启时的差分及再生/输出剩余时间；写操作检查本地有效写窗口和 WD 释放后的稳定性；预充检查充电/均衡、非重叠及下一周期前的 RBL 复位。
- 默认控制由上升沿采样输入、低半周期访问；RBL 事件开启 SA 或关闭 WD，实际 WL 到下一上升沿关闭。首周期、idle 恢复和占空比需单独验证。

### Liberty 表征

正确工作流程是：冻结设计 → 提取所需 RC 条件 → SPICE 表征 → 组织查找表 → 写出 Liberty → 独立验收。

当前固定版本中发现的实现限制包括：默认只测一个地址和最高数据位；setup/hold 测独立 DFF且同一对象跨 PVT 复用结果；上升输出数据被下降输出数据覆盖；PEX 与 trim 同时开启可能测回 schematic trim；默认 PVT 不是全交叉组合；高低最小脉宽由最小周期除二得到。

因此，探索模型可以先用于架构筛选；用于 release 的模型还需要完善宏边界约束、位置/模式覆盖、两种输出极性、占空比及功耗语义，并与完整 PEX 和独立留出点对照。

## 阅读入口

| 文档或证据 | 内容 |
|---|---|
| [OpenRAM 源码研究](study/README.md) | 模块调用链、地址映射、外围连接、默认控制、技术分支与源码位置 |
| [版图、远近端裕量与 Liberty](study/layout_margin_lib.md) | 布局路径、可测裕量定义、表征限制及提速方法 |
| [读写时序图与读图说明](study/timing_diagrams.md) | 控制器、近远端局部波形、读写窗口和恢复裕量的示意 |
| [源码方法探查结果](study/results/source_probe.json) | 四种组织、源码索引及归一化 SHA256 |
| [Characterizer 控制流探查](study/results/characterizer_audit.json) | 跨 corner 复用、极性覆盖、默认 corner 选择及异常的独立复现 |
| [地址映射表](study/results/mux4_address_map.csv) | mux4 的 8,192 个逻辑 bit 到核心坐标的映射 |

![单端口相对布局与远近端](study/results/floorplan_near_far.png)

该图依据源码绘制，不是实际 GDS，尺寸不按比例。

## 克隆与复现

```sh
git clone --recurse-submodules https://github.com/zhanghao95hc/SRAM.git
cd SRAM
```

已有未初始化子模块的 checkout 可运行：

```sh
git submodule update --init --recursive
```

两个源码探查仅需 Python 标准库和 Git，无需安装 PDK 或 EDA 工具。在仓库根目录运行：

```sh
uv run --no-project python study/probe_source.py
uv run --no-project python study/audit_characterizer.py
```

也可使用本机 Python 3.10 或更新版本直接运行相同脚本。脚本通过 AST 载入固定版本的上游方法，跳过 EDA 导入和初始化；前者检查 4 种组织、共 32,768 个映射并调用原始行为模型 writer，后者使用 spy 和合成哨兵值检查控制流。生成的 Verilog 未进行 HDL 仿真；合成数值不是 SRAM 性能数据。

重画布局示意需要 Pillow 和可用的中文字体：

```sh
uv run --no-project --with pillow python study/draw_floorplan.py
```

没有自动识别到中文字体时，按脚本提示使用 `--font` 指定字体文件。字体不会随仓库分发。

## 后续实践顺序

1. 搭建固定版本的 Linux/WSL2 或容器工具链，记录 PDK、提取规则和仿真器版本。
2. 选定相容的 SKY130 宏配置，明确技术分支、spares 和外部接口，生成实际网表与布局。
3. 建立后仿真裕量平台，输出逐位置、逐操作的读写/预充/恢复 margin 表。
4. 完善 characterizer，进行真实 PEX 表征、独立误差检查及数字集成验证。
5. 扩展统计失配、缺陷模型、MBIST、修复/ECC 和可靠性分析。
6. 建立带版本、校验值、复现配置和验收证据的 SRAM IP release。

长期范围包括 6T 单元评估、外围、阵列、物理验证、模型交付和良率；当前阶段以前述中期研究为起点，不重复基础单元训练。真实流片和硅后量产结论需要后续工艺及实测证据。

## 第三方来源

OpenRAM 的源码及相关生成模型来源遵循上游 BSD-3-Clause 许可。版权、来源和完整许可文本见 [第三方说明](THIRD_PARTY_NOTICES.md)及 [OpenRAM 许可](third_party/OpenRAM-LICENSE.txt)。
