---
title: AI × EDA｜Cadence 公布瑞萨 Super Agent 评估，Mistral 发布开源模型
date: '2026-12-18'
channels:
- AI
tags:
- AI × EDA
- 日报
url: /articles/43a3b5ad31a981ff9be0d2dad90c2bfb/
---

覆盖时段：2026-12-17 09:00 至 2026-12-18 09:00（北京时间）

## 要点

1. **产业**：Cadence 公布瑞萨电子对其三款 AI Super Agent 的跨部门评估：InnoStack 在 8 个部门 119 个用例中把工程工时从 6,153 小时降至 398 小时（时间加权降幅 94%）；Mistral 发布开源权重模型 Mistral 5 Nano/Flash，并在 NVIDIA 的 CVDP 芯片设计基准上给出与闭源前沿模型的相对对比。两组数字均为厂商自报，未经独立验证。
2. **学术**：六项重点：RTLStrategist 让多 agent RTL 生成的工作流本身可学习、可修订，三基准宏平均 Pass@1 84.11%、token 少 60.4%（已录用 AAAI 2027）；Triptych 把 RTL 调试评估拆成定位、断言、激励三项可诊断任务，7 个 agent 语句定位仅 54.0%、激励生成 46.5%；PCBUnit 给电路板补上以 datasheet 为预言机的单元测试，检查器件数达裸 agent 的 2.8 倍。
3. **开源**：Surelog 新增 surelog-mcp——以 MCP 把驻留的 UHDM 设计模型开放给 agent 做导航、编辑与重编译；OpenROAD 详细布线核心重构使 66 个设计的 DRT 总时间下降 30.8%，OpenSTA 流式读取把 96.6 万弧合成库的峰值内存从 6.8GB 降到 2.5GB；Yosys 修复一处静默错误：会回绕的加法被放入 DSP 预加器时乘积出错且无警告。
4. **产品**：Moores Lab 基准挑战的官方获奖名单仍未公布——已过规则页所写的公布时刻约一天，最终榜单冻结不变，前三为 Richard Wang 100.0、Kanishk Sama 99.9、Yezir Hasan 99.8（平台口径）；名单公布日期存在规则页与 LinkedIn 宣传帖两个口径，尚未澄清。
5. **社区**：SemiWiki 圆桌讨论「流片前的 AI」：共识是三年内 AI 将写大部分架构模型与建模代码，但流片决策前须人工复核；生成变便宜之后，验证负担反而加重。

---

## 产业动态

### Cadence × 瑞萨：AI Super Agent 跨部门评估，119 个用例工时降 94%

Cadence 与瑞萨电子（Renesas）于 12 月 17 日联合公布瑞萨对 Cadence InnoStack、ChipStack、ViraStack 三款 AI Super Agent 的跨部门评估结果，覆盖数字实现与签核、RTL 设计与验证、模拟工艺迁移。关键数字均为厂商与客户联合发布的评估口径，未经独立复现：InnoStack 在 8 个部门 119 个用例中将工程工时从 6,153 小时降至 398 小时，时间加权降幅 94%，其中 91 个用例降幅不低于 80%；代表性案例包括 3D-IC 设计流程生成由 20 天缩至 1.5 天、MBIST 布局影响分析由 14 天缩至 0.5 天、扫描环境脚本由 16 小时缩至约 10 分钟。ChipStack 在预置评估环境中 30 分钟内完成一次 RTL 升级（人工估计 2–3 天），瑞萨评估团队称选定 RTL 任务效率提升最高 10 倍；ViraStack 用于模拟工艺迁移与优化，未给量化数字。瑞萨计划扩大部署，把成功流程沉淀为可复用的 agent skills，并标准化输入、输出与评审标准。

**为什么重要**：这是 Cadence agentic EDA 迄今公开的规模最大的一次客户侧量化评估——119 个用例、8 个部门、由客户 EDA 负责人具名背书，证据等级高于单点案例。但 94% 是时间加权口径而非单项任务平均，ChipStack 数字来自预置评估环境，距离「在真实项目节奏下可复现」仍有一步；瑞萨「把流程沉淀为 skills 并标准化评审」的后续动作，反而是这类评估能否转化为长期生产力的关键变量。

来源：[https://www.businesswire.com/news/home/20261216560266/en/Cadence-Agentic-AI-Delivers-Major-Engineering-Productivity-Gains-for-Renesas-Automotive-Designs](https://www.businesswire.com/news/home/20261216560266/en/Cadence-Agentic-AI-Delivers-Major-Engineering-Productivity-Gains-for-Renesas-Automotive-Designs)

### Mistral 5 Nano/Flash 发布：在 CVDP 芯片设计基准上与闭源前沿模型同表对比

Mistral 于 12 月 17 日发布开源权重模型 Mistral 5 Nano（950 亿总参数、70 亿激活，单张 Hopper 可运行）与 Flash（4,220 亿总参数、240 亿激活）的预览版，修改版 MIT 许可。发布文专门用一节讲芯片设计场景：在 NVIDIA 的 CVDP 基准（以开源 EDA 仿真器评估真实 RTL 设计与验证任务）上，Flash 超过 DeepSeek V4.1、距大得多的 Kimi K3.1 约 2 分以内、距闭源前沿模型 Gemini 4 Neon 与 Opus 5.5 约 5 分；正文未给出 CVDP 绝对分，仅有图表。Flash 在 AA Intelligence Index 为 40.4；API 定价 Flash 输入 0.21 美元/百万 token、输出 0.60 美元，Nano 输入 0.105 美元、输出 0.30 美元。以上均为 Mistral 自报，未经独立验证。

**为什么重要**：这是此前「Mistral×NVIDIA 公开 EDA 基准」承诺的实质进展——开源权重模型首次在公开的芯片设计基准上与闭源前沿模型同表对比，且卖点直指 EDA 场景最敏感的问题：硅 IP 不能出境，模型可以在主权或内网基础设施上运行。CVDP 的绝对分与复现条件未在正文披露，相对差值能走多远，要等第三方在同一基准上复跑。

来源：[https://daily.ruro.in/news/mistral-5-nano-and-flash-mxsojnpf](https://daily.ruro.in/news/mistral-5-nano-and-flash-mxsojnpf) ；[https://onthewire.ai/article/daily-update-18-december-2026-mistral-releases-preview-open-weight-mistral-5-mod](https://onthewire.ai/article/daily-update-18-december-2026-mistral-releases-preview-open-weight-mistral-5-mod)

### 其他动态

- **Siemens Innexis ANA 登陆 Google Cloud**：虚拟 SoC 软件开发环境 Innexis ANA 支持部署于 Google Cloud C4A metal（Axion 处理器），现为 beta、计划 2027 年初正式可用，属系统级验证与硬件辅助验证的云化延伸。[https://news.siemens.com/en-us/siemens-innexis-google-cloud-arm/](https://news.siemens.com/en-us/siemens-innexis-google-cloud-arm/)
- **InCore Semiconductors 完成 Series A**（金额未披露）：ENRISSION India Capital 新入、Peak XV 跟投，资金用于从 RISC-V 核 IP 扩至 RISC-V 与 AI IP 全栈组合。[https://peepalsglobal.com/business/article/incore-semiconductors-series-a-enrission-india-capital-peak-xv-risc-v-ai-chip-ip-chennai-2026-12-18](https://peepalsglobal.com/business/article/incore-semiconductors-series-a-enrission-india-capital-peak-xv-risc-v-ai-chip-ip-chennai-2026-12-18)
- **Vertical 完成 1,500 万美元种子轮**：云端「autonomous engineer」agent 自主跑硬件设计—仿真—校验闭环，但客户在航空航天、聚变、裂变等机械工程领域，非芯片设计，无具名客户与精度数据。[https://dealannouncements.com/articles/vertical-raises-15m-seed-to-build-autonomous-hardware-engineer](https://dealannouncements.com/articles/vertical-raises-15m-seed-to-build-autonomous-hardware-engineer)
- **追踪项无新进展**：Synopsys Autopilot 仍无 GA 公告（承诺 2026 年底，剩约 13 天）；Voltai Bitlevel 仍无定价与第三方复现，仅开放 demo 预约；BIS 背面供电管制评论期内，厂商仍未发布官方合规表态；Cadence Maestro 无新具名客户。

---

## 学术研究

本节前三项为周三批次补报、后三项为周四批次，v1 时间标注于各条目。

### RTLStrategist：让多 agent 的工作流本身可学习、可修订（arXiv:2612.28436）

多 agent RTL 生成的可靠性不只取决于模型与工具反馈，还取决于工作流如何决定电路表示、证据获取与修复目标；任务与预定义工作流错配时，会产生无诊断价值的证据、冗余工具调用或误导的修复。RTLStrategist 把工作流设计本身做成可按任务自适应、可修订的对象：Strategy Planner 预测并修订类型化的策略草图（语义风险、证据效用、资源、约束、工作流族），Workflow Realizer 将其映射为在预算内编排专用 agent 与 EDA 工具的 WorkflowSpec；失败时由 EDA 证据决定内环修复或外环重规划。作者报告：三个 RTL 基准宏平均 Pass@1 84.11%，比最强外部多 agent 基线高 10.16 个百分点；VerilogEval-v2-ext 上 Pass@1 94.58%，原始模型 token 用量比该基线少 60.4%。论文已录用 AAAI 2027 主技术轨，代码已公开。

**为什么重要**：它把「工作流与任务的对齐」从人工调参变成可学习、可修订的设计变量，并同时给出通过率与 token 成本两个方向的改善；与本期 Triptych 的「评估要可诊断」互为表里——一边拆解失败发生在哪一步，一边让流程按证据改道。

来源：[https://arxiv.org/abs/2612.28436](https://arxiv.org/abs/2612.28436) （v1 2026-12-17）

### Triptych：把 RTL 调试评估拆成定位、断言、激励三项（arXiv:2612.26821）

现有 RTL agent 基准通常只评每个 bug 的单一端到端结果（如 patch 通过率），看不出失败源于故障定位、不变式表达还是测试生成。Triptych 为 130 个 RTL bug 各标注三件互锁参考——根因陈述、可检出违规的断言、正/负激励——三者在协仿真中互验，并分别给故障定位、断言生成、激励生成三项任务打分，另有设计理解探针。作者报告：1,300 个任务实例、覆盖 122,888 行 RTL 与 6 个处理器/SoC 设计；7 个带仓库导航工具的 LLM agent 平均模块定位 F1 83.0%、语句定位 54.0%、断言生成 61.4%、激励生成 46.5%；三项任务分数弱相关（平均 Spearman 0.11–0.21）。摘要未述代码公开与会议录用。

**为什么重要**：它给出了当前 RTL agent 的能力剖面——找对模块不难，难的是语句级定位与生成能触发 bug 的激励；三项分数互为弱代理，意味着只看通过率的排行榜会系统性掩盖短板。对评估设计而言，「参考答案之间互验」是比人工标注更便宜的自洽性来源。

来源：[https://arxiv.org/abs/2612.26821](https://arxiv.org/abs/2612.26821) （v1 2026-12-16）

### PCBUnit：给电路板补上以 datasheet 为预言机的单元测试（arXiv:2612.27211）

AI agent 能设计电路板，却没有单元测试检查自己的修改：设计规则检查只覆盖制造商的几何规则，不覆盖每个器件 datasheet 中的电气限值，违规要等打板后数周才暴露。PCBUnit 的观察是测试预言机已经写在 datasheet 与标准里：每个器件按物理类别建格，agent 填写失效模式与所引限值并写仿真，harness 独立计算误差带并判分——agent 不能给自己判分；仿真无法判定的项转为安全的台架测试步骤。作者报告：15 块开源板上，检查的器件数是同等仿真器与 datasheet 的裸 agent 的 2.8 倍，每个限值均引自所引页面，来自已验证仿真器的判定数 25 倍，台架计划残留风险 0.1%（对照 82%），且无可损坏板子的步骤。摘要未述代码公开与会议录用。

**为什么重要**：它补上 AI 硬件设计闭环中缺失的验证环节，并再次示范「生成与裁决分离」——判分权在 harness 与 datasheet，不在 agent。板级设计的电气限值验证此前是流程空白，这套「预言机现成、只需结构化引用」的思路可迁移到任何有 datasheet 的器件选型场景。

来源：[https://arxiv.org/abs/2612.27211](https://arxiv.org/abs/2612.27211) （v1 2026-12-16）

### ATLAS：面向 AMD AI Engine 的 agentic 代码生成与数据集（arXiv:2612.27623）

AMD AI Engine（AIE）是空间加速器，编程门槛高于 GPU/CUDA，LLM 生成代码在此类目标上缺少带人工参考的评估。ATLAS 提供 agentic 工具链与数据集：以「实现—评估—诊断」环生成单 tile 与算子级 AIE 程序，用 skills 封装硬件知识；数据集含人工调优参考设计与可复用参考测试。作者报告：数据集 180 个单 kernel 与 34 个算子级设计点（AIE-ML v1 / VEK280），代码生成正确率 100%，单 tile 与算子任务平均性能分别为人工参考设计的 8.17 倍与 2.21 倍，加 skills 后算子性能提升 15%–83%（随后端模型而异），并演示向 AIE-ML v2 的可移植性。摘要未述代码公开链接与会议录用。

**为什么重要**：它把 agentic 代码生成从 GPU 扩展到编程模型更陌生的空间加速器，并给出可复现的评估集；「skills 封装硬件知识」的增益随模型而异，说明知识注入的边际价值取决于基座模型本身的先验强弱。

来源：[https://arxiv.org/abs/2612.27623](https://arxiv.org/abs/2612.27623) （v1 2026-12-16）

### SEED：以执行证据进化现有最优硬件预取器（arXiv:2612.26037）

硬件预取器设计依赖专家在模式学习、元数据管理与请求生成上的取舍，既有 agentic 方法或缺乏对预取器进化的引导，或依赖不现实的引擎增设。SEED 用可解释的执行证据进化现有最优预取器：逐指令执行指标结合访存模式聚类，选出代表性指令与轨迹，agent 沿 Pattern、Trigger、Metadata、Feedback 四个方向提案，每轮仿真评估 4 个候选并保留更优者。作者报告：在 5 个最优预取器构建的 6 个系统上，仅用 SPEC CPU2006 进化，所得设计在 SPEC CPU2006/2017 与 GAP 上取得 4.15%–16.75% 几何平均 IPC 加速，显示对未见负载的泛化。摘要未述代码公开与会议录用。

**为什么重要**：它把 agentic 设计从「从零生成」推进到「在专家设计上做证据驱动的进化」——起点是已验证的最优设计，agent 只做有证据约束的增量修改，这是微架构自动化里风险更低、也更接近真实工程流程的形态。

来源：[https://arxiv.org/abs/2612.26037](https://arxiv.org/abs/2612.26037) （v1 2026-12-16）

### 混合键合 chiplet 的良率感知 I/O 规划（arXiv:2612.27558）

3D 堆叠 chiplet 的键合良率已成为关键约束，但键合失效与 pad 位置相关这一事实此前未进入 I/O 分配。作者把键合良率模型扩展加入 ESD 风险、die 边缘缺陷与机械应力模型，证明失效具位置依赖性；据此构建 I/O 优化框架，识别高风险区并在可达性约束下指导引脚分配。作者报告：示例系统上良率比随机 bump 分配提升最高 19.9 个百分点。基线为随机分配且仅一个示例系统，数字分量有限；摘要未述代码公开与会议录用。

**为什么重要**：它把良率从后验统计变成布局与分配阶段可优化的目标，是 chiplet 物理设计的新增维度；与本期 OpenROAD 的 PDN 与布线修复同属「物理约束前移到设计决策」的方向。

来源：[https://arxiv.org/abs/2612.27558](https://arxiv.org/abs/2612.27558) （v1 2026-12-16）

### 其他动态

- **Not All Dot Products Are Equal**（arXiv:2612.26952）：同模型同 MX 格式在 Hopper/Blackwell 上结果不同的根源是 MMA 累加微架构；位精确仿真框架已开源，硬件综合显示等精度区 Pareto 配置面积低 18.6%–20.4%、能耗低 16.3%–16.7%（作者报告）。[https://arxiv.org/abs/2612.26952](https://arxiv.org/abs/2612.26952)
- **SoC 验证超时的事务身份框架**（arXiv:2612.27919）：把仿真超时重构为前向进展违规，事务 UID 与协议无关进展监视器做三层诊断；在 3 个 AMBA DUT、9 个注入故障场景上首次出现即全部检出、零重跑（作者报告），短版已录用 DAC 2026 Engineering Track。[https://arxiv.org/abs/2612.27919](https://arxiv.org/abs/2612.27919)
- **HD-ViT 与 ChainCIM**（arXiv:2612.27603）：神经符号视觉模型与 RRAM-eDRAM 存算一体宏协同设计，40nm 仿真下适配块加侧记忆能耗降 16.4 倍（作者报告）。[https://arxiv.org/abs/2612.27603](https://arxiv.org/abs/2612.27603)
- **28nm FeFET CAM 延迟单元**（arXiv:2612.28809）：时域 Hamming 距离搜索的 FeFET CAM 已流片实测，二进制查询 16 种组合全对、步长约 155ps（作者报告）；属电路实现，无自动化方法。[https://arxiv.org/abs/2612.28809](https://arxiv.org/abs/2612.28809)

---

## 开源生态

### Surelog 新增 surelog-mcp：把驻留的 UHDM 设计模型开放给 agent

Surelog 合并了 surelog-mcp（#4634、#4640），一个 Model Context Protocol 服务器：以 `-parse -elabuhdm -sourceview` 编译设计并驻留 UHDM，按 source view 回答 agent 的导航查询（设计加载、顶层与层次、文件与诊断、实例与声明查找、引用与驱动/负载追踪），答案带源跨度与设计修订号。第二个里程碑补上编辑与重编译：`preview_edit` 按内容哈希校验字节范围编辑集，给出冲突、统一 diff 与影响面（包围构造、设计单元及其全部实例、生成同胞共享文本警告、预处理区域重叠），`apply_edit` 原子应用（任一冲突整集拒绝，内存 overlay，可选写盘）并重编译。同期 UHDM 新增引用节点（vpiSrcReference，#1281），使 rename 类操作能枚举全部需改跨度。

**为什么重要**：这是「为 agent 重建工具接口」在开源前端的一次完整落地——不是给命令行加聊天外壳，而是让 agent 直接对驻留的设计数据库做带修订号的查询与带冲突检查的编辑。source view 的字节级编辑保证（未触碰字节不变）使 agent 的修改可审计、可回滚，与本期 PCBUnit、RTLStrategist 的「裁决分离」是同一工程纪律在工具层的形态。

来源：[https://github.com/chipsalliance/Surelog/pull/4634](https://github.com/chipsalliance/Surelog/pull/4634) ；[https://github.com/chipsalliance/Surelog/pull/4640](https://github.com/chipsalliance/Surelog/pull/4640) ；[https://github.com/chipsalliance/UHDM/pull/1281](https://github.com/chipsalliance/UHDM/pull/1281)

### OpenROAD 详细布线核心重构：66 个设计 DRT 总时间下降 30.8%

OpenROAD 的 drt（详细布线）合并了 FlexGridGraph 搜索状态打包（#12790）：把 A\* 搜索状态与 6-bit 边掩码打包进 Node 的填充字节（Node 保持 16 字节），以 dirty-list 重置替代全网格重置。作者报告：ORFS 6 个平台 66 个设计的 DRT 总时间从 30,246 秒降至 20,926 秒（−30.8%，几何均值 −27.8%），全流程墙钟几何均值 −13.9%，DRC 输出一致。配套的内存修复（#12765）使一个 600k 单元设计的 drt 峰值内存从超过 215GB（OOM）降至 96.5GiB 并完成，结果逐位一致。全局布线侧的 CUGR 优化批（#12828、#12799、#12860、#12831）以边扁平化、logistic 缓存与溢出缓解空间索引，使 626k 网大块的 global route 加 repair\_timing 几何均值改善 6%–9%，多项附逐位一致证据；rsz 的关键路径缓存与并行扫描（#12871）使 2.1M 顶点设计的 repair\_timing 总时间下降 18.9%。

**为什么重要**：详细布线是 ORFS 流程的墙钟大头，这次重构在 DRC 输出不变的前提下把总时间压下近三分之一，且内存修复直接决定大设计「能不能跑完」。CUGR 与 repair\_timing 的连续小步优化都附逐位一致证据，说明这批提速是等价变换而非以质量换速度。

来源：[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12790](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12790) ；[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12765](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12765) ；[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12828](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12828) ；[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12871](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12871)

### OpenSTA 流式读取 Liberty：96.6 万弧合成库峰值内存 6.8GB → 2.5GB

OpenSTA 合并了 Liberty 流式读取（#533）：pin/bus/bundle 的 timing group 在组结束时即构建模型并删除其解析树，不再把整 cell 的解析树保留到 cell 结束。作者报告：公开的 1,001×1,001 合成库（1,002,001 条弧、966MB Liberty）峰值内存从 6.8GB 降至 2.5GB，asap7 RVT FF CCS 库从 230MB 降至 171MB。配套的 write\_timing\_model 优化（#532）使每输出的负载表只建一次，400 入×400 出的峰值 RSS 从 411.6MB 降至 301.1MB、写出文件逐字节一致；#537 使 write\_timing\_model 输出 `.blib` 时直接写二进制 Liberty。

**为什么重要**：Liberty 库的内存占用是签核流程在先进节点与大库场景下的真实瓶颈，流式读取把峰值从「整 cell 解析树」降到「单组」，对 ORFS 用户意味着大库场景的内存墙后移；三项变更的模型数值均不变。

来源：[https://github.com/The-OpenROAD-Project/OpenSTA/pull/533](https://github.com/The-OpenROAD-Project/OpenSTA/pull/533) ；[https://github.com/The-OpenROAD-Project/OpenSTA/pull/532](https://github.com/The-OpenROAD-Project/OpenSTA/pull/532) ；[https://github.com/The-OpenROAD-Project/OpenSTA/pull/537](https://github.com/The-OpenROAD-Project/OpenSTA/pull/537)

### Yosys 修复静默错误：会回绕的加法被放入 DSP 预加器时乘积出错

Yosys 修复了 xilinx\_dsp 的一处静默错误（#6683）：此前窄加法进乘法时，`$add`/`$sub` 被匹配进 DSP 预加器并保留进位，乘积错误且无警告——示例中 RTL 得 43,010、网表得 42,242，等价性检查失败。修复后仅当结果按乘法器读法（符号/零扩展）可容纳时才匹配预加器，覆盖 DSP48E1 与 DSP48A1 两条路径。

**为什么重要**：静默错误是综合工具最危险的缺陷类别——不报错、只产出错误硬件。这处修复的判据（按乘法器读法检查可容纳性）也提示：DSP 推断的正确性边界在「位宽语义」而非结构匹配。

来源：[https://github.com/YosysHQ/yosys/pull/6683](https://github.com/YosysHQ/yosys/pull/6683)

### nextpnr：chipdb 体积大降与静态布局竞态修复

nextpnr 的 himbaechel chipdb 体积优化（#2010）以固定分块共享与标签块去重，使 34 个文件总计从 524MB 降至 205MB（xc7a200t 60MB→15MB、GW5AST-138C 30.8MB→6.9MB），耗时更小、峰值内存相同或略小。静态布局器修复了一处数据竞态（#2007）：FFT 表此前在并行密度求解中首次调用才填表，首轮梯度更新存在读写竞态，致同种子不同布局（ice40 blinky 4/1000、xc7 blinky 1/400）；修复后全部一致。利用率检查不再计伪单元（#2008），修复合法设计被误报超限。

**为什么重要**：同种子不同布局是可复现性的硬伤，这处竞态修复使静态布局的结果重新成为种子确定函数；chipdb 体积直接关系到工具分发与 CI 成本。

来源：[https://github.com/YosysHQ/nextpnr/pull/2010](https://github.com/YosysHQ/nextpnr/pull/2010) ；[https://github.com/YosysHQ/nextpnr/pull/2007](https://github.com/YosysHQ/nextpnr/pull/2007) ；[https://github.com/YosysHQ/nextpnr/pull/2008](https://github.com/YosysHQ/nextpnr/pull/2008)

### Verilator 与 Icarus 正确性修复批：always\_comb 敏感集语义收敛

Verilator 与 Icarus 在同一窗口各自修复了 always\_comb/always\_latch 敏感集的语义问题。Verilator（直推 e818d245）把敏感集改按写前读的最长静态前缀计算：此前优化把对未写变量的读替换为对已写变量的读，块丢失该敏感而反馈不重求值。Icarus 的 #2067 保留敏感集中的未写位（写 t\[1\] 读全 t 时，t\[0\] 变化此前不唤醒块），#2068 跟踪常量打包读以避免无关位变化的误唤醒。Verilator 另修复解包数组赋值反转读到已写新值（直推 2adc5f1d，`v='{v[3],v[2],v[1]}` 此前得 2 5 2 而非 2 5 1）、条件合并忽略成员写（#9622）与跟踪空 scope 冗余发射（#9594，选单信号此前发射 66 个 scope）。Icarus 的 SDF 与 vlog95 批（#2063、#2069、#2070）修复延迟端子与层次事件控制的静默错误。

**为什么重要**：敏感集语义是仿真器与综合工具最容易分叉的角落，两个独立实现同窗收敛到「按读的静态范围计算敏感」，说明该语义正在成为共识；这类修复不改变接口，却直接决定仿真结果是否可信。

来源：[https://github.com/verilator/verilator/commit/e818d24544898a9118169a0a8a3a4de3dc9701f7](https://github.com/verilator/verilator/commit/e818d24544898a9118169a0a8a3a4de3dc9701f7) ；[https://github.com/steveicarus/iverilog/pull/2067](https://github.com/steveicarus/iverilog/pull/2067) ；[https://github.com/verilator/verilator/commit/2adc5f1d81f52de9a49e2ebf1707f5adab08b8ad](https://github.com/verilator/verilator/commit/2adc5f1d81f52de9a49e2ebf1707f5adab08b8ad)

### 其他动态

- **Surelog/UHDM 的 VHDL 覆盖与列号修复**：列号全面 32 位（此前 16 位列在行内 65,535 字节后回绕），VHDL 未声明名引用新增 EL0562 错误（回归新增 148 条全部 triage，均落在 GHDL/nvc 同样拒绝的代码上）；VHDL 仍为 Alpha 未转正，UHDM 四里程碑已标注完成。[https://github.com/chipsalliance/Surelog/pull/4604](https://github.com/chipsalliance/Surelog/pull/4604) ；[https://github.com/chipsalliance/Surelog/pull/4690](https://github.com/chipsalliance/Surelog/pull/4690)
- **OpenROAD 的 PDN 与 rsz 修复批**：PDN 三处间距判定修复消除误切与缺 via 警告，rsz 修复多 scene 下 load slew 按最差 scene 修复（此前驱动电阻被高估约 4 倍）、MBFF 尺寸调整回收关键路径 10%–20% slack（作者报告）。[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12805](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12805) ；[https://github.com/The-OpenROAD-Project/OpenROAD/pull/12789](https://github.com/The-OpenROAD-Project/OpenROAD/pull/12789)
- **CIRCT**：ImportLiberty 支持常量 0/1 函数与带符号科学计数数值，ExportVerilog 修复单过程声明块的非法输出，circt-bmc 处理自反馈寄存器。[https://github.com/llvm/circt/pull/11864](https://github.com/llvm/circt/pull/11864) ；[https://github.com/llvm/circt/pull/11885](https://github.com/llvm/circt/pull/11885)
- **Slang**：新增两项 tidy 检查（void cast 丢弃 randomize 返回值、DPI 参数四状态类型），维护者直推修复未实例化类特化的诊断抑制等四项。[https://github.com/MikePopoloski/slang/pull/2242](https://github.com/MikePopoloski/slang/pull/2242)
- **cocotb**：修复 Logic 与 Bit 的 unpickling，连带修复 pytest 报告丢失。[https://github.com/cocotb/cocotb/pull/5982](https://github.com/cocotb/cocotb/pull/5982)
- **ORFS**：sky130hd 四颗单元的 li1 电源轨移入 OBS 解决 PSM 问题，docker\_shell 映射相对 DESIGN\_CONFIG 路径。[https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/pull/4995](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/pull/4995)

---

## 产品与开发者

### Moores Lab 基准挑战：最终榜单冻结，官方获奖名单仍未公布

Moores Lab AI Benchmarking Challenge 2026 的官方获奖名单截至 12 月 18 日晚间复查仍未公布：竞赛状态为已关闭且全部投稿已评分，榜单标注为最终版，但获奖名单字段仍为空，官方博客与公开渠道均无获奖公告。规则页所写的公布时刻（北京时间 12 月 17 日 23:00）已过去约一天；主办方 12 月初的 LinkedIn 宣传帖曾写「12 月 22 日公布」，两个口径至今未被官方澄清，实际状态与 12 月 22 日口径更接近。最终榜单与截止时一致（平台口径）：投稿 268 条、参赛者 19 人，前六为 Richard Wang 100.0、Kanishk Sama 99.9、Yezir Hasan 99.8、Jagadish Rongali 99.7、Krithik Sama 99.6、Byung Kim 99.2。按规则原文，名次由未四舍五入的六维评分总分决定（每人取跨样本最佳一条），known\_bugs 只是全精度分数完全相等时的第二顺位平局裁决，本届前六无平局、未触发；前三名经最终技术复核后获奖（1,000/750/500 美元）。

**为什么重要**：榜单前三不等于已公布获奖者——正式名单还含资格与技术复核环节。在名单公布前，本期只报「最终榜单」这一既定事实；公布日期的双口径本身也说明，基准竞赛的公信力一部分来自时间表纪律。

来源：[https://benchmark.mooreslab.ai/benchmark/contests/benchmarking-challenge-2026](https://benchmark.mooreslab.ai/benchmark/contests/benchmarking-challenge-2026) ；[https://benchmark.mooreslab.ai/contests/benchmarking-challenge-2026/rules](https://benchmark.mooreslab.ai/contests/benchmarking-challenge-2026/rules)

### CoAsia SEMI 宣布「AI-native」设计战略：先行覆盖 18 个阶段中的 7 个

韩国设计服务商 CoAsia SEMI 于 12 月 17 日宣布 AI-native 设计战略，先行覆盖 18 个设计阶段中的 7 个：前端（RTL 设计与功能验证）与 ChipAgents 合作、与 Sigmantic AI 联合开发定制方案；后端物理设计部署自研 AI agent（基于其韩/台设计中心经验数据库，可用自然语言在现有 EDA 工具中执行与纠错、做时序优化）。公司自报数字未经独立验证：流程搭建时间降至约 1/34，关键任务处理速度 4.6 倍，单 block 周转由 2.5 天降至 0.5 天；目标短期整体设计生产率提升 20%、中长期 40%。

**为什么重要**：这是设计服务商（而非工具厂商）把 agent 能力产品化的样本——卖点不在模型，而在把多年设计中心的经验数据变成 agent 的可执行资产；与本期历史回顾的「数据从副产品变成资产」直接呼应。

来源：[https://www.thelec.net/news/articleView.html?idxno=16552](https://www.thelec.net/news/articleView.html?idxno=16552)

### 其他动态

- **SILICONBENCH 榜单窗口内无变化**：共评估 11 个 agent，GPT-6.3-Astra 87.2% 居首、Gemini 4 Neon 85.1%、Claude Opus 5.5 84.0%，94 个任务已被至少一个 agent 全部解出；窗口内未见新模型上榜。[https://siliconbench.github.io/blog/siliconbench-v1/](https://siliconbench.github.io/blog/siliconbench-v1/)
- **兆易创新发布 GD32 MCU 开发平台**：GD32 DevSuite 整合 Embedded AI/AutoML 并经 MCP 兼容主流 AI 客户端，可执行编译、烧录、调试等板级闭环，属嵌入式开发者工具。[https://www.rfidworld.com.cn/news/2612\_637192EF2F81FE34.html](https://www.rfidworld.com.cn/news/2612_637192EF2F81FE34.html)

---

## 社区热议

### SemiWiki 圆桌：流片前的 AI——生成变便宜，验证负担加重

SemiWiki 于 12 月 18 日凌晨刊发圆桌《What AI Means for Chip Design Before the First Silicon》，AMD、三星等团队与工具商讨论 AI 预硅建模。共识是三年内 AI 将写大部分架构模型与建模代码，但流片决策前须人工复核；三星自报特定任务 2–100 倍效率提升（未经独立验证），会上亦强调验证负担随生成变便宜而加重、流片后改版可达八位数美元成本。属专家观点圆桌，非实测基准。

来源：[https://semiwiki.com/eda/undo/377429-what-ai-means-for-chip-design-before-the-first-silicon/](https://semiwiki.com/eda/undo/377429-what-ai-means-for-chip-design-before-the-first-silicon/)

### 其他动态

- **EE Times 刊发 Siemens EDA 署名文章**：以 Calibre Vision AI 对 DRC 结果聚类、定位系统性问题为例，主张 AI 加速须以确定性签核引擎的可靠性为前提；属厂商观点文。[https://www.eetimes.com/trust-makes-ai-acceleration-possible-in-semiconductor-engineering/](https://www.eetimes.com/trust-makes-ai-acceleration-possible-in-semiconductor-engineering/)
- **Hacker News 热帖**：发帖者自述询问华为 Atlas 300i 本地部署时被 Opus 5.5 以「Frontier AI」为由拦截并降级（741 points、345 评论），评论区复现结果不一致，属社区自述与个案复现，未经官方证实。[https://news.ycombinator.com/item?id=50933107](https://news.ycombinator.com/item?id=50933107)

---

## 本期小结

本期三条线互相印证。其一，agentic EDA 的证据形态在升级：Cadence 用客户 119 个用例的量化评估背书，Mistral 把开源权重模型放到公开芯片基准上与闭源前沿同表对比——厂商叙事正从「演示效果」转向「可核查的数字」，但两组数字都还停在自报阶段，独立复现是下一道门槛。其二，学术侧的共同主题是「裁决分离」：RTLStrategist 让工作流按 EDA 证据改道，Triptych 把评估拆成可诊断的三项，PCBUnit 把判分权交给 datasheet 与 harness——生成负责提议、确定性检查负责裁决，正在成为 agent 系统的默认架构。其三，开源侧 surelog-mcp 把驻留设计模型以 MCP 开放给 agent，与 OpenROAD、OpenSTA 的等价提速批一起，显示开源工具链的投入点正从「功能补齐」转向「为 agent 重建接口、为大设计降内存墙」。Moores Lab 获奖名单的延迟公布则提醒：基准的公信力一半在题目，一半在时间表纪律。

---

## 历史回顾：AI 驱动的 EDA 数据基础设施与设计数据管理

日报覆盖当日进展；本节每日深挖一个历史主题，补齐 2026 年 10 月 21 日日报开始之前的 AI × EDA 技术脉络。本期写格式之上的下一层：设计数据如何被采集、版本化、标注，并供机器学习消费。

### 核心结论

- EDA 数据基础设施史是「数据从副产品变成资产」的三次跃迁：1990 年代设计数据管理（DDM）先解决「谁拥有什么版本」，2002 年 OpenAccess 再解决「数据以什么模型被工具读写」，2022 年 JedAI 与 DesignDash 同年把「运行」本身（输入、依赖、方法学）纳入资产。Cadence 高管那句「过去一个芯片项目完成，宝贵数据就被删除为下一个项目让路」，即是分界线的自供。
- 公开数据集解决了冷启动，却把瓶颈转移到治理：标签要靠算力跑出来（OpenABC-D 耗费 20 万计算小时），真实性与可复现性互相拉扯（CircuitNet 用闭源 PDK、EDALearn 用全开源管线），划分纪律直接决定结论真伪（MLCAD 2023 隐藏集实际只评测 38 个设计；2026 年的泄漏审计测出某公开数据集子集 87.5% 的测试样本在训练集中有完全相同的副本）。瓶颈始终是标签成本与数据主权，而非模型容量。
- 三大厂商已收敛到同一架构：工具原生捕获、客户域内多模态数据湖、其上的分析与 agent 层。竞争点从模型转为数据飞轮的可信度；下一层基础设施是可信度工具——审计泄漏、给预测上覆盖保证——因为当数据成为资产，资产就需要审计。

### 背景

芯片设计每天产生海量数据：每一次综合、布局、布线、仿真运行都留下输入、参数、日志与结果。但在很长一段时间里，这些数据被当作流程的副产品——项目结束即删除，为下一个项目让路。原因有三：存储与计算贵到不值得保留；数据的价值只有在跨运行、跨项目聚合时才显现，而聚合需要统一的模型与元数据；设计数据还牵涉 IP 与客户机密，汇聚本身就是治理问题。

这段历史因此分三层展开。第一层是版本与所有权：硬件设计数据不是软件代码——文件大、二进制多、工具异构、跨站点，且原理图与版图等「共管文件」必须作为复合对象整体检入，这是软件版本控制搬不过来的语义，也是 DDM 独立成类的原因。第二层是数据模型：工具之间以什么模型读写设计状态（此层与上一期「格式与互操作」相接，本期只取其治理含义）。第三层才是 AI 时代的问题：运行数据如何被捕获、标注、版本化，并供 ML 模型消费——厂商平台与公开数据集是这层的两条路线，2022 年 9 月 13 日两条路线在同一天交汇：Cadence 发布 JedAI，CircuitNet 原版论文在线发表。

### 时间线

#### 前史：数据先被「管起来」，才谈得上被「学起来」

- **1996–1997 年**：Synchronicity 发布 DesignSync，1997 年 5 月 12 日推出 DesignSync HDL，基于 Web 的 client/server 配置管理、版本与发布控制、check-in/check-out，定价 25,000 美元/五用户。2004 年 6 月 MatrixOne 以约 1,800 万美元收购 Synchronicity，此时其 Developer Suite 已同时支持 OpenAccess 与 Milkyway 两大 EDA 数据库。行业史述称其为第一个真正的半导体设计数据管理系统。[EDN，1997 年](https://www.edn.com/synchronicity-launches-designsync-hld/)；[收购稿](https://www.design-reuse.com/news/202507646-matrixone-to-acquire-synchronicity/)
- **1997 年**：Srinath Anantharaman 创立 ClioSoft，首款产品 SOS 面向前端 RTL 流程；1998 年推出 SOS viaDFII，把版本控制嵌入 Virtuoso Library Manager。其关键技术是把原理图/版图等共管文件打包为复合对象整体检入，并以符号链接工作区与缓存服务器解决大文件重复存储（创立细节据行业史述，1990 年代一手稿未见）。[SemiWiki《A Brief History of ClioSoft》](https://semiwiki.com/eda/cliosoft/2011-a-brief-history-of-cliosoft/)
- **2002 年底至 2003 年初**：OpenAccess 发布（OA 2.0 于 2002 年 12 月向联盟成员发布、2003 年 2 月向公众发布，月份口径有出入）。OA 是覆盖综合后网表到 tapeout 的数据模型、C++ API 与参考实现，变更由联盟控制。对本期的意义在于划清层次：OA 回答「数据以什么模型被工具读写」，DDM 回答「数据以什么版本被团队拥有」；DesignSync 2004 年同时支持 OA 与 Milkyway，正是两层叠合的证据。[EDN 十年回顾](https://www.edn.com/electronics-blogs/eda-designline-blog/4397600/collaborative-advantage--celebrating-ten-years-of-openaccess-)
- **2020 年 7 月 20 日**：Perforce 收购 Methodics（2006 年创立），其 IP 生命周期管理（IPLM）以 IP 为中心建分层 BOM 与需求到发布的端到端追溯，并与 Helix Core 组成统一数据管理。IP 元数据与追溯链正是日后「数据血缘」在 EDA 的原生形态，早于通用 MLOps 工具进入这一领域。[收购稿](https://clearlake.com/news/perforce-software-acquires-methodics-expanding-devops-portfolio/)
- **2023 年 2 月 23 日**：Keysight 收购 ClioSoft，SOS 已被 400 多家半导体与电子系统客户用于管理设计数据与 IP；Keysight 计划把 SOS 从设计数据扩展到测试数据。收购发生在 JedAI/DesignDash 发布后数月——传统 DDM 厂商在 AI 数据平台元年被大厂收编，说明「版本与 IP 治理」与「AI 数据分析」被视为同一条数据链的两端，而非替代关系。[Business Wire](https://www.businesswire.com/news/home/20230223005662/en/)

#### 厂商 AI 数据平台：2022 年同年对撞

- **2022 年 6 月 1 日**：Synopsys 发布 DesignDash，早于 JedAI 约三个月。定位为数据可见性与机器智能引导的设计优化：对全部设计活动提供实时统一的 360 度视图，用深度分析与 ML 从结构化/非结构化 EDA 指标与工具流数据中提取洞察，做趋势分类、限制定位、引导式根因分析；与 SiliconDash 组成硅前—硅后数据连续体。当时标题声称「自主发掘」洞察，后来产品口径收敛为数据可见性与可观测性，自主性措辞弱化。[Synopsys 新闻稿](https://news.synopsys.com/2022-06-01-Synopsys-Launches-the-Era-of-Smarter-SoC-Design-with-ML-Driven-Big-Data-Analytics-Technology)
- **2022 年 9 月 13 日**：Cadence 发布 JedAI（Joint Enterprise Data and AI Platform），统一 Verisium、Cerebrus、Optimality 三大 AI 平台及第三方硅生命周期系统的大数据分析。它管三类数据：设计数据（波形、覆盖率、版图形状、时序/功耗报告、RTL、网表、SDC）、工作负载数据（运行时、内存、磁盘、每项作业的输入元数据与依赖）、工作流数据（产生设计的工具与方法学），提供 Python/Jupyter/REST 自定义分析与跨项目数据连接器。Cadence AI 研发副总裁 Thanvantri 的原话是本期核心论点的注脚：「过去一个芯片项目完成，宝贵数据就被删除为下一个项目让路。」[Cadence 新闻稿](https://www.cadence.com/en_US/home/company/newsroom/press-releases/pr/2022/new-cadence-joint-enterprise-data-and-ai-platform-dramatically.html)
- **2023 年 9 月 6 日**：Synopsys 发布 EDA Data Analytics（.da）连续体：Design.da（设计执行数据）、Fab.da（晶圆厂过程控制数据流）、Silicon.da（PB 级硅监测与量产测试数据），覆盖探索、设计、制造、测试全程，并引入生成式 AI 用法。Design.da 现行表述与 2022 年 DesignDash 高度同文，支持「延续定位」判断，但正式更名声明未见公开披露。[Synopsys 新闻稿](https://news.synopsys.com/2023-09-06-Synopsys-Extends-Synopsys-ai-EDA-Suite-with-Industrys-First-Full-Stack-Big-Data-Analytics-Solution)
- **2025 年 3 月 18 日**：Cadence 与 NVIDIA 宣布将 JedAI 与 NeMo 生成式 AI 框架、Llama Nemotron 推理模型集成，面向智能对话助手、基于设计资料的深度推理与设计生成优化。JedAI 名称未更名，定位从大数据分析基础设施上移为 agent 的数据底座。[Cadence 新闻稿](https://www.cadence.com/en_US/home/company/newsroom/press-releases/pr/2025/cadence-accelerates-ai-driven-engineering-design-and-science.html)
- **2025 年 6 月 23 日**：Siemens 在 DAC 2025 发布 EDA AI 系统：客户可接入自有 EDA 数据建自定义工作流，企业级安全与访问控制、本地或云部署且数据不出客户数据中心，以集中式多模态数据湖形成「数据飞轮」。Siemens 比另两家晚约三年且未用独立数据平台品牌；2025 年之前未见其发布与 JedAI/.da 对位的独立 IC EDA 数据平台。Aprisa AI 的 10 倍生产力等数字为厂商声称，未经独立验证。[Siemens 新闻稿](https://news.siemens.com/hr-hr/siemens-eda-ai-dac-2025/)

#### 公开数据集线：冷启动解法与治理债

- **2021 年秋**：OpenABC-D（arXiv:2110.11292）以算力换标签：29 个开源硬件 IP × 1,500 个综合配方 × 每配方 20 步 = 870,000 个 AIG 样本，标签含优化节点数、最长路径、面积与时序（NanGate 45nm 映射），管线为 OpenROAD v1.0 + Yosys + ABC，数据生成耗费 200,000+ 计算小时。当时自比「ML4EDA 的 ImageNet」；后来共识是它证明了公开数据集的真实成本结构——标签不是标注出来的，是跑出来的。[arXiv:2110.11292](https://ar5iv.labs.arxiv.org/html/2110.11292)
- **2022 年 9 月 13 日**：CircuitNet 原版论文在《Science China Information Sciences》在线发表——与 JedAI 发布同日。28nm 平面 CMOS，6 个开源 RISC-V 设计，12,960 次后端运行，发表版 10,242 个版图，任务为拥塞、DRC 违规与 IR drop 预测；2023 年 6 月 14 日原版改称 N28 并补时序特征，2.0（N14，14nm FinFET，10,791 个样本）同日发布。当时声称「首个 ML4EDA 开源数据集」；后来 EDALearn 直接批评其用闭源工业 PDK 导致不可复现、电路种类过少——真实性与可复现性的张力成为公开数据集的主线矛盾。[CircuitNet 官网](https://circuitnet.github.io)
- **2022 年 6 月**：TILOS 团队开源 MacroPlacement。Google Brain 2021 年 Nature 论文未发布承诺的代码与数据，2022 年 1 月 Circuit Training 开源但无数据集、不足以复现 Nature 结果；MacroPlacement 逆向补齐缺失元件，在开放使能（NanGate45、SKY130HD、ASAP7）上提供现代宏密集测试例，并用商业工具给出布线后「真实奖励」PPA。本期只取其数据治理含义：当头部玩家不释出数据时，社区被迫把「重建数据管线」本身做成论文；数据主权而非算法细节，决定了争议能否被裁决。[MacroPlacement](https://tilos-ai-institute.github.io/MacroPlacement/)；[arXiv:2302.11014](https://arxiv.org/abs/2302.11014)
- **2023 年 4–9 月**：首届 MLCAD 竞赛（FPGA 宏布局，19 队参赛、8 队进决赛）的数据治理细节极具代表性：征稿页初版写 180 公开 + 60 隐藏，实际执行版为 140 公开 + 198 隐藏；隐藏集最终只选取 38 个代表性设计实际评测（权重 140/38）。竞赛用隐藏集防过拟合、用代表性子集控评测成本——这正是数据治理而非模型问题；初版与执行版数字的出入也提醒：数据集规模声称必须核到执行版。[MLCAD 2023 论文](https://vlsicad.ucsd.edu/Publications/Conferences/398/c398.pdf)
- **2023 年 12 月 4 日**：EDALearn（arXiv:2312.01674，ICCAD 2024 邀请论文）自称首个整体式开源 RTL-to-signoff ML4EDA 基准：全程开源节点（FreePDK 45nm、SAED 32nm、ASAP7），任务覆盖功耗、时序松弛、布通性、IR drop，并提供数据分布分析，明确批评 CircuitNet 闭源 PDK 不可复现。EDALearn 把竞争轴从「谁的样本多」挪到「谁的管线能被重跑」——治理对象从静态文件变为可重执行的管线。[arXiv:2312.01674](https://arxiv.org/abs/2312.01674)
- **2024 年 7 月 3 日**：ChiPBench（arXiv:2407.15026，NeurIPS 2025 Datasets and Benchmarks）以 20 个跨域电路经全开源 OpenROAD 管线生成并保留物理实现套件；评测 6 个 AI 布局算法后发现，中间指标占优者最终 PPA 仍不令人满意。其治理主张是「标签必须走完整个流程」——只对代理指标负责的数据集，会系统性奖励错误的目标。[arXiv:2407.15026](https://arxiv.org/abs/2407.15026)
- **2026 年 5 月 17 日**：CircuitNet 3.0（N45）发布，8,659 个经验证的 RTL 设计、增广后 15,863 个实例，GSCLIB 45nm。三代托管方式各异（网盘与 Hugging Face 不同组织），本身即是公开数据集长期维护的治理写照。

#### 可信度收束：审计与保证成为基础设施层

- **2026 年 12 月 15 日**：LeakAudit（arXiv:2612.23670）把 EDA 数据管线的可重跑性变成审计工具——检查阶段泄漏、重复泄漏与工具噪声底线；其对 CircuitNet-N14 子集的审计显示 3,818 个样本仅含 1,484 个不同输入，随机五折划分使 87.5% 测试样本在训练集中有完全相同的副本。公开数据集的治理债已累积到可被机械检出的程度。[arXiv:2612.23670](https://arxiv.org/abs/2612.23670)
- **2026 年 12 月 15 日**：ConformalEDA（arXiv:2612.23665）指出物理设计数据的可交换单位既不是样本也不是工具运行——样本成簇重复、设计族极少、标签本身是分布（±0.5% 时钟扰动下 WNS 标准差为周期的 1.1–9.2 倍），并以多抽样校准给出覆盖保证。数据治理的终点不是更大的数据集，而是对每条标签不确定性的显式记账。[arXiv:2612.23665](https://arxiv.org/abs/2612.23665)

### 路线对比

| 路线 | 数据来源 | 治理核心 | 优势 | 结构性短板 |
| --- | --- | --- | --- | --- |
| 厂商平台（JedAI / DesignDash→.da / Siemens EDA AI） | 工具原生捕获的真实运行数据（设计+工作负载+工作流） | 客户域内数据湖、访问控制、跨运行连接器 | 数据真实、标签即签核结果、无冷启动 | 数据主权锁定在客户与厂商双边；跨客户学习无公开口径；外部不可审计 |
| 传统 DDM/IPLM（DesignSync、SOS、Perforce IPLM） | 设计文件与 IP 本体 | 版本、发布、共管文件语义、IP 追溯链 | 血缘与权限成熟，模拟流程不可替代 | 管「拥有」不管「学习」；运行指标与方法学元数据长期不在其模型内 |
| 公开数据集（OpenABC-D、CircuitNet、EDALearn、ChiPBench） | 开源设计 × 工具批量运行 | 划分纪律、PDK 开放性、管线可重跑性 | 可比、可复现（程度不一）、冷启动成本社会化 | 标签成本高；闭源 PDK 不可复现；重复与阶段泄漏 |
| 可信度工具（LeakAudit、ConformalEDA） | 对既有数据集与流程的再测量 | 阶段本体、重复聚类、噪声底线、覆盖保证 | 把治理从自律变为可机械执行的检查 | 尚属 2026 年新作，社区采纳与维护方响应未定 |

### 商业落地现状

三大厂商已收敛到同一架构：工具原生捕获、客户域内多模态数据湖、其上的分析与 agent 层（JedAI×NeMo、.da 的生成式助手、Siemens 数据飞轮）。共同点是数据不出客户域——这既是 IP 安全的必然，也是跨客户学习的天然上限：没有任何一家公开跨客户汇聚学习的口径。传统 DDM 则以被收购的方式进入同一版图（Keysight 收 ClioSoft、Perforce 收 Methodics），说明「版本与 IP 治理」与「AI 数据分析」被视为同一条数据链的两端。通用 MLOps 血缘工具（DVC、MLflow）在 EDA 的公开落地未见同行评审论文或厂商案例，EDA 的血缘层至今由 DDM/IPLM 与厂商平台原生承担。

### 开源与实践路线

对开源流程而言，可直接落地的路线有三条。其一，把每次运行当作数据资产而非副产品：ORFS 的 metrics 与日志若带上输入哈希、工具版本、方法学参数与依赖关系，即构成 JedAI 式「工作负载+工作流」数据的开源对应物。其二，公开数据集的选用先查治理再看规模：PDK 是否开源、划分是否按设计族而非随机、标签是否走完整个流程（ChiPBench 的教训）、是否存在重复泄漏（LeakAudit 的审计方法可直接复用）。其三，标签不确定性显式记账：同一设计的多次运行分布（ConformalEDA 的多抽样校准）应与点估计一起进入训练与评估，而不是被平均掉。

### 工程判断与待追踪问题

- 厂商平台的内部数据模式、跨客户汇聚学习口径、定价与客户采用量均未公开；「数据飞轮」的实际转速（多少客户数据真正回流改进模型）无公开证据，待追踪。
- DesignDash→Design.da 的正式更名或延续声明未见厂商明示，本节只写「延续定位」。
- CircuitNet 3.0 的论文细节以官网与备稿核实为准，逐项实验表未在本期复核；其三代托管分散，长期维护责任待观察。
- LeakAudit 与 ConformalEDA 均为 2026 年 12 月新作，数据集维护方是否据审计结果修订划分与去重，是下一层基础设施能否成立的试金石。
- 1990 年代 DDM 的一手史料有限（DesignSync 有同期报道，ClioSoft 创立细节据行业史述），早期节点按史述口径处理。

### 说明

本节数字均引自所附一手来源：厂商发布日期与产品定位以新闻稿原文为准，数据集规模以论文发表版为准（CircuitNet 1.0 发表版 10,242 个版图，预印本曾写 10,350，系排除失败运行的口径差异）；厂商效果数字（如 Aprisa AI 的生产力倍数）为厂商声称，未经独立验证。OpenAccess 公开发布月份口径有出入（2002 年 12 月成员版、2003 年初公众版），正文按「2002 年底至 2003 年初」处理。
