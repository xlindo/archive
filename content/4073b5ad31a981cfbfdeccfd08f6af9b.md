---
title: AI × EDA｜ChipAgents 扩展全栈 IC-star，回顾商用 AI EDA 产品史
date: '2026-10-28'
channels:
- AI
tags:
- AI × EDA
- 日报
url: /articles/4073b5ad31a981cfbfdeccfd08f6af9b/
---

覆盖时段：2026-10-27 09:00 至 2026-10-28 09:00（北京时间）

## 要点

1. **ChipAgents 全栈 Agentic AI 扩展至数字与模拟芯片设计**（2026-10-27，BusinessWire 官方稿）：以 IC-star 芯片神经引擎统一数字与模拟流程，覆盖规格分析、RTL、验证、模拟版图生成与物理验证；并扩大与 NVIDIA 的 Nemotron 微调合作，厂商称已有 200 余家半导体企业部署。
2. **ChipNexus NEX Analog Agent 现已可用**（2026-10-27，BusinessWire 官方稿）：模拟 EDA agent 直接跑在客户已有的 Cadence Virtuoso、Spectre 与 Siemens Calibre 流程上，一次对话内完成原理图编辑、仿真与 DRC/LVS 检查，并按工具证据区分成功/未达标/未能运行。
3. **Harmonic 将 Aristotle 模型扩展至软件与芯片设计验证**（2026-10-27，路透社）：以数学证明为核心的 Aristotle 模型从数学证明扩展到 C 软件验证与 Verilog 芯片设计验证；属新进入者的能力宣布，验证效果未经独立基准证实。
4. **学术补报四篇**：近最优 SoC 布图规划（SDP+ALM+SOCP 三阶段解析框架）、扩散式能量引导宏布局 EGGPlacer、模拟电路移植基准 AnalogPortBench、可微分 FPGA 布线框架 DiffRouter，v1 提交日期分别为 2026-10-25、2026-10-22、2026-10-21、2026-10-24。
5. **开源生态 30 余项合入**：OpenROAD 3D IC IR-drop 分析与增量布线修复等 6 项；Yosys 跨平台网表一致性与 LUT 映射修复等 7 项；Verilator 回归回滚与语义修复等 7 项；CIRCT 形式验证使能语义修复等 3 项；另有 Slang 19 项直接提交修复、cocotb 与 Icarus 各一批修复；ORFS、ABC、nextpnr 等本期无实质动态。

---

## 产业动态

### Harmonic 将 Aristotle 模型扩展至软件与芯片设计验证

路透社 2026-10-27 报道，Robinhood 首席执行官 Vlad Tenev 联合创立的 AI 初创公司 Harmonic 当日宣布，其 Aristotle 模型从数学证明扩展到软件与芯片设计验证：可验证 C 语言软件与 Verilog 芯片设计。公司称其技术近期用于发现 PHP 严重漏洞，并称美国聚变实验室 DIII-D 用其在 4 小时内从一篇论文与 254 词提示重建了部分反应堆控制软件。Harmonic 由 NVIDIA 风投部门、Sequoia 与 Ribbit Capital 支持，去年 11 月一轮融资 1.2 亿美元、估值 14.5 亿美元。

证据方面需要留意：未找到 Harmonic 官方新闻稿原文，本条以路透社 2026-10-27 报道日期为准；Aristotle 的 Verilog 验证覆盖范围、基准与证明边界均未披露，DIII-D 案例为公司方说法，未经独立验证；「能验证 Verilog」不等于已验证生产芯片。

**为什么重要**：这是「数学证明式验证」路线首次公开瞄准 Verilog 设计验证。若其「以证明减少幻觉」的定位成立，验证工程师可把 Aristotle 视为一种「可验证的推理层」，用于补充而非替代仿真与形式化验证；但目前它仍是能力宣布，不是已集成进 EDA 流程、可采购验证的产品。

来源：[https://srnnews.com/robinhood-ceos-ai-startup-harmonic-expands-into-software-chip-design-verification/](https://srnnews.com/robinhood-ceos-ai-startup-harmonic-expands-into-software-chip-design-verification/)

### 其他动态

- **TetraMem MLX300**：BusinessWire 2026-10-27 官方稿称，TetraMem 用 Synopsys Cloud 流片 12nm RRAM 模拟存内计算 AI SoC MLX300；「数周→数分钟、仿真快 3 倍、50–80 TOPS/W 目标值」均为厂商声称。主角为 AI 芯片公司而非 EDA 新品。
- **NVIDIA × Oracle Vera Rubin**：OCI 可用，属 AI 算力基础设施，与芯片设计流程无直接关系。
- **Siemens EDA 区域渠道**：授权 Penta Global 为孟加拉国分销商，核心授权动作在 9 月 24 日，属区域渠道新闻。
- Cadence Maestro（2026-10-26）与 Q3 财报在 10-27 的转载均为已报道事件的二次报道；Synopsys GTC Berlin 官方稿正文日期为 2026-10-21，10-26 的 Futurum 文章为二次分析。
- Cadence、Synopsys、Siemens EDA、NVIDIA、Ansys、Keysight、Google/DeepMind 官方新闻室本期均无新的 AI EDA 核心稿件。

---

## 学术研究

本期四篇均为补报，v1 提交日期分别为 2026-10-21、2026-10-22、2026-10-24、2026-10-25。以下数字均为作者报告，未经独立复现。

### 近最优 SoC 布图规划：SDP + ALM + SOCP 三阶段解析框架（v1 2026-10-25，补报）

Huang 等把带高度耦合复杂约束的现代 SoC 布图规划表述为约束优化问题，提出三阶段解析框架：两步半定规划（SDP）做非凸搜索空间的稳健初始化、可微目标与约束的增量增广拉格朗日方法（ALM）处理全局布图中的耦合约束、基于二阶锥规划（SOCP）的合法化严格保证可行性并进一步缩小面积。作者报告在 FloorSet 基准上满足全部约束且运行最快，相对最优方法线长与面积平均降低 90% 与 16%，距真值仅大 2% 与 1%。该降幅为作者在自有实验设置下的相对数字，不可泛化为所有 SoC 布图场景。

**为什么重要**：此前多目标优化常把约束松弛为目标，导致不可行解或质量退化；本工作把「约束必须满足」作为硬前提。复杂约束（热、电源、IO、模块形状耦合）场景下，解析框架仍可给出可合法化、可直接进入后续布局的结果，而不是仅输出需要人工修补的近似解。

[https://arxiv.org/abs/2610.34046](https://arxiv.org/abs/2610.34046)

### EGGPlacer：能量引导的扩散式芯片宏布局（v1 2026-10-22，补报）

Zhou 等提出 EGGPlacer：把解析布局反馈与可微热模型作为可组合能量，注入扩散式宏布局生成的反向扩散过程，无需重训底层生成模型；解析布局器作为在线物理响应模型，暴露标准单元分布与完整网表线长代理，热模型提供温度反馈。作者报告在公开布局基准上，混合尺寸 HPWL 与强解析式及学习式宏布局方法有竞争力，端到端评估中平均布线线长与峰值温度均为被评估方法中最低；评估方法集合未完全公开。

**为什么重要**：学习式宏布局长期只优化宏单元 HPWL，忽略标准单元连通性与热；本工作把「解析反馈 + 热反馈」变成扩散过程的能量项，意味着生成式布局可以同时兼顾线长与热，而不是事后靠热修复补救。其价值在于「生成 + 物理反馈」的闭环范式，而非单纯换一个生成模型。

[https://arxiv.org/abs/2610.33099](https://arxiv.org/abs/2610.33099)

### AnalogPortBench：模拟电路移植的 LLM 基准（v1 2026-10-21，补报）

Rajabi 等提出 AnalogPortBench：54 个任务、10 个模拟电路（从电流镜到套筒式放大器），从 0.18μm 工艺移植到开源 SKY130 PDK；任务覆盖直接移植、降压、更难规格与不可行规格，每个可行任务均有经五个工艺角验证的参考设计。作者评估 6 个前沿 LLM 在两种推理级别、有无仿真反馈下的表现，结论是模型能移植简单电路，但很少能重设计裕量敏感的放大器、很少识别不可行规格，仿真反馈带来的收益大于多采样或多推理。基准与代码已公开（GitHub 链接见摘要页）；各模型的具体得分与失败模式需读全文核对，结论限于 SKY130 与所选 10 个电路，不可泛化为所有工艺与模拟电路类型。

**为什么重要**：模拟电路移植是 AI 辅助模拟设计中最常见的真实任务之一，此前基准多为单工艺节点且假设规格可行；本基准把「不可行规格识别」与「多工艺角验证」纳入评估，直接对应模拟工程师最关心的「模型是否知道自己做不到」问题；其「仿真反馈 > 多采样」的结论也为 agent 式模拟设计指明了反馈优先级。

[https://arxiv.org/abs/2610.33088](https://arxiv.org/abs/2610.33088)

### DiffRouter：首个可微分、梯度式 FPGA 布线框架（v1 2026-10-24，补报）

Gao、Xiong、Wang 与 Pan 提出 DiffRouter：把布线提升到连续优化空间，用梯度下降做可微分全局布线（资源剪枝预处理 → 拉格朗日松弛的梯度优化 → 后处理映射为 UltraScale 合法布线解并完成详细布线）。作者报告在 FPGA 2024 布线竞赛基准上，比 RWRoute 快 5 倍以上、比 Vivado 快 2 倍、比学术界最优并行布线器 Potter 快 18%，同时关键路径线长有竞争力。另有 v2 修订于 2026-10-27，但摘要页未证明 v2 有何技术变化，本条按 v1 事件补报。

**为什么重要**：传统布线是逐网线串行 rip-up-reroute，天然难并行；本工作把「布线」变成「可微优化」，为 FPGA 布线器提供了一条与串行启发式完全不同的并行化路线。布线时间的数量级变化可能改变「布线-时序迭代」的节奏，前提是后处理映射不丢时序质量。

[https://arxiv.org/abs/2610.33510](https://arxiv.org/abs/2610.33510)

### 其他动态

- **两层 BGA 间整条存储总线的一次性精确布线规划**（2610.35601，v1 2026-10-26）：属 PCB 布线而非芯片 EDA，且非 AI 方法，未收录。
- 2026-10-26 提交的其余论文多为 FPGA 故障检测、微架构 DSE、AI 加速器、推理系统等相邻主题，未收录。
- 覆盖缺口：v1 提交于 2026-10-27 的论文尚未纳入本期，将在下期补查；[cs.AI](http://cs.AI)、cs.LG、cs.DC、[eess.SY](http://eess.SY) 等大类未逐条穷尽，关键词搜索未命中不等于无论文。

---

## 开源生态

以下均为已合并、尚未随版本发布的变更；合并时间为 UTC，北京时间为 UTC+8。

### 重点更新

**OpenROAD**

- **#11734：PSM 新增双 face-to-face 键合 chiplet 的 3D IR-drop/EM 分析**（合并 2026-10-27T12:58:37Z）：复用 2D 求解器并支持跨 chiplet 的 check\_power\_grid 与实例电压导出，属 3D IC 领域新增能力。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/11734](https://github.com/The-OpenROAD-Project/OpenROAD/pull/11734)
- **#12023：增量布线中 relief move 只保留平面走线长度在 1.25× 以内的移动、且每轮只重布真正拥塞的 net**（2026-10-27T21:46:59Z）：修掉 repair\_timing 后时序恶化问题。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12023](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12023)
- **#11952：从 odb 起步的增量布线先载入已有全局布线并计入占用**（2026-10-27T20:27:52Z）：修掉增量重布无视既有占用、拥塞图写不全的 bug，新增 incremental\_from\_odb 测试。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/11952](https://github.com/The-OpenROAD-Project/OpenROAD/pull/11952)
- **#11916：多比特单元 sizing 候选代价加入驱动电阻过滤、高扇出保护与理想时钟模式修正**（2026-10-27T23:39:35Z）：修次优 sizing/costing。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/11916](https://github.com/The-OpenROAD-Project/OpenROAD/pull/11916)
- **#12005：repair\_antennas -jumper\_only 在无可用 diode 时不再提前返回、改走 jumper 修复**（2026-10-27T13:04:52Z），并把两 flag 的互斥检查下沉到 C++ 层。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12005](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12005)
- **#11867：≤128 个 flop 的小规模 CPSAT 问题关闭 presolve、KMeans 迭代次数由 8/35 降为 4/15**（2026-10-27T23:46:41Z）：作者称零 QoR 影响下提速 15×。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/11867](https://github.com/The-OpenROAD-Project/OpenROAD/pull/11867)

**OpenSTA**

- **#443：上游同步合集 STA update 10/26**（合并 2026-10-27T15:31:31Z）：含 findClkedOutputPaths 对无路径 transition 写未初始化内存的修复、删除 pin 后清理时钟叶 pin 等；OpenROAD 侧随后以 #12022 跟进指针。[https://github.com/The-OpenROAD-Project/OpenSTA/pull/443](https://github.com/The-OpenROAD-Project/OpenSTA/pull/443)

**Yosys**

- **#6404：write\_xaiger 与 submod 产出与 libc++/libstdc++ 无关的同一 abc9 网表**（2026-10-27T21:56:21Z）：修掉 macOS 与 Linux 上因 std::sort 平局顺序不同而产出不同网表的问题（picorv32 例：2579 vs 2578 cells）。[https://github.com/YosysHQ/yosys/pull/6404](https://github.com/YosysHQ/yosys/pull/6404)
- **#6411：read\_aiger 修复 LUT 门数多时的指数级变慢**（2026-10-27T21:22:52Z）：ConstEvalAig 对已解析全部 SigBit 的门不再递归（701 门 LUT 场景）。[https://github.com/YosysHQ/yosys/pull/6411](https://github.com/YosysHQ/yosys/pull/6411)
- **#6407：修复 Xilinx 512x1 lutram 映射**（2026-10-28T00:04:41Z，即北京时间 10-28 08:04）。[https://github.com/YosysHQ/yosys/pull/6407](https://github.com/YosysHQ/yosys/pull/6407)
- **#6382：read\_verilog 把子作用域中赋值的位合并到当前作用域**（2026-10-27T21:56:21Z）。[https://github.com/YosysHQ/yosys/pull/6382](https://github.com/YosysHQ/yosys/pull/6382)
- **#6158：修复 Spartan-6 SDP BRAM 宽度映射**（2026-10-27T10:52:43Z）。[https://github.com/YosysHQ/yosys/pull/6158](https://github.com/YosysHQ/yosys/pull/6158)
- **#5738：opt\_expr 对双反相器折叠遵守 keep 属性**（2026-10-27T22:11:50Z）。[https://github.com/YosysHQ/yosys/pull/5738](https://github.com/YosysHQ/yosys/pull/5738)
- **#6049：修复 Gatemate CC\_FIFO\_40K 仿真模型在非 2 的幂次宽度下的错误**（2026-10-27T07:07:36Z）。[https://github.com/YosysHQ/yosys/pull/6049](https://github.com/YosysHQ/yosys/pull/6049)

**CIRCT**

- **#11388：Verif 方言 combine-assert-like 中按蕴含折叠使能**（2026-10-27T18:35:32Z，与 #11387 配对）。[https://github.com/llvm/circt/pull/11388](https://github.com/llvm/circt/pull/11388)
- **#11387：VerifToSMT 按蕴含处理 verif.assert/assume 的使能**（2026-10-27T18:32:45Z）：修掉 circt-bmc 对恒真断言误报 violation 的问题。[https://github.com/llvm/circt/pull/11387](https://github.com/llvm/circt/pull/11387)
- **#11379：HW 方言 HWAggregateToComb 支持 StructInjectOp**（2026-10-27T10:08:40Z）：补齐与 StructExtractOp 对称的缺失 pattern。[https://github.com/llvm/circt/pull/11379](https://github.com/llvm/circt/pull/11379)

**Verilator**

- **#8928：修复短路调用写输出参数的问题**（合并 2026-10-27T23:41:51Z；直接提交 9ec220b）。[https://github.com/verilator/verilator/pull/8928](https://github.com/verilator/verilator/pull/8928)
- **#8925：回滚 #8652 的时钟块输出经结构体赋值模式端口驱动修复**（2026-10-27T21:27:49Z）：因该修法会把 monitor-only 的被动接口实例也反转连接、导致 BLKANDNBLK 回归，属发布前重大回归修复。[https://github.com/verilator/verilator/pull/8925](https://github.com/verilator/verilator/pull/8925)
- **#8916：宽变量清零改内联 VL\_ZERO\_W**（2026-10-27T21:26:47Z）：热代码去掉不透明的 VL\_ZERO\_RESET\_W 调用，OpenTitan aes 实测 4 线程 1.14×（15.33s→13.43s）。[https://github.com/verilator/verilator/pull/8916](https://github.com/verilator/verilator/pull/8916)
- **#8911：always @(foo) 不再无条件在 time 0 触发**（2026-10-27T07:04:30Z）：改为 IEEE 语义（无真实变化不触发），--x-initial-edge 行为不变。[https://github.com/verilator/verilator/pull/8911](https://github.com/verilator/verilator/pull/8911)
- **#8904：有界队列赋值把 resize(N\_MaxSize-1) 改为 resize(N\_MaxSize)**（2026-10-27T02:47:40Z）：修掉丢一个元素的 bug 并补标准要求的 warning。[https://github.com/verilator/verilator/pull/8904](https://github.com/verilator/verilator/pull/8904)
- **#8766：按 IEEE 1800-2023 6.22.1(e) 重做预定义整型与向量类型的 type() 匹配**（2026-10-27T02:27:18Z）：区分标量 bit/logic 与 1-bit 向量 \[0:0\]、隔离 2-state/4-state 类型。[https://github.com/verilator/verilator/pull/8766](https://github.com/verilator/verilator/pull/8766)
- **直接提交 baed329：修复聚合值替换时的内部错误（issue #8923）**（2026-10-27T13:03:17Z）。[https://github.com/verilator/verilator/commit/baed329](https://github.com/verilator/verilator/commit/baed329)

**Slang**

- **直接提交批 19 项**（2026-10-27T01:05:23Z–01:07:14Z）：含 .name 端口连接诊断、$countdrivers 位选支持、复制结构体赋值模式逐成员类型转换、包导出校验、编译单元成员可见性、通配符导入端口连接、十进制字面量下划线解析、x/z 基索引 part-select 越界处理、两态向量越界 part-select、非定长字面量 x/z 扩展、字符串复制上限、foreach 跳过维度 crash、嵌套 type 算子、packed 端口切片步长、randsequence 分支选择、虚方法可见性降级、$bits 禁用于 real/union 等一批语义与 crash 修复，另含 CHANGELOG 汇总提交 e2d1021。[https://github.com/MikePopoloski/slang/commit/e2d1021](https://github.com/MikePopoloski/slang/commit/e2d1021)

**cocotb、Icarus Verilog**

- **cocotb #5880：LogicArray 转 int 时不再把首字符 -（即 don't-care 值）当作 Python 负号**（2026-10-27T17:09:18Z），改用拒绝前导 - 的 \_int\_from\_binstr，并按 COCOTB\_RESOLVE\_X 规则解析。[https://github.com/cocotb/cocotb/pull/5880](https://github.com/cocotb/cocotb/pull/5880)
- **Icarus #1666：无效维度的数组查询函数结果改为有符号**（2026-10-27T03:36:30Z）：避免算术右移高位补 0 而非补 X。[https://github.com/steveicarus/iverilog/pull/1666](https://github.com/steveicarus/iverilog/pull/1666)
- **Icarus #1664：vpiRealVal 取有符号整型表达式不再按无符号解释**（2026-10-27T03:36:14Z）：例：-1 不再打印为 4294967295。[https://github.com/steveicarus/iverilog/pull/1664](https://github.com/steveicarus/iverilog/pull/1664)
- **Icarus #1667：对未知 packed select 的 force 不再触发断言、concatenated release 中未知元不再跳过后续合法目标**（2026-10-27T03:35:58Z）。[https://github.com/steveicarus/iverilog/pull/1667](https://github.com/steveicarus/iverilog/pull/1667)
- **Icarus #1669：统一二态与四态向量的带进位加法实现**（2026-10-27T03:33:56Z）：1024-bit 四态减法快 41%、加法快 23%（9 次配对运行中位数，128-bit 基本持平）。[https://github.com/steveicarus/iverilog/pull/1669](https://github.com/steveicarus/iverilog/pull/1669)

### 其他动态

- OpenROAD #12022（STA 指针同步至 OpenSTA #443）；Yosys #6391（kernel autoidx 移入 TwinePool、hashidx\_ 移入 Design；作者自述除哈希重排外无功能变化，属确定性/并行化重构）；Icarus #1668（vvp 数组赋值模式输出加撇号）；cocotb #5878（依赖 bump，bot）。
- OpenROAD #12021/#12013/#12010/#12007 为 Gemini issue triage 工作流的修复与新增，属仓库自动化；Yosys 另有一批 Design 内核直接提交重构（mode flags 改枚举等），属内部重构，未逐项展开。
- OpenROAD-flow-scripts、ABC、nextpnr、librelane、chisel、verible 本期无实质合入。覆盖缺口：verible 的直接提交未逐条核查；ABC 本期无新提交，#593 的合并时间早于本期覆盖时段。

---

## 产品与开发者

### ChipAgents 扩展全栈 Agentic AI 至数字与模拟芯片设计

ChipAgents 2026-10-27 官方稿（13:00 UTC）宣布将其 AI 原生工程平台从数字设计扩展至数字与模拟全栈：以 IC-star 芯片神经引擎（设计本体上下文层、推理核心、多物理感知模型、模型路由）统一数字与模拟流程，覆盖规格分析、RTL、验证、模拟版图生成与物理验证；并扩大与 NVIDIA 的 Nemotron 微调合作，称后训练 Nemotron 模型在开放基准上可与前沿模型竞争、且在被评估的开源权重模型中性能与成本效率最佳。

官方稿列出的部署案例包括：Andes 处理器验证流程从 2–3 个月缩至约 3 周、eMemory 数据手册分析与验证 testbench 构建工作量约降 80%、Whalechip 根因分析从数天缩至每轮约 15–60 分钟并发现 4 个关键 bug。以上部署案例与性能对比均为厂商官方稿口径，未经独立验证；「200 余家半导体企业部署」为厂商自述的累计口径，未披露其中生产流程与试点流程的比例。本条与 2026-10-22 的 Rambus×ChipAgents 合作、10-14 的 ChipAgents×NVIDIA Build-A-Chip-Bench 为不同事件。

**为什么重要**：模拟设计是 agentic EDA 最难的一环（决策依赖电路行为、波形与物理权衡，无法只靠代码生成）；ChipAgents 把「物理感知模型 + 工具证据」作为模拟 agent 的底座，并明确「工程师保留需求与签核控制权」，这正是模拟 agent 能否进入生产流程的关键判断点。部署案例若属实，说明 agent 价值目前集中在验证与调试环节，而非全流程无人化。

来源：[https://www.businesswire.com/news/home/20261027979847/en/ChipAgents-Expands-Full-Stack-Agentic-AI-Across-Digital-and-Analog-Chip-Design](https://www.businesswire.com/news/home/20261027979847/en/ChipAgents-Expands-Full-Stack-Agentic-AI-Across-Digital-and-Analog-Chip-Design)

### ChipNexus NEX Analog Agent 现已可用

ChipNexus（前 Primis AI）2026-10-27 官方稿（13:00 UTC）宣布 NEX Analog Agent 现已可用：直接跑在客户已有的 Cadence Virtuoso、Spectre 仿真与 Siemens Calibre 流程上，可在一次对话内完成原理图编辑、仿真、DRC/LVS 检查，并按工具证据区分「成功 / 未达标 / 未能运行」，引入跨会话的已验证修复记忆。

可用性宣布本身为厂商官方稿口径，实际部署客户、成功率与覆盖的电路类型未在通稿中披露；与 ChipAgents 同日同为 BusinessWire 发布但属不同公司、不同产品。

**为什么重要**：模拟 agent 的稀缺品类：它不要求客户更换工具链或 PDK/许可证模式，而是以 agent 编排现有商用工具，这正是模拟设计团队最可能接受的落地形态；「按工具证据分级结果 + 已验证修复记忆」的设计，直接对应模拟调试中最耗时的「改了又错、错了又改」循环。

来源：[https://www.businesswire.com/news/home/20261027326629/en/](https://www.businesswire.com/news/home/20261027326629/en/)

### 其他动态

- **Modelithics Complete Library v26.5**（Cadence AWR，10-27）：常规模型库增补，无 AI 成分。
- **SECO Dragonwing IQ8 模组**：边缘 AI 硬件供货，与 EDA 工具无直接联系。
- 覆盖缺口：Hacker News 与 Product Hunt 的覆盖限于公开搜索结果，可能遗漏站内条目。

---

## 社区热议

本期社区渠道没有新的 AI×EDA 热点条目；Harmonic 事件属产业新闻，已在产业动态收录。

### 其他动态

- X 公开搜索未发现本期覆盖时段内的 AI×EDA 原帖；X 存在登录墙，时间线未能读到。
- Reddit 直接访问被域策略阻止，r/chipdesign、r/ECE、r/eda 等版块的当日帖子未能读到。
- Hacker News 上 Booley 开源 agentic 芯片设计 IDE 的帖子发表于本期覆盖时段之外。

---

## 本期小结

**模拟 agent 正在成为 agentic EDA 的第二战场**：ChipAgents 全栈扩展与 ChipNexus NEX Analog Agent 同日发布，加上 10-22 的 TACS-RF（agent 驱动 Virtuoso/Spectre/Calibre/EMX/HFSS）与本期 AnalogPortBench（模拟移植基准），说明 2026 年下半年的 agent 竞争已从数字 RTL/验证扩展到模拟电路——而模拟的胜负手不是模型更大，而是「工具证据分级 + 已验证修复记忆」这类工程化设计。

**验证环节仍是 agent 最先兑现价值的地方**：Harmonic 的 Aristotle（数学证明式验证）、ChipAgents 的验证/调试案例、ChipNexus 的「按工具证据分级」，三者共同指向同一结论——agent 的可信度来自可审计的工具裁判（仿真、DRC/LVS、形式化证明），而不是语言模型自述；没有工具裁判的 agent 输出只能视为假设生成器。

**开源流程的增量仍在「正确性与可观测性」**：OpenROAD 的 3D IR-drop 与增量布线修复、Yosys 的跨平台网表一致性、Verilator 的语义回归回滚、Slang 的 19 项语义修复批，说明开源实现流程的成熟度提升更多来自这类可回归的小步修复，而非单点大功能发布；Yosys #6404（跨平台同一网表）这类确定性修复，对 CI 可复现性的价值不亚于新功能。

---

## 历史回顾：商用 AI EDA 工具的产品史——从 [DSO.ai](http://DSO.ai) 到 Maestro

日报覆盖当日进展；本节每日深挖一个历史主题，补齐 2026 年 10 月 21 日日报开始之前的 AI × EDA 技术脉络。

### 核心结论

1. **商用 AI EDA 走了三段路**：2020–2023 年是「搜索式优化 + 全栈套件化」（[DSO.ai](http://DSO.ai)、Cerebrus、[Synopsys.ai](http://Synopsys.ai)）；2023–2025 年是「对话式 Copilot + 数据底座」（[Synopsys.ai](http://Synopsys.ai) Copilot、Cadence JedAI、Siemens Fuse EDA AI 系统）；2026 年是「Agent 编排 + 领域专用模型」（ChipStack、Fuse Agent、Autopilot/AgentEngineer、Maestro、GPT-Synopsys）。
2. **贯穿始终的硬约束没有变**：最终裁决权仍在签核引擎（时序、功耗、DRC、形式验证）手里，AI 只是搜索、建议与编排层；这一点正是区分「当时声称」与「后来共识」的标尺。
3. **2026 年的分叉本质是部署与数据主权**：Synopsys 选「前沿闭源模型 + 托管」（GPT-Synopsys）、Cadence 选「领域专用模型 + 客户自控部署」（Maestro）、Siemens 选「开放架构 + 多模型、多厂商工具编排」（Fuse）；短期内客户选型可能先看「数据能不能不出厂」，再看基准数字。
4. **RL 宏布局争议留下的遗产是信任机制**：2023 年之后的商用产品宣传普遍转向「工具在环 + 人工检查点 + 客户 engagements」的表述，不再轻易宣称「AI 全面击败人类/商用工具」；2026 年三家 Agent 产品的共同点（MCP、治理、审计、人工检查点）可以理解为对这次信任危机的工程回应。这是本节的解释性判断，非厂商自述。
5. **截至 2026-10-28，三家都处在同一阶段**：「Agent 平台已发布、全面 GA 尚未到来、客户以 engagements / early access 参与」；任何「Agent 已成主流生产流程」的说法都缺乏证据。

### 背景：传统路线的局限

传统 EDA 流程的痛点是：**设计空间巨大、工具链割裂、签核迭代昂贵**。一个先进节点 SoC 的实现要在时序、功耗、面积、DRC、可靠性之间权衡成千上万个流程参数与结构选择；人工调参依赖资深工程师的经验与试错，流程跑一次以小时甚至天计。AI 进入 EDA 的第一性问题从来不是「模型能不能画版图」，而是：**AI 能否在不破坏签核正确性的前提下，减少达到签核所需的迭代次数**。传统路线对此的回答是确定性优化（解析式布局、启发式搜索、基于规则的 ECO）与流程自动化（脚本、流程管理）；AI 路线的承诺则是：用学习到的模型替代部分启发式，用搜索替代人工试错，用自然语言替代脚本——但每一步都必须过签核这一关。商用产品史的全部剧情，都是围绕「AI 离签核引擎有多近」展开的。

### 时间线

**2020-03-11｜Synopsys **[**DSO.ai**](http://DSO.ai)**：第一个商用「自主 AI 设计」产品。** Synopsys 官方新闻稿称 [DSO.ai](http://DSO.ai)（Design Space Optimization AI）为「业界首个自主 AI 芯片设计应用」，灵感来自 DeepMind AlphaZero；当时状态为「部分合作伙伴精选部署，2020 下半年更广泛供货」。当时声称：三星 Foundry 高管在稿中称，[DSO.ai](http://DSO.ai) 在其环境中「系统性找到优于既往 PPA 的解，最快 3 天完成，而人工通常需多位专家一个多月实验」。后来共识：该 3 天 vs 1 个月为厂商新闻稿中的客户引言，未披露设计、工艺节点、基线流程与可复现方法，未经独立证实，不能当作通用倍数引用。可证实的后续刻度是 2023-02-07 Synopsys 称 [DSO.ai](http://DSO.ai) 达成首批 100 个商用 tape-out，并点名 STMicroelectronics、SK hynix；同时声称「生产率提升 3 倍以上、总功耗最多降低 25%」，仍是厂商汇总声称，未披露统计口径与对照基线。技术实质：[DSO.ai](http://DSO.ai) 是以真实 EDA 工具为 oracle 的大规模设计空间搜索（RL 驱动），不是脱离工具凭空生成版图——这也是它比纯生成式路线更早落地的关键。公开产品发布日是 2020-03-11，2019 年只能视为发布前研发期。来源：[https://news.synopsys.com/2020-03-11-Synopsys-Advances-State-of-the-Art-in-Electronic-Design-with-Revolutionary-Artificial-Intelligence-Technology](https://news.synopsys.com/2020-03-11-Synopsys-Advances-State-of-the-Art-in-Electronic-Design-with-Revolutionary-Artificial-Intelligence-Technology)

**2021-07-22｜Cadence Cerebrus：Cadence 的对位产品。** Cadence 官方通稿（Business Wire）发布 Cerebrus Intelligent Chip Explorer，定位为 ML 驱动的 RTL-to-signoff 流程探索工具，含强化 ML 与模型复用。当时声称「相对人工方法生产率最高提升 10 倍、PPA 最多改善 20%」，两个数字均带 up to，且无公开的命名设计对照，未经独立证实，不得去掉 up to 改写为平均值。后来结果：Cerebrus 没有像 [DSO.ai](http://DSO.ai) 那样公布「100 tape-out」式单一计数；它后来的可证实角色是成为 Cadence AI 组合的一部分（2026 年 Cadence 称其优化 AI 与助手产品合计用于 1000+ tape-out——该数字属于组合口径，不能归于 Cerebrus 或 ChipStack 单个产品）。来源：[https://www.businesswire.com/news/home/20210722005331/en/](https://www.businesswire.com/news/home/20210722005331/en/)

**2022-09-13｜Cadence JedAI：被低估的转折——从「单点工具」到「数据底座」。** Business Wire 通稿发布 Joint Enterprise Data and AI（JedAI）平台，统一 Verisium（验证）、Cerebrus（实现）、Optimality（系统优化）的数据与 AI。意义：这是商用路线第一次公开承认——没有跨工具、跨 run 的数据底座，就没有可迁移的模型；它为 2026 年的 Agent 编排埋了伏笔——Agent 需要的不是更大的模型，而是能读懂波形、覆盖率、时序/功耗报告与 RTL/netlist/SDC 的统一数据层。JedAI 本身不直接产生 PPA，它不是设计工具。来源：[https://www.businesswire.com/news/home/20220913005383/en/New-Cadence-Joint-Enterprise-Data-and-AI-Platform-Dramatically-Accelerates-AI-Driven-Chip-Design-Development](https://www.businesswire.com/news/home/20220913005383/en/New-Cadence-Joint-Enterprise-Data-and-AI-Platform-Dramatically-Accelerates-AI-Driven-Chip-Design-Development)

**2023-03-29｜**[**Synopsys.ai**](http://Synopsys.ai)**：从单品到「全栈套件」。** Synopsys 在 SNUG Silicon Valley 2023 发布 [Synopsys.ai](http://Synopsys.ai)，覆盖设计、验证、测试、制造全流程，并可上云。组成（功能层面为一手，[XSO.ai](http://XSO.ai) 命名为二手综述）：数字设计空间优化（[DSO.ai](http://DSO.ai)）、模拟设计自动化/跨工艺迁移、验证覆盖收敛与回归分析、自动测试生成、光刻模型加速；All About Circuits 等二手综述将其中几项对应为 [VSO.ai](http://VSO.ai)（验证）、[TSO.ai](http://TSO.ai)（测试），这些代号来自二手综述。后来结果：套件化本身是商业成功的标志（客户可以在一个采购框架内把 AI 扩到验证/测试），但各子项的独立效果没有公开的逐项独立审计，不宜把 [DSO.ai](http://DSO.ai) 的 100 tape-out 数字外推到整个套件。来源：[https://www.hpcwire.com/off-the-wire/synopsys-ai-unveiled-as-industrys-1st-full-stack-ai-driven-eda-suite-for-chipmakers/](https://www.hpcwire.com/off-the-wire/synopsys-ai-unveiled-as-industrys-1st-full-stack-ai-driven-eda-suite-for-chipmakers/)

**2023-11-15｜**[**Synopsys.ai**](http://Synopsys.ai)** Copilot：生成式 AI 正式进入 EDA 产品线。** Synopsys 官方新闻稿，与微软合作、基于 Azure OpenAI Service，定位为「对话智能」，帮助工程师在设计各阶段更快达到目标。关键区分：2023 年的 Copilot 是助手（copilot），不是自主执行者；它不声称自主跑完流程、自主 tape-out；把 2023 Copilot 写成「Agent」是时代错置。它的真正遗产是：把 LLM 接入 EDA 的合规路径（企业云、IP 隔离）先于 Agent 浪潮跑通了，这为 2026 年 GPT-Synopsys 的「OpenAI 托管 vs 客户自控」之争埋下伏笔。来源：[https://news.synopsys.com/2023-11-15-Synopsys-Announces-Synopsys-ai-Copilot,-Breakthrough-GenAI-Capability-to-Accelerate-Chip-Design](https://news.synopsys.com/2023-11-15-Synopsys-Announces-Synopsys-ai-Copilot,-Breakthrough-GenAI-Capability-to-Accelerate-Chip-Design)

**2025-06-23 → 2026-02-27 / 2026-03-16｜Siemens Fuse：最晚入场，但覆盖面最宽。** 2025-06-23（DAC 2025）：Siemens 官方新闻稿发布其「全新 EDA AI 系统」，强调生成式与 Agentic AI、安全、可定制与全流程集成。该稿的表述为「new EDA AI system」，「Fuse」品牌名在 2026-03-16 的 Agent 稿中才明确为承接它的系统名；因此稳妥的表述是「2025 年 DAC 亮相的 EDA AI 系统（后统称为 Fuse EDA AI 系统）」，Fuse 之名在 2025-06-23 当天是否已正式发布并无确证。2026-02-27：Siemens 发布 Questa One Agentic Toolkit（官方稿），面向验证规划、执行、调试与 RTL sign-off，初期为 early access。2026-03-16（GTC 2026）：Siemens 官方稿发布 Fuse EDA AI Agent，定位为「领域限定的自主 Agent」，跨 Catapult（RTL）、Questa One（验证）、Aprisa（布局布线）、Solido（定制）、Veloce（硬件辅助验证）、Calibre（DRC sign-off）、Innovator3D IC、Xpedition/HyperLynx（PCB）、Tessent（DFT）编排，支持 NVIDIA Agent Toolkit 与 Nemotron 模型、MCP 工具发现、主管-工人分层规划与人工检查点。截至 2026-10-28，Fuse Agent 的公开证据停留在发布 + 合作表态（三星存储、NVIDIA 在其芯片开发中使用 Fuse 的表态），没有公开的命名量产 tape-out 计数或独立 PPA 基准，属早期阶段，未经独立证实。来源：[https://news.siemens.com/en-us/siemens-fuse-eda-ai-agent/](https://news.siemens.com/en-us/siemens-fuse-eda-ai-agent/) ；[https://news.siemens.com/en-us/questa-one-agentic-ai-toolkit/](https://news.siemens.com/en-us/questa-one-agentic-ai-toolkit/)

**2026-02-10｜Cadence ChipStack AI Super Agent：Agent 路线的第一个前端产品化。** Cadence 官网新闻列表标注 2026-02-10；贸易媒体多在 2026-02-11 报道（时区/发稿差）。前史：Cadence 在 2025-11 收购初创公司 ChipStack，2026-02 推出首个同名产品；2026-04 CadenceLIVE 扩展为 ViraStack（定制/模拟）、InnoStack（数字实现与 sign-off）与 AgentStack（编排框架）；2026-06 Computex 宣布 ChipStack 升级到所谓 Level-5 自主（NVIDIA Nemotron + OpenShell 安全运行时），并称在 NVIDIA 的验证场景中「RTL 验证周期加速 40 倍以上、典型 5 周验证循环缩短到 1 天以内」。当时声称 vs 后来结果：首发声称前端设计与验证任务「最高 10 倍生产率」（up to + 厂商声称，未独立证实）；早期部署名单（Altera、NVIDIA、Qualcomm、Tenstorrent）为二手转述，未见各客户独立确认；Level-5 的「40 倍 / 5 周→1 天」同样是厂商在 NVIDIA 场景下的声称，且 Level-5 能力当时标注为「2026 下半年向 early-access 客户提供」；截至 2026-10-28，没有公开证据表明 Level-5 已成为默认生产流程。来源：[https://newsroom.cadence.com/press-releases/press-release-details/2026/Cadence-Unveils-Industrys-First-Fully-Autonomous-Virtual-Engineer-for-Chip-Design-06-01-2026/default.aspx](https://newsroom.cadence.com/press-releases/press-release-details/2026/Cadence-Unveils-Industrys-First-Fully-Autonomous-Virtual-Engineer-for-Chip-Design-06-01-2026/default.aspx)

**2026-09-28 → 2026-09-30 → 2026-10-26｜秋季收敛：三家在 1 个月内亮出「模型 + 平台」底牌。** 这三件事定义了截至 2026-10-28 的竞争格局：

- **2026-09-28｜Synopsys Autopilot + AgentEngineer**：官方稿称 AgentEngineer 为「跨验证、系统验证、实现、模拟、制造、仿真分析的长程领域 Agent 组合」，Autopilot 提供编排、技能、记忆、遥测与治理；声称「50+ 客户 engagements 进行中、2026 年底 GA」，并列出「验证收敛最快 50 倍、覆盖率 +20%、token 效率 2 倍」等演示结果；全部为厂商声称，GA 是计划而非已交付状态；命名客户表态（Intel、NVIDIA、Samsung、MediaTek、Fujitsu、AheadComputing）多为「合作验证中」的定性表述，不等于量产背书。来源：[https://news.synopsys.com/2026-09-28-Synopsys-Powers-Autonomous-Engineering-with-a-Broad-Portfolio-of-Long-Horizon-Agents-and-Autopilot-Platform?asPDF=1](https://news.synopsys.com/2026-09-28-Synopsys-Powers-Autonomous-Engineering-with-a-Broad-Portfolio-of-Long-Horizon-Agents-and-Autopilot-Platform?asPDF=1)
- **2026-09-30｜Synopsys × OpenAI：GPT-Synopsys**：多年战略合作，联合开发「会用 Synopsys EDA 工具的专用模型」，OpenAI 授权使用 Synopsys 工具做模型开发，收入分成、联合上市；未披露发布日期、定价、基准与命名客户；模型计划跑在 OpenAI 托管基础设施上。这不是一个已上架的产品，而是一个「在研模型 + 合作框架」。来源：[https://news.synopsys.com/2026-09-30-OpenAI-and-Synopsys-Announce-GPT-Synopsys-Frontier-Intelligence-to-Revolutionize-Chip-Design?asPDF=1](https://news.synopsys.com/2026-09-30-OpenAI-and-Synopsys-Announce-GPT-Synopsys-Frontier-Intelligence-to-Revolutionize-Chip-Design?asPDF=1)
- **2026-10-26｜Cadence Maestro**：Cadence 发布领域专用模型组合 Maestro，部分基于 NVIDIA 开源权重 Nemotron，并用 OpenShell 安全技术；客户可在 Cadence 云、公有云或自有数据中心内运行，并可在自有设计上微调；声称「相对通用模型质量最高 +30%、token 效率最高 5 倍」；两项数字均为厂商初期结果，未披露基准任务、样本量与质量定义，多家二手分析已明确指出这一点；早期接入为 2026-Q4 面向部分客户，不是全面 GA。来源：[https://srnnews.com/cadence-unveils-nvidia-backed-ai-models-that-chipmakers-can-run-in-house/](https://srnnews.com/cadence-unveils-nvidia-backed-ai-models-that-chipmakers-can-run-in-house/)

**插曲｜RL 宏布局争议：一段「当时声称 vs 后来共识」。** 这是本节不可回避的「反例」：Google 在 Nature（2021）发表 RL 宏布局方法，称可把「数天/数周」的布局缩短到「数小时」，并用于 TPU 等内部芯片。争议经过（双方观点并列，不选边）：批评方 Cheng 等与 Markov 的元分析（2023–2024，arXiv）称在公开基准与更少算力下无法复现优势，商用工具与模拟退火表现更好；Nature 曾加编者注并展开调查，原 News & Views 评论作者撤回了赞誉性评论。辩护方 Goldie、Mirhoseini 等在 2024 年 arXiv 回应《That Chip Has Sailed》中称批评方遗漏预训练、使用算力不足、未按原始方法调参；Google 方面称方法已开源（Circuit Training，2022）并用于 Axion 等内部芯片。截至 2026-10-28 的共识表述：「该方法的优越性在公开基准上仍未达成独立的、可复现的共识；它在 Google 内部生产中的使用本身，不能等同于在公开比较中击败当时的最佳方法。」既不能说「已被证伪」，也不能说「已被证实」。对商用史的启示：正因为这次争议，2023 年之后的商用产品在宣传上普遍转向「工具在环 + 人工检查点 + 客户 engagements」的表述，而不再轻易宣称「AI 全面击败人类/商用工具」（本节的解释性判断，非厂商自述）。来源：[https://arxiv.org/html/2306.09633v8](https://arxiv.org/html/2306.09633v8) ；[https://arxiv.org/html/2411.10053v1](https://arxiv.org/html/2411.10053v1)

### 方法对比

| 路线 | 代表产品 | AI 在回路中的位置 | 可验证性 | 主要风险 |
| --- | --- | --- | --- | --- |
| RL / 搜索式优化 | [DSO.ai](http://DSO.ai)（2020）、Cerebrus（2021） | 搜索工具参数与流程组合；真实 EDA 工具跑出 PPA 后打分 | 最高：PPA 可复测，但厂商「up to」口径不透明 | 算力成本高；迁移依赖历史数据与模型复用 |
| 数据底座 + 代理模型 | JedAI（2022）、各家时序/功耗预测 | 用历史 run 数据训练预测模型，指导搜索与验证优先级 | 中：预测误差可度量，但与最终 signoff 仍有 gap | 数据孤岛、跨工艺/跨设计泛化差 |
| LLM Copilot / RAG | [Synopsys.ai](http://Synopsys.ai) Copilot（2023）、Fuse EDA AI 系统（2025） | 自然语言问答、文档与命令知识检索、流程建议 | 低–中：回答可查来源，但设计建议仍需人工核 | 幻觉、IP 外泄、上下文饱和 |
| LLM Agent 编排工具 | ChipStack（2026-02）、Fuse Agent（2026-03）、Autopilot/AgentEngineer（2026-09） | 多 Agent 规划→调工具→读结果→迭代；signoff 引擎做最终裁决 | 中：每步工具结果可审计，但长程成功率无公开基准 | 长程漂移、错误累积、责任归属（谁为一次错误 tape-out 负责） |
| 领域专用基础模型 | Maestro（2026-10）、GPT-Synopsys（2026-09，在研） | 模型本身被训练/微调为「会用 EDA 工具的工程师」 | 目前最低：无公开可复现基准 | 训练数据 IP、托管 vs 自控、厂商锁定 |

**一句话方法论结论**：商业史证明的不是「模型越大越好」，而是「离 signoff 引擎越近、每步可验证的 AI 越早落地」。[DSO.ai/Cerebrus](http://DSO.ai/Cerebrus) 赢在工具在环；Copilot 赢在低风险切入；Agent 的成败将取决于它能否把「长程自主」拆成「每步可审计、可回滚、可人工接管」的工程形态，而不是自主等级的营销数字（Level-5 之类）。

### 商业产品与工具进展

| 厂商 | 可证实状态 | 不可证实 / 仅计划 |
| --- | --- | --- |
| Synopsys | [DSO.ai](http://DSO.ai) 有 100 商用 tape-out 计数（2023-02，厂商口径）；[Synopsys.ai](http://Synopsys.ai) 为在售套件；Copilot 为已发布能力；Autopilot/AgentEngineer 已发布 | Autopilot GA（计划 2026 年底）；GPT-Synopsys 发布日期、定价、基准（均未披露）；50+ engagements 的具体客户与成功率 |
| Cadence | Cerebrus、JedAI、Verisium 为在售组合；ChipStack 2026-02 发布并进入 early access；2026-04 扩展 Agent 组合；Maestro 2026-10-26 发布 | ChipStack 的量产 tape-out 计数（未见单品计数）；Level-5 全面生产可用性（标注 2026-H2 early access）；Maestro 的 +30%/5× 基准细节 |
| Siemens | Fuse EDA AI 系统（2025）与 Fuse Agent（2026-03）、Questa One Agentic Toolkit（2026-02 early access）均已发布 | Fuse Agent 的量产计数与独立 PPA 基准；自验证长程 Agent 的 GA 时间 |

**总判断**：截至 2026-10-28，三家都处在「Agent 平台已发布、全面 GA 尚未到来、客户以 engagements / early access 参与」的同一阶段。任何「Agent 已成主流生产流程」的说法都缺乏证据。

### 开源与实践路线

以下为建议方案，尚未实际运行、未产生实验数据；建议实验不等于已经运行实验。

**目标**：检验 2026 年 Agent 声称——要求厂商提供三样东西：(1) 基线流程与设计清单，(2) 成功/失败的完整 run 记录而非 cherry-picked 案例，(3) 在客户自有设计上的复测协议；缺任何一样，都应按「未独立证实」处理。

**可复现的对照组**：OpenROAD 完整 RTL-to-GDS 流程（Yosys 综合 → RePlAce 全局布局 → TritonRoute 详细布线 → OpenSTA 时序分析），宏布局有退火式 MacroPlacer 与层次化 RTL-MP；DREAMPlace 提供 GPU 加速的解析式布局研究基线；Google 开源的 Circuit Training（2022）是研究 RL 宏布局的起点，但复现争议本身说明：只跑 quick-start 的单测例不等于复现 Nature 论文。**不可复现的部分**：三大厂商的 signoff 引擎、先进工艺 PDK 与真实量产设计数据均不公开；因此开源路径能复现「方法」，不能复现「厂商声称的 PPA 数字」；LLM Agent 的开源复现同样受限：没有闭源工具 API 与私有设计语料，只能在 OpenROAD/Yosys 等开放工具上做「缩小版 Agent」。

**最小验证实验**：选一个 ORFS 自带小设计（如 gcd 量级）在 SKY130 上跑通全流程，记录基线 PPA 与签核报告；再用一个开源 agent 框架（如 openroad-mcp 类工具接入）在同一流程上做「布局参数搜索 + 时序报告反馈」闭环，对比达到同一 WNS 所需的迭代次数与总时间；判定标准不是「AI 更快」，而是「同一基线、同一签核标准下，AI 流程是否稳定地省时间且不丢 PPA」，并完整记录失败 run。

### 工程判断与待追踪问题

**工程判断：**

1. 商用 AI EDA 的主线不是模型竞赛，而是「谁先把 AI 变成可审计的工程流程」——从 [DSO.ai](http://DSO.ai) 的搜索，到 JedAI 的数据层，再到 2026 年的 Agent 编排与治理，是一条连续的工程化线索。
2. 2026 年的分叉本质是部署与数据主权：托管前沿模型（GPT-Synopsys）vs 自控领域模型（Maestro）vs 开放多厂商编排（Fuse）；短期内客户选型可能先看「数据能不能不出厂」，再看基准数字。
3. 所有「10 倍、40 倍、50 倍」数字在去掉 up to、限定场景与厂商口径后，真实可比的只剩一个问题：同一设计、同一基线、同一签核标准下，AI 流程是否稳定地省时间且不丢 PPA——目前公开材料回答不了这个问题。
4. 对开源社区而言，2026 年的机会不在复制 Maestro/GPT-Synopsys，而在把 Agent 编排、MCP 工具接入与可审计 run 记录做成开放标准，让任何工具（包括 OpenROAD）都能被 Agent 安全调用。

**待追踪问题：**

1. Synopsys Autopilot 是否如期在 2026 年底 GA？GA 后有无命名客户的生产案例与可复测数据？
2. GPT-Synopsys 的首个公开基准、定价与托管/自控细节何时披露？客户设计数据「不用于训练」的承诺如何审计？
3. Cadence Maestro Q4 early access 的客户反馈与基准细节是否公开？「5× token 效率」换算成总工作流成本是多少？
4. Cadence Level-5 ChipStack 在 2026-H2 early access 后，是否有超出 NVIDIA 单一场景的生产证据？
5. Siemens Fuse Agent 与 Questa One Agentic Toolkit 从 early access 走向 GA 的时间表与命名客户案例？

### 说明

- 历史年份跨度：2019–2026（以产品发布日为准，2019 仅为 [DSO.ai](http://DSO.ai) 发布前研发期）；状态截至 2026-10-28。
- 没有任何一项 PPA/生产率数字经过独立第三方审计，所有倍数均保留 up to / 厂商声称限定。
- 未查到 [DSO.ai/Cerebrus](http://DSO.ai/Cerebrus) 的逐客户、逐工艺公开对照表，ChipStack/Fuse Agent/Autopilot 的单品量产 tape-out 计数，以及 Maestro/GPT-Synopsys 的可复现基准。
- 2025-06-23 Siemens 稿中「Fuse」品牌名的首次出现时间未完全确证，已作保守表述；Cadence ChipStack 的 02-10/02-11 日期差为发稿时区差，不影响事实。
- [Synopsys.ai](http://Synopsys.ai) 套件内 [VSO.ai/TSO.ai](http://VSO.ai/TSO.ai) 等代号来自二手综述，引用时已注明。
- RL 宏布局争议的双方观点均引自公开论文，维基百科仅用于梳理时间线，不作事实终裁。
- 上节最小验证实验仅为建议方案，未运行、无数据，不构成已验证结论。
