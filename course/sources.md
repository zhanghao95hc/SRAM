# 课程资料与核查入口

案例固定于 OpenRAM 1.2.50，子模块提交 2f7b3866418ac1ce17ad959207a1489033d8c577。本文件内本地路径均相对于 SRAM 仓库根目录。来源用于讲解和再现，不能作为特定工艺的签核结论。

## 01  从一次错读理解静态存储器

- MIT 6.004 · SRAM、DRAM 与片上缓存 https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c14/c14s1/
- OpenRAM 行为模型 · 上升沿采样、写掩码与读输出 study/results/study_256x32_mux4.v
- 逻辑地址与物理行列映射 study/results/mux4_address_map.csv
- 读时序示意与测量口径 study/timing_diagrams.md

## 02  六个晶体管怎样保存一位

- UC Berkeley EECS 151 · SRAM cell operation and sizing https://www-inst.eecs.berkeley.edu/~eecs151/fa21/files/lectures/Lecture23-SRAM-1up.pdf
- MIT 6.004 · SRAM read and write https://computationstructures.org/videos/caches/lecture.pdf
- Grossar et al. · Read stability and write-ability analysis https://lirias.kuleuven.be/server/api/core/bitstreams/b678ddf6-09eb-46e7-a73d-8c876310fadb/content

## 03  如何测量单元的稳定性

- Grossar et al. · 静态噪声容限、N 曲线与写翻转点 https://lirias.kuleuven.be/server/api/core/bitstreams/b678ddf6-09eb-46e7-a73d-8c876310fadb/content
- Purdue ECE 559 · 两叶内接正方形法 https://engineering.purdue.edu/~vlsi/ECE559_Fall09/HW/HW6_Solution.pdf#page=6
- Dong, Li & Huang · SRAM Dynamic Stability: Theory, Variability and Analysis https://www.cecs.uci.edu/~papers/iccad08/PDFs/Papers/05C.1.pdf
- UC Berkeley EECS-2007-74 · 保持电压与待机漏电 https://www2.eecs.berkeley.edu/Pubs/TechRpts/2007/EECS-2007-74.html

## 04  读写解耦与低压设计

- Electronics 8(6), 611 · 8T 隔离读口与未选单元漏电 https://www.mdpi.com/2079-9292/8/6/611
- UC Berkeley · SRAM failure mechanisms，半选与可读性 https://escholarship.org/content/qt0qd1w5tr/qt0qd1w5tr.pdf#page=58
- UC eScholarship · §4.3，半选、辅助电路与可靠性 https://escholarship.org/content/qt21s900g6/qt21s900g6_noSplash_b589bdf12a18e571e9e17e8726522b01.pdf#page=96
- AMD UG573 · 双端口存储器按端口顺序定义同址行为的实例 https://docs.amd.com/r/en-US/ug573-ultrascale-memory-resources/Dual-Port-SRAM-Array-Operations
- Renesas AN-91 · 异步双口存储器仲裁 https://www.renesas.com/en/document/apn/91-most-commonly-asked-questions-about-async-dual-ports

## 05  从地址到物理列

- OpenRAM/compiler/sram.py:52
- OpenRAM/compiler/modules/sram_1bank.py:452-514,570-649,761-785
- OpenRAM/compiler/modules/bank.py:159-200,488-558
- OpenRAM/compiler/sram_config.py:77-150
- OpenRAM/compiler/modules/column_mux_array.py:100-122
- OpenRAM/compiler/modules/port_data.py:217-261
- OpenRAM/compiler/sram_factory.py:80-138
- OpenRAM/technology/sky130/tech/tech.py:16-18
- OpenRAM/technology/sky130/tech/tech_configs/tech_cypress_cell.py:36-63
- OpenRAM/technology/sky130/custom/sky130_replica_bitcell_array.py:29-31
- OpenRAM/macros/sram_configs/sky130_sram_1rw_tiny.py:29
- study/probe_source.py
- study/results/mux4_address_map.csv
- study/results/study_256x32_mux4_spares.v:6-37

## 06  让整行单元共享读写电路

- OpenRAM/compiler/modules/hierarchical_decoder.py:93-115
- OpenRAM/compiler/modules/port_address.py:159-231
- OpenRAM/compiler/modules/precharge.py:107-123
- OpenRAM/compiler/modules/column_mux.py:71-90
- OpenRAM/compiler/modules/column_mux_array.py:100-114
- OpenRAM/compiler/modules/port_data.py:293-417
- OpenRAM/technology/freepdk45/sp_lib/sense_amp.sp:2-15
- OpenRAM/technology/freepdk45/sp_lib/write_driver.sp:2-20
- OpenRAM/compiler/modules/write_mask_and_array.py:61-77
- study/results/study_256x32_mux4.v:61-74
- https://doi.org/10.1049/el.2016.1976

## 07  版图、互连与路径验证

- OpenRAM/compiler/modules/bank.py:198-246,364-416,717-744,811-839,919-973
- OpenRAM/compiler/modules/port_data.py:438-481
- OpenRAM/compiler/modules/sram_1bank.py:787-933,1220-1272
- OpenRAM/technology/sky130/custom/sky130_bitcell_array.py:28-73
- OpenRAM/compiler/modules/local_bitcell_array.py:78-98
- OpenRAM/compiler/modules/wordline_driver.py:43-65
- OpenRAM/compiler/modules/sense_amp_array.py:180-192
- OpenRAM/compiler/verify/magic.py:499-529
- study/layout_margin_lib.md
- https://faculty.sist.shanghaitech.edu.cn/faculty/zhoupq/Teaching/Spr18/Lectures/EE213-lec5.pdf#page=40

## 08  从时钟沿推导副本控制时序

- OpenRAM/compiler/options.py:84-90,219-221
- OpenRAM/compiler/modules/sram_1bank.py:570-650
- OpenRAM/compiler/modules/control_logic_base.py:216-250,290-323
- OpenRAM/compiler/modules/control_logic.py:97-122,194-220,235-244,270-282,303-338
- OpenRAM/compiler/modules/port_address.py:179-219
- OpenRAM/compiler/modules/replica_bitcell_array.py:219-221,293-311
- OpenRAM/compiler/modules/replica_column.py:88-107
- OpenRAM/compiler/modules/bank.py:364-373
- OpenRAM/compiler/modules/control_logic_delay.py:103-118,268-299,326-333,358-361,387-395,416-428
- OpenRAM/compiler/base/verilog.py:85-90,149-153,217-260
- study/timing_diagrams.md
- https://doi.org/10.1109/4.705359

## 09  读时序的两侧裕量

- study/timing_model.py
- study/results/timing_events.json
- study/timing_diagrams.md
- OpenRAM/compiler/modules/sense_amp_array.py:180-192
- Amrutur & Horowitz, A Replica Technique for Wordline and Sense Control in Low-Power SRAMs https://doi.org/10.1109/4.705359
- Variation-Tolerant SRAM Sense-Amplifier Timing Using Configurable Replica Bitlines https://users.ece.cmu.edu/~xinli/papers/2008_CICC_sram.pdf

## 10  有效写窗和周期恢复

- study/timing_diagrams.md
- study/timing_model.py
- OpenRAM/compiler/modules/control_logic.py:194-351
- OpenRAM/compiler/modules/port_data.py
- OpenRAM/compiler/modules/write_driver_array.py

## 11  单元仿真和阵列验证

- course/src/lab.py
- course/lab/cell_25f.sp
- course/lab/cell_50f.csv
- course/lab/cell_100f.json
- OpenRAM/technology/freepdk45/sp_lib/cell_1rw.sp
- OpenRAM/technology/freepdk45/models/tran_models/models_nom/NMOS_VTG.inc
- OpenRAM/technology/freepdk45/models/tran_models/models_nom/PMOS_VTG.inc
- ngspice https://ngspice.sourceforge.io/docs.html
- study/layout_margin_lib.md

## 12  快速而准确地生成 Liberty

- study/layout_margin_lib.md
- study/audit_characterizer.py
- study/results/characterizer_audit.json
- OpenRAM/compiler/characterizer/lib.py:86-171,544-568,658-685
- OpenRAM/compiler/characterizer/delay.py:1160-1165,1340-1346
- OpenRAM/compiler/characterizer/setup_hold.py:24-58,113-131,290
- OpenRAM/docs/source/characterization.md
- OpenRAM: An Open-Source Memory Compiler https://escholarship.org/uc/item/8x19c778
- OpenSTA https://github.com/The-OpenROAD-Project/OpenSTA

## 13  从工艺波动到整阵列良率

- study/layout_margin_lib.md §2
- https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/Archive/EECS-2008-182.pdf
- https://sites.utexas.edu/CRL/wp-content/uploads/sites/4417/2018/11/VLSI_SymP2-17_Aging_effects_8T_SRAM.pdf
- https://globals.ieice.org/en_publications/elex/10.1587/elex.21.20240524/_f
- https://pure.tue.nl/ws/files/3029899/638673.pdf
- https://www.osti.gov/servlets/purl/920126

## 14  存储器测试、修复与纠错

- https://onlinedocs.microchip.com/oxy/GUID-CC542DC7-9EE1-4C9E-8355-9E4DAC3D8704-en-US-4/GUID-E50F2012-AB0B-445B-BE32-3BC4A5A44E50.html
- https://ww1.microchip.com/downloads/en/AppNotes/00001799A.pdf
- https://iris.polito.it/bitstream/11583/1397450/1/2002-IEEEReliability-OnlineBISTR-Ram.pdf
- https://pages.cs.wisc.edu/~sinclair/courses/cs552/spring2022/handouts/lecture/cs552-spring22-lec10_Memory.pdf#page=52
- https://cfaed.tu-dresden.de/files/user/akumar/pdf/fpl2014d.pdf
- study/results/study_256x32_mux4_spares.v

## 15  从宏集成到交付和硅后回标

- https://openram.org/
- OpenRAM/compiler/sram.py:113–219
- study/results/study_256x32_mux4.v
- study/results/study_256x32_mux4_spares.v
- OpenRAM/compiler/characterizer/lib.py:397–439,544–557
- https://github.com/The-OpenROAD-Project/OpenSTA
- https://openroad-flow-scripts.readthedocs.io/en/latest/user/FlowVariables.html
- study/layout_margin_lib.md §3
- https://da.lib.kobe-u.ac.jp/da/kernel/90008144/90008144.pdf#page=9

## 16  系统权衡与综合设计评审

- https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html
- https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c14/c14s1/
- https://tnm.engin.umich.edu/wp-content/uploads/sites/353/2017/12/namK.pdf
- README.md
- study/probe_source.py
- study/results/mux4_address_map.csv
- study/timing_diagrams.md
- study/layout_margin_lib.md
- OpenRAM/technology/sky130/custom/sky130_replica_bitcell_array.py:29