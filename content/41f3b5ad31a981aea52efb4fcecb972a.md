---
title: AI × EDA｜SiliconGym 与 Meta-RTL 补报，回顾片上网络 NoC 优化
date: '2026-11-21'
channels:
- AI
tags:
- AI × EDA
- 日报
url: /articles/41f3b5ad31a981aea52efb4fcecb972a/
---

覆盖时段：2026-11-20 09:00 至 2026-11-21 09:00（北京时间）

## 要点

1. **学术**：13 篇论文主题高度收敛在「agentic EDA 的基础设施与可信度」。SiliconGym 是首个跨任务、跨工具链的 agentic EDA 强化学习环境；Meta-RTL 把 agent harness 本身变成可演化对象；BOOMerang（RTL 与 gem5 双向翻译，2 天建模、IPC 误差 \<3%）与 MiracleGro（自主改进 BOOM 核，IPC +85%、壁钟加速 2.34×）是同一团队的姊妹工作；ReLay 把模拟版图从「手写库」推向「从既有版图自动长库」。
2. **验证可信度**：三篇工作指向同一结论——agent 生成的验证资产本身需要被验证。FIPS-to-FPGA 的既有仿真门仅杀死 399 个变异体中的 76 个；Verify the Verifier 确认 41 个逃过 UVM scoreboard 的缺陷；GRODE-RTL 让非局部 RTL 故障修复 pass@1 提升 16.7%–26.7%。
3. **产业**：AidaChip 发布多玩家 AI 原生芯片开发平台，以共享意图、知识与执行状态减少跨学科交接失齐，定于 2027 年 1 月商业化；尚无任何性能数据披露。
4. **开源**：Slang v12.2 正式发布；Verilator 15 项合并以约束求解与 SVA 语义修复为主；Icarus 标量时序检查系列再续 9 个 PR；ABC 的 sprove 与 PDR 求解器大幅同步；Yosys proc\_dlatch 两连；UHDM 升至 v1.89。
5. **产品与社区**：coding agent 在 AWS F2 FPGA 上跑通 LLM 推理的手记将速度从 6.43 tok/s 提升至 213.13 tok/s；Claude Opus 5.5 设计的 AM/FM 收音机 PCB 实测中 FM 约收到一半频段、AM 部分未通。

---

## 产业动态

### AidaChip 发布多玩家 AI 原生芯片开发平台

AidaChip（2025 年成立，Santa Clara；创始人 Khaled Alashmouny，前 Apple 模拟/混合信号设计负责人）于 2026 年 11 月 20 日宣布多玩家 AI 原生芯片开发平台，覆盖从架构到量产的全部硅片角色。平台由意图引擎、知识引擎、执行引擎构成，Aida-Agents 以共享记忆驱动既有 EDA 工具：意图引擎保持需求与决策对各学科可见，知识引擎跨团队共享记忆与查询，执行引擎监控里程碑门控与受控规格变更。厂商称平台已在一家未具名的 Tier 1 半导体公司投入使用，另有三个试点项目在 beta 测试；商业化定于 2027 年 1 月，按工程师年费许可。SemiWiki 同日刊载了 Daniel Nenni 对创始人的 CEO 访谈。

它的切入点不是单个 agent 更强，而是跨学科交接失齐。厂商引述 2026 年 Siemens EDA 与 Wilson Research Group 功能验证研究「IC/ASIC 首次流片成功率仅 5%（2024 年为 14%）」为论据，主张用共享意图、知识与执行状态减少后期才发现的规格漂移与返工。

需要留意证据强度：目前没有官方新闻稿原文，官方产品页未注明日期；Tier 1 客户未具名，三个试点无任何性能数据披露；「5% 首次流片成功率」为 Siemens/Wilson 研究的二手引用数字；发布时间仅精确到日。

**为什么重要**：与「单个 agent 写 RTL」路线不同，这是「跨学科对齐」路线。若试点数据成立，对大型 SoC 项目的交接风险有直接意义；但目前它只是一次宣布，价值要看 2027 年 1 月商业化后试点是否披露可核验的返工率或流片成功率数据。

来源：[https://wisevoter.com/world/2026/11/20/aidachip-ai-native-chip-development-platform](https://wisevoter.com/world/2026/11/20/aidachip-ai-native-chip-development-platform) ；官方产品页：[https://aidachip.com/blog/curiosity-empathy-imagination-chip-design](https://aidachip.com/blog/curiosity-empathy-imagination-chip-design)

### 其他动态

- **Anthropic 424B4 招股书与 IPO 交割**：资本事件，无 EDA 技术内容。424B4（登记号 333-299633/333-300148，CIK 0002130357，accession 0001628280-26-074944）招股书落款 2026 年 11 月 18 日、11 月 19 日提交，\$83.00/股、9.8 亿股 Class A，总额 \$813.4 亿，交割约 11 月 20 日；承销商 1.47 亿股超额配售全部行使，总计 11.27 亿股、毛募资约 \$935 亿，另向 AMD、Broadcom、Google、Micron、Microsoft、NVIDIA、TSMC Partners 同步私募 3.13 亿股 Class N、\$260 亿。全文是否新增芯片设计相关内容尚未确认，不宜下结论。
- **Moores Lab 排行榜口径矛盾**：排行榜页最新抓取共 13 行（榜首 AXI4-Lite to APB3 Bridge 94.1%，Andy Howe；新增人名 Brad K、Ravi S、Dinesh Modi），与此前记录的「参赛 38、维度 245」对不上；首页实时计数目前无法确认，口径问题仍未解决。
- **Mythos 在 AMD MI355X 上的说法**：一篇文章称 Mythos 把「处理 prompt 所需时间从六到十二个月缩短到三天」，无来源链接、语义不通，疑似聚合改写失真，不宜作为 Mythos 用于芯片设计的证据。
- **Keysight Q4 FY2026 财报**：Q4 营收 \$19.94 亿（+41%）、订单 \$23.39 亿（+53%），全年营收 \$71.57 亿，增长由 AI 基础设施测试需求驱动，AI 业务订单约为上年 2.5 倍；无 EDA/AI 设计工具新品内容。
- **Siemens HyperLynx Agentic Toolkit**（官方博客 2026 年 11 月 9 日、官方稿 11 月 11 日）：基于 HyperLynx 的领域 agent 加物理 SI/PI 仿真，自然语言定义验证目标，SerDes/DDR/SI/PI 专项 agent 协调执行仿真与结果调查，2026 年 Q4 向精选客户 early availability，GA 待定。
- **ICCAD 2026 官方获奖名单**：会议已于 2026 年 11 月 8–12 日结束，官方 awards 页仍只有标题与会场地址，名单未公布。
- **HyperS2C HyperHybrid**：后续无进展，仅见 11 月 15 日报道转载，无官方发布稿、工具可用性、客户采用或对比数据。
- **Mistral × NVIDIA**：公开基准/数据集仍未发布，仅见 10 月 21 日合作宣布的复述，均为「已承诺、未定日期、无结果」。
- **Synopsys Autopilot**：GA 仍为「计划 2026 年底」，无 GA 宣布。
- **Cadence Maestro**：early access 仍无客户反馈。
- **ChipNexus NEX Analog Agent**：仍无部署客户与成功率披露。
- Cadence、Synopsys、Siemens EDA、NVIDIA、Google/DeepMind、Ansys、Flexcompute、ChipAgents 等本期无其他新的一手披露；Google/DeepMind 方向无 AI×EDA 新动态。

---

## 学术研究

本期收录 13 篇论文，v1 均为 2026 年 11 月 19 日；11 月 20 日提交的论文尚未公告，将于后续公告后补报。以下数字均为作者报告，未经独立复现。

### ReLay：双向版图-代码翻译与库演化，可复用的跨 PDK 模拟设计（v1 2026-11-19）

ReLay 是双向版图-代码翻译框架：从已有版图反推生成器程序，实现跨 PDK 移植与参数化尺寸调整；复现程序中反复出现的构造被提升为库函数，库随版图积累而演化。作者同时发布首个版图-代码基准：27 个电路族、3 个开源 PDK 的 1,050 幅手绘版图，从 primitive cell 到整芯片。

作者报告：学到的库函数占 held-out 版图 53–66% 的版图构建调用，复用超出学习语料；前沿 LLM agent 用 ReLay 生成新版图时，每完成任务的 API 成本比直接生成几何低 64–77%，完成率与电气质量相当。「电气质量相当」未给出具体指标，3 个开源 PDK 的名称与商用 PDK 的迁移难度未说明。

**为什么重要**：把模拟版图从「手写库」推向「从既有版图自动长库」，回答了模拟 agent 的「库从哪来」。

[https://arxiv.org/abs/2611.25328](https://arxiv.org/abs/2611.25328)

### From FIPS to FPGA with LLM Agents：验证门控工作流，量化 agent 自生成证据的不可靠程度（v1 2026-11-19）

作者提出七阶段「验证门控」工作流：只有能在阴性对照与故障变异体上证实可失败的门才算数，评审 agent 在提交前审计；再用工具选取的网表变异体、缺陷重放与形式化检查审计这些证据。流程把 ML-KEM-768/ML-DSA-65 加速器移植到 300 MHz Zynq UltraScale+ 密钥保管卡，六个操作板上字节精确，通过 85 个适用 NIST ACVP 用例与 484 个 ML-DSA 已知答案。85/285 的 ACVP 通过口径仅为「接口适用」子集，需注意。

作者报告：既有仿真门仅杀死 399 个网表变异体中的 76 个，规约导出测试把 fresh-draw 解封装杀死率从 48% 提升到 74%；模块级评审在 54 场中捕获全部已知缺陷，而无定向整设计评审仅 3/6 与 1/6 场次捕获；植入的密钥保管缺陷，评审仅 3/20 场次发现，形式化检查则全部标记。这是单设计、单团队移植研究的测量结论。

**为什么重要**：为「可信 agentic 硬件」给出了可操作的门控清单——独立变异体、模块级评审、形式化检查。

[https://arxiv.org/abs/2611.25339](https://arxiv.org/abs/2611.25339)

### FPGA-GEN：面向目标的 agentic HLS-C 生成工作流（v1 2026-11-19）

FPGA-GEN 是 agentic HLS-C 生成工作流，把规约、就绪、选择、修复、准入规则写进显式任务契约与有界工具反馈循环，按候选做决策。作者报告：HLS-Eval 上每任务 5 个共享上下文输出获 407/425（95.8%）公开 testbench 通过；累计转换中 104/107（97.2%）HLS-LeVeri 设计在 held-out 协同仿真、Vivado 综合/布局与同 RTL 证据下被准入。TensorCore 筛选中选中候选比生成基线少 73.7% CSynth 周期、少 14.6% LUT（多 26.7% DSP）。

公开 testbench 通过不等于时序/资源全面达标，TensorCore 为单点聚焦筛选、非全基准。

**为什么重要**：把「能编译的 C」与「能用的 FPGA 硬件」之间的鸿沟变成可准入、可度量的流程，对 HLS 规模化落地有直接参考意义。

[https://arxiv.org/abs/2611.25351](https://arxiv.org/abs/2611.25351)

### SGLayout：schema 引导的 LLM 参数化版图生成闭环精炼（v1 2026-11-19）

针对 LLM 一次生成参数化版图不可靠、几何评估结果无法翻译成代码级修复的问题，SGLayout 提出 schema 引导的自精炼框架：代码执行后以结构化 schema 建立代码实例与几何属性的双向对应；按工程师评审方式从意图合规（定量结构检查 + 视觉-语言评估）与规则合规（DRC）两维评估，把违规经 schema 反向投影到精确代码目标做外科式修复，闭环迭代至收敛。

作者报告：在 112 个基于 GDSFactory 的参数化版图生成任务上通过率 76.79%，相对最强基线 50.89% 提升约 26 个百分点。基准为自 curated 的 112 任务，仅验证 GDSFactory/参数化版图场景，未覆盖全定制模拟版图。

**为什么重要**：为 LLM 版图生成补上了「评估→定位→修复」的关键闭环。

[https://arxiv.org/abs/2611.25410](https://arxiv.org/abs/2611.25410)

### BOOMerang：RTL 与微架构模拟器之间的自主双向翻译（v1 2026-11-19）

BOOMerang 用两个 agentic 循环打通 RTL 与高级模拟器之间的双向工作流：一是为 BOOM 乱序核自动生成 gem5 模型，IPC 与 RTL 误差在 3% 以内，仅用 2 天；二是把 gem5 模拟器中的 72 个新微架构特征自动翻译回 BOOM 的 RTL，且保持低 IPC 误差；合并翻译后的优化使 BOOM 的 SPECint 2017 性能提升 25%。循环与生成的模拟器、RTL 承诺开源。

验证在单一 BOOM 核上进行；「2 天」未说明人力/算力投入与失败重试成本；25% 为 SPECint 子集结果。

**为什么重要**：解决了架构研究长期痛点——模拟器与 RTL 实现脱节，对「实现接地的微架构研究」有直接工具价值。

[https://arxiv.org/abs/2611.25438](https://arxiv.org/abs/2611.25438)

### SiliconGym：首个跨任务、跨工具链的 agentic EDA 强化学习环境（v1 2026-11-19）

SiliconGym 是跨任务、跨工具链的 agentic EDA 强化学习环境：解耦版本化工作区、预算执行与准入计分，从模块级 RTL/testbench/PPA 任务扩展到多轮仓库修复与全层级 SoC 流程；流式分发把工具检查与生成重叠，256 答案的 RL 批次比原生 ChipSeek 快 21.9%；开源与商业后端可互换，开源训练的功能正确性可干净迁移到商业仿真，配对网表评估揭示开源 PPA 收益何时能在商业综合中存活。

「首个」为作者自称，需独立核实；摘要未载代码/任务清单链接。

**为什么重要**：这是 agentic EDA 从「演示」走向「可训练、可复现」的基础设施——统一环境、跨工具链评估与 PPA 存活度检验正是此前各家 agent 框架缺失的一环。

[https://arxiv.org/abs/2611.25658](https://arxiv.org/abs/2611.25658)

### GRODE-RTL：面向 LLM RTL 修复的源码映射依赖视图（v1 2026-11-19）

针对 LLM 修 RTL 时非局部故障（根因与失效输出在源码中相距甚远）的表示困境，GRODE-RTL 提出锚点式表示：从网表抽取可疑寄存器的单时钟级扇入锥，把网表节点映射回可编辑源码行，组织成紧凑的按跳数分区依赖视图；优先直接驱动、折叠远跳，引导标准工具 agent，且不暴露 ground-truth 提示或 oracle 反馈。

作者报告：在 30 个形式化验证的非局部故障、三个 LLM（DeepSeek-V4-Flash、GLM-5.2、MiniMax-M3）上，相对源码级探索 pass@1 提升 16.7%/26.7%/20.0%，在难检索的远距与间接锚点子集上均有稳定收益；六配置消融隔离了「结构相关性」与「通用上下文扩增」的作用。评估样本为 30 个故障，三个模型均为作者选定的特定版本。

**为什么重要**：非局部故障是 LLM 修 RTL 的硬骨头，源码映射依赖视图给出了可迁移的表示修法。

[https://arxiv.org/abs/2611.25661](https://arxiv.org/abs/2611.25661)

### Meta-RTL：以 EDA 反馈演化 RTL 优化的 agent harness（v1 2026-11-19）

Meta-RTL 以 EDA 反馈为根基，从最小循环出发演化 RTL 优化 harness（而非手工设计搜索流程），同时固定优化模型、EDA 流程与每设计预算。作者报告：相对 Dr. RTL，Meta-RTL\* 在 20 个开发设计上把 WNS/TNS 违规总量降低 7.8%/11.0%，70% 设计面积下降；零进一步演化迁移到 10 个未见 IC-RTL 设计，WNS/TNS 违规降 20.5%/14.0%，总综合面积降 12.6%。

对比基线 Dr. RTL 为同期工作；20+10 设计的规模与代表性未在摘要中展开。

**为什么重要**：把「agent harness 本身」变成可演化、可迁移的优化对象，且迁移无需再演化，是 RTL 优化 agent 方法论的直接递进。

[https://arxiv.org/abs/2611.25891](https://arxiv.org/abs/2611.25891)

### CRAFT：基于预计算查找表的推理型 LLM agent 模拟电路设计（v1 2026-11-19）

CRAFT 的 LLM agent 不像黑盒优化器那样把 SPICE 放在环内搜索，而是像有经验的设计师一样靠手算设计：agent 只通过 DeX 服务工作——预计算查找表提供器件特性并求解整网表的工作点与小信号响应，全程不用 SPICE；最终设计再用 HSPICE 独立验证。在商用 28nm 的 4 个电路上测试，最大为 37 管三级放大器（53 个设计变量、20 项指标、74 条饱和约束）；用 Claude Opus 5.5，20 次运行全部满足每项指标与约束。作者报告在该放大器上相对同一 agent 用 HSPICE 的方案 10/10 通过（对 6/10），中位快 2.0×。

验证限于 4 个电路、单一工艺（28nm）、单一模型（Claude Opus 5.5）；20 次运行的样本仍小；DeX 服务本身未开源说明。

**为什么重要**：把模拟尺寸优化从「SPICE 循环搜索」改为「查表推理 + 独立验证」，为模拟 agent 设计提供了可复用的低成本推理范式，与 ReLay 分别回答「搜索怎么做」与「库从哪来」。

[https://arxiv.org/abs/2611.25908](https://arxiv.org/abs/2611.25908)

### FoldSim：层级折叠与静态调度的周期精确 RTL 仿真扩展（v1 2026-11-19）

FoldSim 通过层级折叠（hierarchical folding）在单片 FPGA 上实现大 RTL 设计的周期精确仿真：把跨层级的实例映射到共享逻辑同时保持各自状态；编译器为可折叠模块类构造静态调度，削减动态同步开销；超片上容量的状态以后备外部存储器支持，可配置 DRAM 模型分离目标存储时序与宿主延迟；编译器探索副本分配与状态放置以平衡资源节省与仿真时间。属仿真基础设施，非 AI 方法。

作者报告：单片 AMD Alveo V80 上跑 8-SM GPU 与 1,024 节点 Rocket 数据中心（4,096 核），未折叠实现分别需约 16× 与 200× 的 LUT；4-SM GPU 的 1024×1024 GEMM 在 4.24 秒内完成，软件 RTL 仿真需 26 小时。仅在一款 FPGA（Alveo V80）上验证。

**为什么重要**：把 FPGA 仿真器的容量瓶颈大幅后移。

[https://arxiv.org/abs/2611.26472](https://arxiv.org/abs/2611.26472)

### From Seed to BLOOM / MiracleGro：自主生长出更好的乱序核（v1 2026-11-19）

MiracleGro agentic 系统无人干预地分析周期级 RTL 行为与综合结果、定位性能瓶颈、把架构想法翻译成 RTL 实现，对象是开源乱序超标量核 BOOM；综合考虑周期精确性能、面积与关键路径，自动产出改进设计。作者报告：在 SPEC CPU2017 全参考输入上 IPC 提升 85%、SkyWater 130nm 下频率提升 27%，整 SPEC CPU2017 intspeed 基准（30 万亿指令）壁钟时间加速 2.34×。

验证限于单一 BOOM 核、130nm 工艺节点；IPC 与频率提升的联合口径需看正文，面积代价未在摘要量化。

**为什么重要**：与 BOOMerang 是同一团队的姊妹工作，从「双向翻译」推进到「自主生长更好的核」；85% IPC 加 2.34× 壁钟加速是本期最强的 agentic 硬件设计实证之一，展示了前沿模型改进已有人工优化 RTL 的能力。

[https://arxiv.org/abs/2611.26517](https://arxiv.org/abs/2611.26517)

### Verify the Verifier：用规约锚定的 LLM 交叉检查抓逃过 UVM scoreboard 的 bug（v1 2026-11-19）

针对「通过 UVM 回归却违反规约」的 scoreboard escape 缺陷，作者提出基于 LLM 的异常交叉检查框架：对照规约检查已通过回归的 trace。在 4 个 OpenTitan IP 植入的 564 个缺陷中，68 个为候选 scoreboard escape（非等价、被测试覆盖、却通过）；框架确认其中 41 个为 scoreboard escape（断言在缺陷设计上失败、在原始设计上得证）。

植入缺陷的代表性与真实逃逸缺陷的分布差异未知；41/68 的确认率与误报率未在摘要中完整披露。

**为什么重要**：把 LLM 验证从「生成测试」推进到「审计验证者本身」，直接命中 UVM 流程的盲区；OpenTitan 真实 IP 上的量化结果为验证团队提供了可落地的补充检查手段。

[https://arxiv.org/abs/2611.26588](https://arxiv.org/abs/2611.26588)

### JARVIS：自主设计、制造与测试电路板的 embodied agent（v1 2026-11-19）

JARVIS 是自主 agent 闭环设计、制造、测试电路板：机器人臂加 PCB 打印机（银墨/焊膏）加贴片机，数字孪生预演，OPAL-RT 实时仿真与示波器测试，KiCad 出修订设计。60 Hz 陷波滤波器演示首轮 2 小时 39 分无人干预完成，60 Hz 处衰减 50.6 dB。数字孪生预演在制造前识别出 5 个问题（含一条会误拒正常板子的测试标准），执行中遇到的故障亦由 agent 自主解决。

这是板级功率电子电路板，非芯片级 EDA；单次演示、单块电路；「首个」为作者自称。

**为什么重要**：把「设计—制造—测试—学习」闭环交给 agent 在物理世界跑通（电力电子板级场景），且给出了可核验的闭环度量（无人干预时长、实测衰减）；对「agent 何时能碰真实硬件」这一问题提供了目前最完整的实证。

[https://arxiv.org/abs/2611.26503](https://arxiv.org/abs/2611.26503)

### 其他动态

- **Beyond Weight Updates**（2611.25380，v1 2026-11-19）：冻结策略下演化 agent harness（系统提示、工具 schema、技能库、规划脚手架），在 SWE-bench Verified 等基准上复现权重更新的大部分收益；无芯片设计任务，但方法论与 Meta-RTL 直接相关。
- **GPT-6 Astra 重设计镁合金支架**（2611.26003，v1 2026-11-19）：在 15 次非线性有限元仿真预算内重设计（约 1,650 个 CAD 参数），目标应变降低 32%；机械 CAD/FEA，非芯片 EDA。
- **A CPU Inside an LLM**（2611.26450，v1 2026-11-19）：零梯度闭式电路嫁接，把 4–8 位有符号加减乘电路编译进预训练 LM 权重，6 位算术 99.17%–100%；对象是 LLM 权重而非芯片设计。
- **Tenon**（2611.25636，v1 2026-11-19）：统一可重定向 PIM 编译框架，6 个 PIM 后端上几何平均加速最高 1.20×；编译器对象为 PIM 硬件，非芯片设计流程。
- **LOCA：Verified Netlist-to-RTL Recovery with LLM Agents**（2611.25324，v1 2026-11-19）：网表到 RTL 恢复的 LLM agent 攻击，21 组模型-设计恢复 17 组，单次恢复率 5%→74%；提交时间早于本期覆盖起点，未计入本期收录。

同批其余论文多为计算机体系结构、器件、编译、控制与信号处理等相邻主题，未收录。

---

## 开源生态

以下除正式发布外均为已合并、尚未随版本发布的变更。

### 正式发布

- **Slang v12.2**（11 月 20 日）：含 program 内参数可层次引用、generate 区参数可覆盖、export p::\* 透传等语言兼容性改进。
- **UHDM v1.89**：#1184 削减 Serializer::Save 常驻内存峰值，版本升至 v1.89，继 #1183 的同类优化。

### 重点更新

**Verilator（12 PR + 3 直接提交）**

- #9312 修复带尺寸约束 typedef 数组的 randomize..with；#9311 修复约束求解器出错后回复失步；#9262 修复 randomize() 引用调用类 rand 成员；#9176 内联约束查找前先导入继承成员；直接提交 a4d9fec 修复随机化器竞态下误杀进程组。
- #9070 修复蕴含前件中 throughout 应空真通过却判失败的 SVA 语义错误；#9294 去除 SVA NFA lowering 中冗余的匹配计数门控；#9276 立即断言中使用未来采样值函数改为报错。
- #9221 修复 wait 触发表达式空指针解引用；#9309 修复 -O0 下断言控制查询破坏宏参数；#9247 虚接口访问的单变量排除出 DFG；#9277 修复流式传输 unpacked 数组/结构体/队列到字符串；#9246 在 [super.new](http://super.new) 处生成基类初始化调用。
- 直接提交 53a7271 修复带包作用域的三态比较；直接提交 61ee03e 修复 --coverage --hierarchical 段错误。

**ABC**

- 直接提交 03331a6（Improvements to sprove）：序贯证明引擎改进，+922/−735，13 文件。
- 直接提交 78183b2（Update to pdr）：PDR/pdr2 求解器大幅同步更新，+4803/−243，23 文件。
- 直接提交 e9cc18e（Enable espresso）：构建中启用 espresso 逻辑最小化器，+2610/−2364，53 文件。
- #609（&sopb: fold x & !x when two cut leaves share a literal）：新增 SOP 平衡优化。

**Yosys**

- #6529（proc\_dlatch: drop unused latches with merging hold paths \[sc-1177\]）：丢弃带合并 hold 路径的无用锁存器。
- #6521（proc\_dlatch: memoize the mux-feedback DAG walks）：缓存 mux 反馈 DAG 遍历，锁存器密集设计提速。
- #6504（xilinx\_dsp: only clear init on absorbed register bits）：仅清除被吸收寄存器位的初值。

**Icarus Verilog**

标量时序检查系列批量（9 PR：#1743/#1745/#1746/#1747/#1841/#1844/#1845/#1846/#1847）：SDF 标量 COND 绑定到 SETUP/HOLD、RECOVERY/REMOVAL、WIDTH/PERIOD 检查及 vvp 端标量事件限定，延续此前同系列批量。另有 #1834 tgt-vvp 实现类句柄间的 ==/!= 比较，直接提交 a908fb6 将其扩展到 case 相等运算符；#1843 类句柄属性方法改用静态存储；#1849 诊断错误的数组方法参数；#1850 每 SDF 文件起始重置源位置。

**CIRCT**

- #11542（\[LLHD\] Add HoistNets pass）；#11643（\[FIRRTL\] Reject attaches that reach outside their layer block）；#11649（\[FIRRTL\] Erase dropped companions in IPO）。

**Slang（发布之外）**

- #2123 新增针对多余块的警告诊断；#2126 预处理器输出中省略已展开的指令。

**nextpnr**

- 直接提交 15b77f5（nexus: Add static placer support）：Nexus 新增静态布局器支持。

### 其他合并

- **OpenROAD #12386**：gpl/ppl 三条公开 Tcl 命令重命名 \*\_place\_config → \*\_placer\_config，属破坏性 API 改名。
- **OpenSTA #491**：report\_clock\_skew -clocks 改为设置而非打印时钟。
- ABC 直接提交 ed8b661（提交信息为空，未具名大幅同步，信息缺失）与 e8a6b36（Misc changes，杂项大幅同步，+1622/−380，56 文件）；Icarus 直接提交 9633d4b SDF 解析器小修加测试重排；Surelog #4274 缓存路径规范化，小幅性能优化。
- 文档、测试与内部清理类合并：Yosys #6475（BMC 文档）、Slang #2127（删除未用 setIncludeAllLocations）、Slang 直接提交 0722555（fmt/mimalloc 依赖 bump）、CIRCT #11657（sv.wire 测试更新）、Verilator #9009（仅加测试）、Verilator #9302（scale 测试的调试检查修复）、Verilator 直接提交 c5ade57（测试：新增 --driver-rand 标志）、Chisel #5564（lit 测试支持）、LiteX #2813（仅 [CHANGES.md](http://CHANGES.md)）、Surelog #4273（UHDM 子模块 bump 至 v1.89）、nextpnr #1932（prjmistral 供 GUI 构建用）、Icarus #1851（ivtest 测试）、Icarus 直接提交 0e827a5（删除待定 VPI 测试）。

### 持续关注

Verilator #9210/#9219 合并后 master 测试失败仍未见可认定的修复，master 测试现状无法判定，不作通过/失败断言。CIRCT 的 ESIRuntime-0.9.0 发布仍存在 REST 可见性异常：发布事实成立，仅接口查询返回 404。

ORFS、LibreLane、Verible、cocotb、iEDA、AiEDA、OpenFASOC、KLayout、skywater-pdk、OpenRAM、foss-asic-tools、OpenDB、OpenRCX、Amaranth、Chipyard、sby、f4pga 等仓库本期无合并与提交；Chisel 与 LiteX 仅有测试/文档类合并，无实质动态。f4pga 的覆盖不完全，其组织下其他仓库的直接提交未逐一确认。

---

## 产品与开发者

### Vibecoding an inference chip：coding agent 在 FPGA 上跑通 LLM 推理，6→213 tok/s

作者 Ankit 用 coding agent（Codex、Claude Astra/Opus；文中注明 Fable 出来前就已开工）在 AWS F2 FPGA 上实现 LLM 推理：约 3M 行代码、解析 30M 行输出、花费约 \$10,000 token，经过 14 步优化循环从基线 6.43 tok/s 提升至 213.13 tok/s（33×）。采用 DeepGrove 三元权重架构（无乘法器、2-bit 权重），以 cocotb 单元测试、整层协同仿真、24 层全模型逐 token 对照参考预言机的验证阶梯保证 bit-exact；11 月 15 日实测对照表：最终 FPGA 镜像 213.13 tok/s、24/24 精确轮次，快于同价位 32 线程 CPU（129.5 tok/s）。该手记 11 月 20 日发表于 Hacker News（110 分）。

作者同时诚实记录了代价：一次 24 小时仿真被叫停、两次仅 RTL 仿真能发现的挂死导致集成损失 38 小时。数据为单作者博客自述，无独立复现；文中未附作者本人代码仓库链接；工作本身持续数周（关键提示词粘贴于 10 月 29 日），本次事件是 11 月 20 日的发表，不是当日完成的工作。

**为什么重要**：迄今最完整的「agent 写 Verilog/C++ 并调到硬件实测速度」的公开手记：验证阶梯（cocotb 加 bit-exact 契约）与「人类定迭代方式、agent 管探索」的分工结论可直接借鉴。

来源：[https://ankitg.me/blog/vibecoding-inference-chip/](https://ankitg.me/blog/vibecoding-inference-chip/) ；HN：[https://news.ycombinator.com/item?id=50579297](https://news.ycombinator.com/item?id=50579297)

### 其他动态

- **IC Studio**：仅 1 条提交，无新版本（b351c7f，11 月 20 日，feat(pcell): check imported drawings layer by layer in the PCell Designer），属 v0.2.11 已有 PCell Designer 能力的延续开发，未打包发布；最新仍为 v0.2.11。
- **Gerberus**：4 条功能提交，无新版本（#61 移除 release pipeline 与 GitHub Action、#62 datasheet 未给出的限值记为 none 不检查、#63 doctor 列出全部 UNKNOWN、#64 新增 TDK MPZ1608 与 Murata BLM18H 电感/磁珠族）；属板级 ECAD；release pipeline 被移除值得后续留意，今后版本可能改为手动发布；最新 release 仍为 v0.1.0（11 月 16 日）。
- **Prism（Navier）**：Product Hunt 页 11 月 20 日更新，无版本号/功能变化说明；Prism 为通用硬件工程 agent（CAD/物理求解器/机械·热），非硅片 EDA。
- **Cadence 印度高管访谈**（Digitimes）：称印度应优先芯片商业化而非自研 EDA；重述四套 AI Super Agent 与 Maestro，称 agent 带来 8–15% PPA 提升（高管口径，无新数据）。
- **EuroCDP 开放 EDA 工具缺口分析**：Hacker News 帖 50574160（11 月 20 日，1 分 0 评论）链接页无法打开，文档日期未确认，未见 AI 成分。
- **Archgen Newton**：仍无官方发布页，只有产品页/白皮书提及，无带日期的发布稿。注意名称撞车：Archetype AI 于 11 月 18 日发布的「Newton Agents」是工业物理 AI 产品，与 Archgen Newton 无关。
- **vibe-ic v1.46.40–v1.46.51**：12 个自动发布微版本，均为一句话 commit 标题、无发布说明；其中相对最实质的 v1.46.50 为「Signal-integrity violations are repaired in post-route repair and re-checked」。
- eda-ops（最新提交仍为 11 月 6 日，无 release）、plainproof（最新提交仍为 11 月 1 日，数学证明插件）、ChipNexus 博客（最新仍为 NEX v5.85，11 月 3 日）、ARTL（博客最新 10 月 25 日）、CELUS、Circuit Mind、Cognichip ACI（9 月发布）等本期无新事件；ChipAgents theCUBE 访谈（11 月 17 日）、Fable 5.2 的 Diode 三台原型机报道（11 月 11 日）、Siemens 收购 Breker（11 月 17 日已报）、Cadence Genesis Mission 联盟加入（10 月 29 日官方稿）、GOWIN FabricPilot（11 月 16 日）均为此前事件；Elixir HLS 与 XiangShan Tapeout History 的 HN 帖无 AI 成分、无新事件；proteus-mcp 同名仓库与 ABE Desktop 身份仍未确认。

Hacker News 最早一段的帖子覆盖有限，可能有遗漏；Product Hunt 结论限于公开搜索信息。

---

## 社区热议

### Adom Industries 实测：Claude 设计的 AM/FM 收音机 PCB，能工作但 AM 部分未通

电气工程师 Noah 上电测试一块由 Claude 设计的 AM/FM 收音机板（分立晶体管加运放）。板子由 Claude Opus 5.5 设计（不是 Fable 5.2），共 7 句非技术提示完成设计；5 块板直接发 JLCPCB，未审原理图/版图。首次上电 34 mA，5V/3.3V 轨正常；再给一提示后，STM32 固件经 USB 播出 FM 音频；FM 约收到一半频段、至 \~104 MHz；AM 部分目前不工作。视频逐项列出 Claude 的失误：原理图难读、走线弯曲/直角、无极性与 pin 1 丝印标记、USB 差分对跨层分割。HN 帖仅 1 分、2 条评论。

这是单块原型、单次实测；发布方 Adom Industries 是卖 AI 硬件工具 Hydrogen 的初创公司（获美国 NSF 部分支持），有宣传语境；属板级射频模拟电路，非硅片 RTL；项目文件见 Adom wiki（链接未确认）。

**为什么重要**：这是「前沿模型从零设计一块射频模拟板并实测」的公开记录：FM 通、AM 未通的明确边界加失误清单，比「能工作/不能工作」的二值判断更有信息量；与 Fable 5.2 的 PCB 盲测主线相邻而非同一件事（模型不同、任务不同），应分开引用。

来源：[https://www.youtube.com/watch?v=vyClHoyzAL8](https://www.youtube.com/watch?v=vyClHoyzAL8) ；HN：[https://news.ycombinator.com/item?id=50571172](https://news.ycombinator.com/item?id=50571172)

### 其他动态

- **OpenAI 芯片设计报告 HN 原帖 50549493**：现为 224 分，评论树共 170 条；新增评论仅 2 条，均无新数据（一条指出文章讲的是 RTL 不是模拟设计，一条追问验证中有多少是 SAT 相关问题）；热度在涨但无新的实质讨论。
- **OpenAI 报告的二手复述继续扩散**：[explainx.ai](http://explainx.ai)、zeniteq、strongmocha、aiautomatein、aitecharchive、[i10x.ai](http://i10x.ai)、thefoxdaily、[particle.news](http://particle.news) 及 YouTube 解读均复述 11 月 18 日官方帖，无独立数据。
- **PCBJam 盲测**：Vuink 镜像转载已报的 PCBJam 原文，无新增；[emergent.sh](http://emergent.sh) 文称上述收音机板「AM and FM 均能接收解调」，与视频原文（AM 尚未工作）直接矛盾，属聚合器误报，不宜引用。PCBJam HN 50560122 仍为 3 分、0 评论，无后续讨论。
- **Fable 5.2 / ChipAgents / Moores Lab**：Hacker News 上未见新讨论。
- auto-arch-tournament（HN 50553802）无活动；Contra Labs 网页设计基准（HN 50558559）与芯片设计无关；SemiEngineering 11 月 16 日文、SemiWiki 11 月 17 日文为此前内容（底层 HyperLynx 2610 已报）；Medium Nitish Prasad 文（11 月 20 日，Fable 5.2 与 Astra 6 盲审旅行规划产品 eval 套件）、Substack sidsaladi《Claude Fable 5.2 101》（11 月 19 日，通用 coding 评测）为主题外；HN 50574068 Anthropic IPO 股价帖、HN 50581046 Intel 18A 良率、AI 芯片对华销售审批诸帖为资本、工艺与政策新闻；[systemcards.org](http://systemcards.org) 的 Fable 5.2 条目为目录条目、非新事件；Coarena Fable 5.2 computer-use 榜单无可核实日期。

Reddit 仅经公开搜索信息覆盖，可能漏检相关实测帖；X 侧受登录限制，仅见 OpenAI 11 月 18 日官方帖的镜像与摘要。

---

## 本期小结

本期最值得工程师注意的是 agentic EDA 正在从「演示」走向「可训练、可复现的基础设施」。SiliconGym（统一 RL 环境加跨工具链评估加 PPA 存活度检验）、Meta-RTL（harness 本身可演化、可迁移）、BOOMerang 与 MiracleGro（同一团队从「双向翻译」到「自主生长更好的核」，85% IPC 加 2.34× 壁钟加速）同日出现，标志着方法论从「一个 agent 做一件事」转向「环境、harness、评估器」三件套。工程上最值得跟进的是 SiliconGym 的 PPA 存活度检验（开源收益能否在商业综合中存活）与 Meta-RTL 的迁移能力（零再演化迁移到未见设计）。

与能力并列的主线是验证的可信度。FIPS-to-FPGA 的验证门控（既有仿真门仅杀死 19% 的变异体）、Verify the Verifier（41 个确认的 scoreboard escape）、GRODE-RTL（非局部故障的源码映射依赖视图）指向同一结论：agent 生成的验证资产本身需要被验证，「模型负责猜、检查器负责判」的分工正在从口号变成可操作的门控清单（独立变异体加模块级评审加形式化检查）。

模拟设计出现两条互补的 agent 路线：ReLay（从既有版图反推生成器程序、库随版图积累而演化）与 CRAFT（查表推理加 HSPICE 独立验证，不把 SPICE 放进搜索环）分别回答了「库从哪来」与「搜索怎么做」；SGLayout 则补上了 LLM 版图生成的「评估→定位→修复」闭环。三者共同指向：模拟 agent 的瓶颈不在模型能力，而在可复用的设计知识如何积累、评估结果如何翻译成代码级修复。

产业侧，AidaChip 代表与「单个 agent 写 RTL」不同的第二条路线：用共享意图、知识与执行状态减少设计交接失误，切入点是 5% 的首次流片成功率。但本次发布无任何性能数据、无具名客户、无官方新闻稿，目前只是一次宣布，不是证实。开源侧则是稳态高频小步：无颠覆性发布，但 Verilator 的约束求解与 SVA 语义修复、Slang v12.2 的语言兼容性改进、ABC 求解器同步、Icarus 标量时序检查系列续批，共同构成仿真、综合与前端工具链的持续打磨；Verilator #9210/#9219 合并后 master 测试失败仍无可认定修复，是开源侧唯一悬而未决的回归信号。

---

## 历史回顾：AI 驱动的片上网络（NoC）设计与互连优化（约 2001–2026）

日报覆盖当日进展；本节每日深挖一个历史主题，补齐 2026 年 10 月 21 日日报开始之前的 AI × EDA 技术脉络。

本节只写 NoC 主线：与设计空间探索的交叉只在 NoC 拓扑搜索一处展开，与 FPGA、die-to-die 互连的对照各限一节。历史范围以 2001 年 Dally–Towles 论文为起点，上溯至 1987/1993 年死锁理论，下限为 2026 年 11 月 21 日。

### 核心结论

1. **NoC 是「把片上长线变成网络」的范式转移，不是渐进改良。** 2000 年 Guerrier–Greiner 的 SPIN、2001 年 Dally–Towles 的 DAC 论文、2002 年 Benini–De Micheli 的 IEEE Computer 论文三步把问题定型：共享总线不可扩展，片上通信应借鉴计算机网络的分组交换、路由与流控。此后二十余年，拓扑、路由、死锁、功耗这四个子问题各自成线，至今仍是同一框架下的延续。
2. **死锁理论先于 NoC 概念成熟，是全篇最「已解决」的部分。** Dally–Seitz（1987）的无环通道依赖理论与 Duato（1993）的逃逸虚拟通道理论在 NoC 出现前就已存在；NoC 只是把它们搬进片上约束（面积、功耗、延迟）里。2018 年 ISCA 的 SPIN 理论进一步把「单虚拟通道全自适应无死锁」变成可能。但这也反衬出 AI 路由的短板：2026 年 9 月的 ML 路由综述明确指出，学习到的路由策略普遍缺乏死锁自由保证——这是学术界与工业界的分水岭。
3. **AI 在 NoC 里的真实落点分三层，成熟度递减：离线设计时优化最成熟，在线学习路由居中，端到端「学习型路由器」最不成熟。** 最成熟的是设计时：NetSmith（2024 年 arXiv 预印本）用混合整数规划做拓扑发现，MCTS+RNN 做应用专属 NoC 的设计空间探索（ACM TODAES，2020）；居中的是在线 Q-learning 路由（Q-RASP，2023），在 8×8 以内的小规模 mesh 上可复现 10% 量级的延迟收益；最不成熟的是把深度神经网络放进路由器数据通路的做法——2026 年综述的 48 项研究仍集中在小 mesh 与合成流量上，几乎没有流片证据。
4. **商用 NoC 的竞争在 2016 年分叉，2025 年出现「AI 生成拓扑」这个新卖点。** 2016 年 Arm CMN-600 与 Arteris Ncore 同年发布，分别代表「CPU 厂商自研一致性 mesh」与「第三方可授权 NoC IP」两条路线；2023 年 Arteris FlexNoC 5 补上物理感知，2025 年 2 月 FlexGen 宣称用「AI 驱动的自动化」把 NoC 生成时间从数天压到数小时，并给出 10 倍生产力、线长减 30%、延迟减 10% 的厂商数字——这些数字是厂商声称，尚无独立第三方复核。
5. **Chiplet 时代没有杀死 NoC，而是把它拆成两层问题。** UCIe 1.0（2022 年 3 月 2 日）与 BoW 规范只解决「die 之间怎么连」，不解决「die 之内流量怎么走」；片内 NoC 与 die-to-die 链路之间的流量整形、QoS 映射与跨 die 死锁，仍是未形成共识的开放问题。把 UCIe 当成「NoC 的替代品」是常见的误读。

### 背景：问题与传统路线

**总线为什么不够用。** 1990 年代末的 SoC 用共享总线或多级总线桥接 IP 核：仲裁串行化、长线时序收敛困难、每加一个主设备都要改全局布线。Guerrier 与 Greiner 在 DATE 2000 的论文中直接点明，总线「本质上不可扩展」（inherently nonscalable），并提出 SPIN（Scalable Programmable Integrated Network）这一分组交换模板作为替代。同期 Dally 与 Towles 在 DAC 2001 进一步算了一笔账：在 12mm×12mm、0.1μm 工艺的假想芯片上，片上网络的面积开销估计仅约 6.6%，却能把全局布线结构化、消除时序迭代。当时声称的 6.6% 是对假想设计的估算，不是实测结论；后来共识是「结构化布线消除时序迭代」这一判断被整个行业接受，成为 NoC 立项的核心理由。

**传统路线的四个支柱（AI 进入之前就已定型）：**

- **拓扑**：二维 mesh 因布局规整、易扩展成为默认选择；环、torus、fat-tree、concentrated mesh 等作为对照长期存在。Mesh 的代价是平均跳数随规模增长，这是后来一切拓扑搜索工作的出发点。
- **路由算法**：确定性维序路由（XY 路由）最简单且天然无死锁；自适应路由用拥塞信息绕开热点，但要额外证明无死锁。Glass 与 Ni 的转弯模型（turn model）等经典工作属于这一脉络。
- **流控与死锁**：wormhole 流控加虚拟通道（virtual channel）是标准组合；死锁的避免/恢复理论见下文。NoC 路由器本质上是「带信用量流控的五级流水虚拟通道路由器」，Garnet 论文对此有明确建模。
- **功耗与建模**：Orion 功耗模型（及其后继 DSENT）让 NoC 的面积/功耗可以在设计早期被估算；DVFS（动态电压频率调节）则是运行时功耗管理的主要手段，AI 后来主要在「何时升降压、走哪条路」这两个决策点上介入。

**AI 进入前的共识与盲点。** 到 2010 年代初，学界共识是：NoC 设计是「拓扑 + 路由 + 流控 + 映射」的联合优化，但联合优化基本靠专家手工加启发式搜索；仿真器（BookSim、Garnet、Noxim）与基准（合成流量加 PARSEC 等真实负载）已经齐备，缺的是「能从流量数据里自动学出好决策」的方法。这正是机器学习切入的口子——但要注意，AI 没有改写 NoC 的问题定义，它只是在既有问题定义上换了求解器。

### 时间线

| # | 年份 | 里程碑 | 首发来源 |
| --- | --- | --- | --- |
| 1 | 1987 / 1993 | 死锁理论奠基：Dally–Seitz 提出无死锁确定性路由理论（IEEE Trans. Computers, 1987）；Duato 提出自适应路由无死锁新理论（IEEE TPDS, 1993 年 12 月） | Cornell 课程页引用的原始出处：[https://www.csl.cornell.edu/courses/ece5970/rguides/duato-adaptive-deadlock-free-tpds1993.html](https://www.csl.cornell.edu/courses/ece5970/rguides/duato-adaptive-deadlock-free-tpds1993.html) |
| 2 | 2000–2002 | NoC 范式确立三连：Guerrier–Greiner SPIN（DATE 2000）；Dally–Towles《Route Packets, Not Wires》（DAC 2001，6 月 18–22 日）；Benini–De Micheli《Networks on Chips: A New SoC Paradigm》（IEEE Computer, 2002 年 1 月）及 DATE 2002 短文 | DAC 2001 全文：[https://cecs.uci.edu/\~papers/compendium94-03/papers/2001/dac01/pdffiles/41\_4.pdf](https://cecs.uci.edu/~papers/compendium94-03/papers/2001/dac01/pdffiles/41_4.pdf) ；DATE 2002 DOI：[https://doi.org/10.1109/date.2002.998307](https://doi.org/10.1109/date.2002.998307) |
| 3 | 2003–2004 | 首批可综合 NoC 架构：Xpipes（Dall'Osso 等，ICCD 2003；Bertozzi–Benini 综述刊于 IEEE Circuits and Systems Magazine, 2004 年第 2 期）把「延迟不敏感、参数化」做成可复用的 NoC 库 | 综述引用见：[https://jzus.zju.edu.cn/article.php?doi=10.1631%2Fjzus.A0720117](https://jzus.zju.edu.cn/article.php?doi=10.1631%2Fjzus.A0720117) |
| 4 | 2009 / 2013 / 2015 | 三大仿真器定型：Garnet（Agarwal 等，ISPASS 2009，33–42 页）进入 gem5；BookSim 2.0 论文（Jiang 等，ISPASS 2013，86–96 页）确立周期精确 NoC 仿真标准；Noxim 论文（Catania 等，ASAP 2015）把 SystemC 的 Noxim 推向开源社区 | Garnet 引用与 gem5 文档：[https://www.gem5.org/documentation/general\_docs/ruby/heterogarnet/](https://www.gem5.org/documentation/general_docs/ruby/heterogarnet/) ；BookSim 论文 DOI：[https://doi.org/10.1109/ISPASS.2013.6557149](https://doi.org/10.1109/ISPASS.2013.6557149) ；Noxim 论文 DOI：[https://doi.org/10.1109/asap.2015.7245728](https://doi.org/10.1109/asap.2015.7245728) |
| 5 | 2016 | 商用 NoC 分叉年：Arm 发布 CoreLink CMN-600 一致性 mesh 网络（2016 年 9 月 27 日，支持至多 128 核）；Arteris 发布 Ncore 缓存一致性互连 v1.5（2016 年 5 月 24 日） | Arm 官方新闻：[https://www.arm.com/news/2016/09/arm-system-ip-boosts-soc-performance-from-edge-to-cloud](https://www.arm.com/news/2016/09/arm-system-ip-boosts-soc-performance-from-edge-to-cloud) ；Arteris 官方新闻：[https://www.arteris.com/press-releases/arteris-ncore-cache-coherent-interconnect-heterogeneous-multicore-cache-coherency/](https://www.arteris.com/press-releases/arteris-ncore-cache-coherent-interconnect-heterogeneous-multicore-cache-coherency/) |
| 6 | 2020–2021 | 学习方法进入 NoC 设计空间探索：MCTS+RNN 的应用专属 NoC 探索（ACM TODAES，2020 年 8 月 28 日）；Arm 发布 CMN-700（2021 年 4 月 27 日），单 die 支持 256 核、系统 512 核，系统缓存上限提至 512 MiB | TODAES 论文：[https://dl.acm.org/doi/10.1145/3403584](https://dl.acm.org/doi/10.1145/3403584) ；Arm 官方新闻：[https://newsroom.arm.com/news/transforming-compute-for-next-generation-infrastructure](https://newsroom.arm.com/news/transforming-compute-for-next-generation-infrastructure) |
| 7 | 2022 | Chiplet 互连标准化：UCIe 联盟成立并批准 UCIe 1.0 规范（2022 年 3 月 2 日），物理层最高 32 GT/s，协议层复用 PCIe/CXL | 联盟通稿转载：[https://www.hpcwire.com/2022/03/02/universal-chiplet-interconnect-express-industry-consortium-forms-to-drive-chiplet-ecosystem/?from=tech-seo-search](https://www.hpcwire.com/2022/03/02/universal-chiplet-interconnect-express-industry-consortium-forms-to-drive-chiplet-ecosystem/?from=tech-seo-search) |
| 8 | 2023–2025 | AI 成为商用 NoC 的卖点：Arteris 发布物理感知的 FlexNoC 5（2023 年 2 月 22 日）；2025 年 2 月 18–19 日发布 FlexGen 智能 NoC IP，宣称 AI 驱动的拓扑自动生成；Q-RASP 等学习路由工作同期进入专利化阶段（美国专利申请 20250348457，2025 年 11 月 13 日公开） | FlexNoC 5 官方新闻：[https://www.arteris.com/press-releases/arteris-unveils-flexnoc-5-ip/](https://www.arteris.com/press-releases/arteris-unveils-flexnoc-5-ip/) ；FlexGen 报道：[https://www.semiconductor-digest.com/arteris-revolutionizes-semiconductor-design-with-flexgen/](https://www.semiconductor-digest.com/arteris-revolutionizes-semiconductor-design-with-flexgen/) ；Q-RASP 专利：[https://patents.justia.com/patent/20250348457](https://patents.justia.com/patent/20250348457) |

时间线之外的注脚：2009 年 Arteris FlexNoC 首发（据 Arteris 官方博客，2009 年初次出货即宣称可达 1GHz 以上）与 2010 年 DAC 论文《Networks on Chips: from Research to Products》标志着 NoC 从研究走向产品，但这两点的精确首发日期尚无公开材料可确认，不列入上表。

### 死锁与流控：理论先行，至今仍是硬约束

- **Dally–Seitz（1987）**：对通道依赖图施加全序，禁止成环，从而保证确定性路由无死锁。代价是路由自由度受限（典型如 XY 路由）。
- **Duato（1993）**：关键洞见是「只需一条无死锁的逃逸路径，其余通道可任意自适应」。实现上通常是一条带转弯限制的逃逸虚拟通道加若干全自适应虚拟通道。该理论被用于 MIT Reliable Router、Cray T3E 与 Alpha 21364 的片上路由器（据《Interconnection Networks: An Engineering Approach》作者介绍页记载）。
- **SPIN（Ramrakhyani–Krishna，ISCA 2018）**：提出「同步推进」（synchronized progress）——让死锁环中的包同时移动一格来解环，当时声称是首个「任意拓扑、单虚拟通道、全自适应、无死锁」的方案。演讲材料见 [https://pdfs.semanticscholar.org/9096/c3485fef3d73101c7c1982c2dfc6c8bf20c1.pdf](https://pdfs.semanticscholar.org/9096/c3485fef3d73101c7c1982c2dfc6c8bf20c1.pdf) 。后来共识尚未形成：其后是否成为工业界主流做法，公开材料中未见后续采纳证据，属学术进展、工业采纳未确认。

对 AI 路由的含义：任何学习到的路由策略如果不能给出死锁自由证明，在工业界就只能退化为「建议器」而非「决策器」。2026 年 9 月 24 日发表的 ML 路由综述（48 项研究，2015–2026，PRISMA-ScR 方法）把「缺乏死锁自由保证」列为三大系统性缺口之首（另两项是「规模止于小 mesh」与「过度依赖合成流量」）。来源：[https://www.mdpi.com/2504-4990/8/10/296](https://www.mdpi.com/2504-4990/8/10/296)

### 学习路由：从 Q-routing 到深度强化学习

学习路由的基本建模是把逐跳选路写成马尔可夫决策过程：状态是邻居拥塞/队列占用，动作是下一跳，奖励是延迟或能耗的负值。以下收益均为原作者报告的数字。

| 代表性工作 | 年份/出处 | 创新机制 | 报告的收益（原文数字） | 实验条件与局限 |
| --- | --- | --- | --- | --- |
| Q-routing 类方法（Boyan–Littman 传统在 NoC 的移植；多篇变体） | 2010 年代起多篇，综述见 MDPI 2026 | 每路由器维护 Q 表，用邻居反馈估计到目的地的全局拥塞 | 各变体在合成流量上优于 XY/自适应基线 10%–20% 量级 | 小 mesh（多为 4×4、8×8）、合成流量为主；Q 表随网络规模平方增长 |
| Q-RASP（Khan–Pasricha，Colorado State） | arXiv:2307.11712（2023 年 7 月）；专利申请 2025 年 11 月公开 | 区域感知拥塞代价（路径竞争优先于时延）加共享路径经验更新机制；低精度 Q 值压缩面积 | 平均包延迟最多改善 18.3%，每包能耗最多降低 6.7%（相对当时最优的 RL 路由基线）；路由器面积开销约 5.67% | 与 CrQ、QR、BiLCQ 等 RL 基线对比，合成流量；真实负载验证未在正文中体现；收益是「最多」（up to），非平均 |
| 深度强化学习路由（含 CNN 拥塞预测、GNN 方法） | 2015–2026 年综述覆盖的 48 项研究 | 用 CNN/GNN 从流量历史预测拥塞热点，再指导选路 | 各论文自报的预测精度与延迟收益差异大，难以横向比较 | 推理开销、训练数据来源、死锁保证三项在多数论文中缺失；综述明确指出可复现性差 |
| 尖峰神经网络（SNN）拥塞预测（Javed 等，Ulster） | J. Parallel Distrib. Comput., 2021 年 8 月，154:82–93 | 用 LIF/SRM 两种 SNN 模型从路由器缓冲占用时序中提前识别热点 | 提前 30 个时钟周期预测热点，LIF 模型准确率 88.28%–96.25%、精确率 82.09%–96.73% | 合成流量加实时多媒体应用仿真；SNN 硬件实现成本未评估；DOI：[https://doi.org/10.1016/j.jpdc.2021.03.013](https://doi.org/10.1016/j.jpdc.2021.03.013) |

方法论判断：Q 表方法的可贵之处是「硬件账单小」——Q-RASP 的卖点恰恰是低精度 Q 值把面积开销压到约 5.67%；而深度方法的问题不在精度，在「每跳推理的面积/功耗/延迟账单」与「学出的策略能否被验证」。这也是 2026 年综述标题强调「硬件开销」的原因。

### 拥塞控制与功耗管理：工业界最先落地的学习点

Yadav 等（威斯康星–IISc–Intel，arXiv:2302.12779，2023 年 2 月）针对工业级无缓冲（bufferless）NoC 提出轻量机器学习拥塞控制：用流量特征训练可解释的决策树，在拥塞形成前节流注入。作者报告：在 6×6 工业 NoC 上，相对已有拥塞控制方法，公平性与内存读带宽最高提升 114%，开销低于 0.01%。来源：[https://arxiv.org/pdf/2302.12779](https://arxiv.org/pdf/2302.12779)

这是 arXiv 预印本，同行评议状态未确认，且「工业 NoC」的具体结构未公开，数字不可直接外推到有缓冲 NoC。尽管如此，它是公开材料中找到的唯一一篇「工业界作者加真实 NoC 结构加可解释模型」的学习型 NoC 论文，方法论上比纯学术的 DRL 路由更接近可部署。

### 拓扑搜索与设计空间探索：AI 最成熟的 NoC 落点

- **NetSmith（Green–Thottethodi，arXiv:2404.02357，2024 年 4 月 2 日提交）**：把拓扑发现写成混合整数线性规划（MILP），输入为路由器布局、链路延迟模型与最大可接受链路延迟，输出拓扑、最短路径路由表与无死锁虚拟通道分配表。作者报告：在 interposer 网络场景下，相对专家设计与既往综合方法，吞吐量高 50%–75%，平均跳数低 8%–13.5%，PARSEC 全系统仿真平均加速最高 11%。来源：[https://arxiv.org/html/2404.02357v1](https://arxiv.org/html/2404.02357v1) 。这是 arXiv 预印本，发表 venue 未确认；MILP 的求解时间随规模增长，论文本身聚焦 chiplet interposer 网络而非通用片内 NoC，外推需谨慎。
- **MCTS+RNN（Todorov 等，ACM TODAES，2020 年 8 月）**：把应用专属 NoC 的设计空间探索建模为 MDP，用蒙特卡洛树搜索做启发式，并用循环神经网络替代昂贵的周期精确 SystemC 仿真来估计延迟。在相同代价函数与探索预算下，MCTS 优于模拟退火与遗传算法。来源：[https://dl.acm.org/doi/10.1145/3403584](https://dl.acm.org/doi/10.1145/3403584) 。这是方法论最完整的「学习加速 NoC 探索」工作之一，但其 RNN 延迟估计器的泛化能力（任意 NoC 架构）只在论文自报的实验范围内成立。
- **应用映射综述（Bilal 等，CMES，2026 年 1 月 29 日发表）**：系统梳理 AI 驱动的 NoC 应用映射与调度，覆盖静态/动态/混合与机器学习方法，结论是「轻量学习模型加分层映射」是未来方向。来源：[https://cdn.techscience.cn/files/CMES/2026/TSP\_CMES-146-1/TSP\_CMES\_74902/TSP\_CMES\_74902.pdf](https://cdn.techscience.cn/files/CMES/2026/TSP_CMES-146-1/TSP_CMES_74902/TSP_CMES_74902.pdf)

对比小结：设计时的学习（拓扑搜索、设计空间探索、映射）之所以比运行时的学习（路由）成熟，是因为设计时可以离线验证、可以容忍小时级求解时间、且死锁可由构造保证；运行时的学习则要在纳秒级做决策、还要自证无死锁。两者不要混为一谈。

### 评估指标与可复现性：三代仿真器的分工

| 仿真器 | 语言/层次 | 强项 | 局限 |
| --- | --- | --- | --- |
| BookSim 2.0（2013） | C++，周期精确 | 拓扑/路由/流控/路由器微架构可配；以 RTL 实现验证过精度；NoC 路由论文的事实标准对照 | 无全系统（CPU/内存）模型，需另接流量；功耗需外挂 Orion/DSENT |
| Garnet / Garnet 2.0 / HeteroGarnet（2009/后续） | gem5 内，周期精确 | 全系统仿真（配 Ruby 缓存一致性）；Garnet 3.0 支持异构互连、SerDes 与跨时钟域建模 | gem5 本身编译与配置重；Garnet 1.0 已不再维护（gem5 文档原话） |
| Noxim（2015 论文；仓库持续更新，指南 2026 年 4 月 22 日版） | SystemC，周期精确 | 上手快、YAML 配置、带功耗模型与回归套件；支持 mesh 与蝶形/基线/Omega 等拓扑及无线扩展 | 精度与规模弱于 BookSim/Garnet；早期版本只支持 2D mesh |

来源：BookSim 手册 [https://github.com/booksim/booksim/raw/refs/heads/master/doc/manual.pdf](https://github.com/booksim/booksim/raw/refs/heads/master/doc/manual.pdf) ；Noxim 用户指南 [https://raw.githubusercontent.com/davidepatti/noxim/master/doc/Noxim\_User\_Guide.pdf](https://raw.githubusercontent.com/davidepatti/noxim/master/doc/Noxim_User_Guide.pdf) ；gem5 HeteroGarnet 文档 [https://www.gem5.org/documentation/general\_docs/ruby/heterogarnet/](https://www.gem5.org/documentation/general_docs/ruby/heterogarnet/)

可复现性判断：三者均为开源，BookSim 与 gem5/Garnet 是论文实验的默认组合；但「同一组参数在不同仿真器上结果可比」并不成立——流量模型、路由器流水线深度、功耗模型三处假设不同，结果只能在同一仿真器内比较。这是 NoC 论文数字难以横向比较的结构性原因。

### 商业产品与工具进展

以下所有产品均为授权制 IP，公开资料中无标价；凡写「宣称」处均为厂商声称，未经独立验证。产品状态截至 2026 年 11 月 21 日。

| 产品 | 厂商 | 关键版本与日期 | 当前可证实状态（截至 2026-11-21） | 适用场景与限制 |
| --- | --- | --- | --- | --- |
| FlexNoC | Arteris | 2009 年首发（据 Arteris 官方博客，首发即宣称 >1GHz）；FlexNoC 5 于 2023 年 2 月 22 日发布，主打物理感知 | 现役主力非一致性 NoC IP；官方数据表称已部署于超过 30 亿颗芯片（厂商口径）；2026 年 5 月李想（Li Auto）L9 自研智驾 SoC 采用 FlexNoC 5 加 Magillem（5nm，2560 TOPS 宣称算力） | 移动、汽车、数据中心等异构 SoC；非一致性，需另配 Ncore 做一致性；物理感知能力依赖后端流程配合 |
| Ncore | Arteris | v1.5 于 2016 年 5 月 24 日发布（第三个版本），支持 1–8 个全一致 agent 端口、可配 snoop filter 与 proxy cache | 现役一致性互连 IP；官方数据表称支持 CHI/ACE/ACE-Lite/AXI，可配最后一层缓存与 QoS 感知仲裁 | 异构多核、AI/汽车 SoC 的一致性域；与 FlexNoC 搭配使用；一致性协议的可配性即复杂性来源 |
| FlexGen | Arteris | 2025 年 2 月 18–19 日发布，基于 FlexNoC 5 加 AI 驱动自动化 | 现役；2025 年 6 月 26 日获 AI 工程创新奖；早期客户 Dream Chip 在 Zukimo 1.1 ADAS SoC 上使用，反馈为「数分钟内生成 floorplan 自适应拓扑」 | 宣称 10 倍生产力、线长减 30%、延迟减 10%、人工调整减 90% 以上——均为厂商声称，无独立复核；当前聚焦非一致性 NoC，一致性方向仍在开发中（据 Embedded 2025 年 6 月报道） |
| CoreLink CMN-600 | Arm | 2016 年 9 月 27 日发布；技术手册 r3p2（2020 年） | 已被 CMN-700 接替为新设计首选，但仍在既有产品中服役；AWS Graviton2 与 Ampere Altra 均采用 CMN-600（据 WikiChip 2021 年报道） | 至多 128 核、8×8 mesh、上限 128 MiB 系统缓存；面向 Armv8-A 服务器/基础设施 SoC |
| CoreLink CMN-700 | Arm | 2021 年 4 月 27 日发布（随 Neoverse V1/N2） | 现役 Arm 基础设施互连主力；单 die 至多 256 核、系统 512 核，系统缓存上限 512 MiB，支持 PCIe Gen5/CXL/DDR5/HBM3 | Neoverse 服务器 SoC；多芯片（multi-chip）场景是其相对 CMN-600 的主要增量；与 Arm CPU 生态强绑定 |
| CoreLink CI-700 / NIC-400 等 | Arm | NIC-400 为更早一代 AMBA 互连（2010 年代初）；CI-700 为一致性互连系列之一 | 各型号的当前在售状态未逐一确认，不展开 | 历史对照：从总线矩阵（NIC）到一致性网络（CCN）再到 mesh（CMN）是 Arm 互连的三代演进 |
| Synopsys / Cadence | Synopsys、Cadence | Synopsys 与 Arteris 在 2009 年 1 月 30 日宣布 DesignWare DDR 控制器与 Arteris NoC 的集成 | 两家均未发现与 Arteris/Arm 对位的独立品牌 NoC 织构 IP 产品线；其角色是 DDR/PCIe 等接口 IP、验证 IP 与互连建模工具的供应商；Cadence 侧未找到可核实的独立 NoC 产品页 | 不要把「有互连相关 IP」等同于「有 NoC 织构 IP」；AI SoC 的互连/内存分析更多体现在其虚拟原型与建模工具中 |
| SiFive 互连 | SiFive | — | 未找到 SiFive 独立 NoC IP 的官方产品页，不杜撰产品名与功能 | RISC-V 生态的互连多依赖 CHI/AXI 标准与第三方 NoC IP，需后续核查 |

商业判断：NoC IP 市场的真实结构是「两强加长尾」——Arm（自研、绑定自家 CPU）与 Arteris（第三方、可授权、处理器无关）是唯二有公开产品线与量产证据的玩家；Synopsys/Cadence 处在互连的上下游而非织构本身。FlexGen 的出现说明竞争焦点正从「织构本身」转向「织构的自动生成」——而这正是学术界设计空间探索/拓扑搜索工作迟到了十年才在产品里兑现的版本。

FPGA 对照：FPGA 的片上互连长期以可编程布线为主，NoC 更多以软核/硬化 IP 形式出现；新一代器件开始集成硬化 NoC，但具体型号与发布时间未逐一确认，不展开型号对照。核心差异是：FPGA NoC 的约束是布线资源与时序收敛，ASIC NoC 的约束是面积/功耗/物理感知，两者的「AI 优化」目标函数并不相同。

### 开源与实践路线

**可直接用的开源资产**

- **BookSim 2.0**：C++ 周期精确仿真器，配完整手册（[https://github.com/booksim/booksim/raw/refs/heads/master/doc/manual.pdf](https://github.com/booksim/booksim/raw/refs/heads/master/doc/manual.pdf) ）。NoC 路由论文的默认实验平台。
- **gem5 + Garnet 2.0/3.0**：全系统仿真，Garnet 3.0（HeteroGarnet）支持异构互连与 chiplet 场景建模，文档见 [https://www.gem5.org/documentation/general\_docs/ruby/heterogarnet/](https://www.gem5.org/documentation/general_docs/ruby/heterogarnet/) 。注意 Garnet 1.0 已不再维护，应使用 Garnet 2.0/3.0。
- **Noxim**：SystemC 仿真器，2026 年 4 月 22 日版用户指南见 [https://raw.githubusercontent.com/davidepatti/noxim/master/doc/Noxim\_User\_Guide.pdf](https://raw.githubusercontent.com/davidepatti/noxim/master/doc/Noxim_User_Guide.pdf) ，含回归套件 `./regression.sh`，适合快速上手与教学。
- **OpenPiton（普林斯顿，ASPLOS 2016）**：开源多核研究框架，含三片 2D mesh NoC 与目录式缓存一致性协议，25 核 Piton 芯片已流片验证（IBM 32nm），可跑完整 Debian Linux。论文见 [https://cacm.acm.org/research/openpiton/](https://cacm.acm.org/research/openpiton/) ，微架构文档见 [https://parallel.princeton.edu/openpiton/docs/micro\_arch.pdf](https://parallel.princeton.edu/openpiton/docs/micro_arch.pdf) 。这是公开材料中找到的唯一「RTL 级开源 NoC 加全系统」组合。
- **NetSmith（arXiv:2404.02357）与 MCTS+RNN（ACM TODAES 2020）**：前者是 MILP 拓扑发现框架，后者是学习加速的设计空间探索方法；两者均有论文公开，代码仓库的当前可用状态未确认，复现前需先确认仓库链接。

**最小验证实验（建议，未运行）**

实验 A：复现 Q-RASP 的收益边界（路由学习）

1. 在 BookSim 2.0 中搭建 8×8 mesh，配置 XY 路由（基线）、经典 Q-routing、Q-RASP 三组；
2. 流量：先用均匀随机（uniform random）与转置（transpose）合成流量扫注入率，再用 PARSEC 轨迹（若可获得）做真实负载对照；
3. 记录：零负载延迟、饱和吞吐、平均包延迟、每包能耗（外挂 Orion/DSENT 估算）；
4. 成败判断：若 Q-RASP 相对 Q-routing 的延迟收益在合成流量上复现出 10% 以上、且在真实负载上不为负，则「方法有效」成立；若收益只在某一种合成流量上出现、或 16×16 规模下消失，则结论应写为「收益依赖流量与规模」，而非「方法普适」。死锁测试必须单列：构造高注入率加热点流量，检查是否出现停滞。

实验 B：复现 NetSmith 的拓扑发现（设计时优化）

1. 取 NetSmith 论文中的 interposer 场景参数（路由器布局、链路延迟模型）；
2. 用论文方法生成拓扑，与 mesh、Butter Donut、Double Butterfly 等专家拓扑在同一 BookSim 配置下对比；
3. 记录：平均跳数、饱和吞吐、PARSEC 全系统加速；
4. 成败判断：以「吞吐量提升是否达到论文声称的 50%–75% 区间下限」为通过线；同时记录 MILP 求解时间随路由器数量的增长曲线——若求解时间爆炸，则该方法在更大规模下的实用性存疑，这本身就是有价值的阴性结果。

实验 C：Noxim 快速上手（教学级）

按 Noxim 用户指南执行 `./build.sh` 与 `./regression.sh`，跑通默认 YAML 配置，输出平均延迟与吞吐；成败判断：回归套件全部通过即为成功；若构建失败，优先检查 SystemC 依赖版本而非修改仿真器代码。

**实践路线的提醒**

- 不要把「论文数字」当成「产品数字」：Q-RASP 的 18.3% 与 NetSmith 的 50%–75% 都是「在作者设定的实验条件下、相对作者选定的基线」的结果，换流量、换规模、换功耗模型都会变。
- Chisel 生成器缺口：未找到可核实的、具名且有公开仓库的 Chisel NoC 生成器项目；Chipyard 等 RISC-V 生态确有 NoC 相关组件，但其与「NoC 生成器」的对应关系未经核实，不展开。后续追踪时应先确认仓库与文档再写入。

### 工程判断与待追踪问题

**工程判断：**

1. **设计时 AI 先行，运行时 AI 慎行。** 拓扑搜索、设计空间探索、映射这三类离线优化已有可复现的方法与产品形态（NetSmith 到 FlexGen 的链路是真实存在的），应作为 AI×NoC 的首选落地；在线学习路由仍应视为研究课题，部署前必须补齐三项：死锁自由证明（或逃逸通道兜底）、面积/功耗账单（每路由器增加的表与逻辑）、真实负载验证（而非仅合成流量）。
2. **仿真器选型决定结论的可信度。** 路由论文用 BookSim，系统论文用 gem5/Garnet，教学用 Noxim；三者结果不可直接横向比较。任何「NoC 优化 X%」的说法都必须同时报出仿真器、流量、规模与功耗模型，否则不具备工程意义。
3. **商用 NoC 的护城河是「物理感知加验证加生态」，不是路由算法。** FlexNoC 5 与 FlexGen 的卖点是时序收敛、线长、QoS 与功能安全，而不是更聪明的路由；Arm CMN 的护城河是与 Neoverse CPU 与 CHI 协议的绑定。学术界若只优化延迟/吞吐，会系统性低估产品的真实约束。
4. **Chiplet 没有简化 NoC，反而增加了 NoC 的职责。** 片内 NoC 现在要同时回答：哪些流量留在 die 内、哪些走 UCIe/BoW 出 die、出 die 的流量如何与片内 QoS 对齐、跨 die 的一致性消息如何避免死锁。这些问题在 2026 年 11 月 21 日之前没有形成标准答案，是 NoC 领域最值得追踪的开放方向。

**待追踪问题：**

- Q-RASP 专利（20250348457）后续是否进入产品化？学习路由的专利化是否意味着工业界开始认真对待在线学习？
- FlexGen 的 10 倍生产力、线长减 30%、延迟减 10% 是否有第三方或客户公开复核？Dream Chip 之外的第二家客户证据何时出现？
- UCIe 2.0（2024 年 8 月，据二手资料）与 BoW 规范的后续版本是否开始定义与片内 NoC 的 QoS/流控接口？片内 NoC 与 die-to-die 链路的联合仿真工具有无出现？
- 2026 年 9 月 ML 路由综述提出的 GNN、联邦学习、脉冲模型三个未来方向，未来 12 个月内有无出现带硬件综合结果的跟进工作？
- SiFive 与 Chisel 生态的 NoC 生成器：先核实仓库与文档，再决定是否值得单独立项追踪。
- Garnet 3.0（HeteroGarnet）在 chiplet/interposer 场景的建模能力是否被后续论文广泛采用？还是停留在 DAC 2020 的 Kite 一篇？

### 说明

- 历史跨度：1987 年（Dally–Seitz 死锁理论）至 2026 年 11 月 21 日，主体为 2000–2026 年的 NoC 发展；2000 年之前的内容限于死锁理论两篇奠基工作，不展开更早的并行机互连史。
- 商业产品状态（FlexNoC 5、FlexGen、Ncore、CMN-600/700、UCIe）截至 2026 年 11 月 21 日；其中 FlexGen 获奖（2025 年 6 月 26 日）与 Li Auto 采用 FlexNoC 5（2026 年 5 月 19 日通稿）为最新公开动态。
- 来源以论文原文（DAC/DATE/ISCA/ISPASS/ASPLOS/ACM TODAES/JPDC）、arXiv 预印本、厂商官方新闻与数据表、gem5/BookSim/Noxim 官方文档为主；二手转述（WikiChip、SemiWiki、EDN、Embedded 等）仅用于交叉印证产品采纳事实，关键数字均以官方来源为准。
- 一项未采纳来源：检索中出现一篇自称 GNN+MLP+PPO 联合优化 DVS 与路由、节能 28% 的 [freederia.com](http://freederia.com) 文章，因该站为内容农场式聚合、无可核查的会议/期刊出处，未作为证据。
- 文中关键数字均为原作者或厂商报告，未经独立复现：Dally–Towles 面积估算 6.6%（2001）；Q-RASP 延迟改善至多 18.3%、能耗降低至多 6.7%、面积开销约 5.67%（2023）；NetSmith 吞吐量高 50%–75%、跳数低 8%–13.5%、PARSEC 加速至多 11%（2024 预印本）；SNN 拥塞预测准确率 88.28%–96.25%（2021）；Yadav 等公平性/带宽最高提升 114%、开销低于 0.01%（2023 预印本）；FlexGen 厂商声称 10 倍生产力、线长减 30%、延迟减 10%（2025，未经独立验证）。跨论文数字因数据与划分不同不可直接比较。
- 文献缺口：部分论文（Duato 1993 TPDS 原文、Dally–Seitz 1987 原文、Xpipes 2003 ICCD 原文）通过课程页与综述引用核实，未逐篇下载全文核对；NetSmith、Yadav 等 arXiv 预印本的同行评议状态未确认；2026 年 9 月的 ML 路由综述（MDPI）结论截至 2026 年 9 月，不含 10–11 月的新工作。
- 产品材料缺口：SiFive 互连、Cadence 独立 NoC 产品、Chisel NoC 生成器三项未找到可核实的官方产品页；Synopsys/Cadence 的互连角色按 2009 年 Synopsys–Arteris 集成通稿与公开产品结构描述；FlexNoC 2009 年首发的精确日期未确认；BoW 规范的精确发布日未确认（只确认其为 OCP ODSA 的开放 PHY 规范）；UCIe 1.1（2023 年 8 月）与 2.0（2024 年 8 月）的版本信息来自二手汇总，未核对联盟官方发布页。
- 未确认事项汇总：FlexNoC 首发精确日、Xpipes 之前 NoC 商业化细节、SPIN 理论的工业采纳、NetSmith 代码仓库可用性、MCTS+RNN 的 RNN 泛化边界、FPGA 硬化 NoC 具体型号、SiFive/Cadence/Chisel 三项产品存在性。
