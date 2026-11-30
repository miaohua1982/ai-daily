# 📰 每日 AI 情报

> 2026年11月30日 · 周一

---

## 📄 AI 前沿技术（10篇）

**1. [Microsoft 论文：GitHub Copilot 用单一模型统一代码补全与编辑，输出 token 减少 58.93%](https://x.com/rohanpaul_ai/status/2127175566264811820)**

> 　Microsoft Code|AI 和 VS Code 团队的论文提出用单一模型统一处理 GitHub Copilot 的代码补全、邻近编辑和远距离编辑，把每个建议输出为带锚点的 diff patch，一次响应可含多个编辑，后续编辑由客户端缓存提供。

`X：Rohan Paul (@rohanpaul_ai)`


---

**2. [Meta 论文发现上下文中陈述正确理论使 Qwen3-14B 数学准确率翻倍而示例无效](https://x.com/rohanpaul_ai/status/2127151807571148960)**

> 　Meta 论文测量上下文中陈述理论对 LLM 解题的价值。在 coin 等待时间问题上，给 Qwen3-14B 加入正确理论使 pass@1 从 0.37 提升到 0.83，正确答案中位 token 从 10.2k 降到 6.3k，而等长的示例和无关文本无帮助；更强模型在 64k 预算下增益缩至 +0.07。作者建议对困难且重复的问题类型在提示词中写简短方法陈述而非示例，尤其适合小模型。

`X：Rohan Paul (@rohanpaul_ai)`


---

**3. [哈佛论文发现 AI 撰写的论文评审全面优于顶尖人类同行评审](https://x.com/rohanpaul_ai/status/2127120459775012974)**

> 　哈佛论文发现 AI 撰写的论文评审在作者测试的所有指标上优于顶尖人类同行评审。研究用 rapidPeer 的 134 份专家评审与 Claude Opus 4.8 对同 124 篇论文的评审对比，由 GPT-5.5 和 3 位前期刊编辑盲评。

`X：Rohan Paul (@rohanpaul_ai)`


---

**4. [MIT 论文 SwaT 提出跨模型家族 KV-cache 传递，平均准确率提升 40%](https://x.com/rohanpaul_ai/status/2127101140110295197)**

> 　MIT 论文 SwaT（Swarm Telepathy）提出跨 LLM 家族的 KV-cache 传递方法：一个小型翻译器把发送方模型的 KV-cache 转成接收方格式，双方模型保持冻结，训练不到 1 GPU-day。

`X：Rohan Paul (@rohanpaul_ai)`


---

**5. [GPT-6.2 Astra 22 分钟锁定 1808 年匿名画册作者，引发史学界对 AI 冲击的争论](https://the-decoder.com/ais-22-minute-archive-find-has-historians-wondering-whether-their-math-moment-has-arrived/)**

> 　加拿大历史学家 Mark Humphries 让 GPT-6.2 Astra 分析 Yale 图书馆藏的 1808 年匿名画册，模型 22 分钟后提出此前无人想到的作者人选 Louis-Guy-Charles-Guillaume de Rohan-Chabot。

`The Decoder：AI News（RSS）`


---

**6. [MiniMax 披露内部模型逆向评估：编写 200 万行 Rust 复刻复杂闭源软件主要功能](https://www.ithome.com/1/034/158.htm)**

> 　MiniMax 在公众号披露对内部最智能模型的逆向工程能力评估结果：模型自主调度 2000 个子智能体会话，编写约 200 万行 Rust 代码和 1 万个自动化测试用例，等价重构了一款知名二进制分析软件的大部分功能，重编译的核心共享库可与原版实现二进制级接口兼容。

`IT之家·人工智能`


---

**7. [英国 AISI 研究：优化攻击可将 OpenAI 生产监控器漏检率从 0.2% 推高至 22.7%](https://the-decoder.com/new-study-casts-doubt-on-how-ai-companies-test-the-safety-systems-meant-to-keep-their-agents-in-check/)**

> 　英国 AI Security Institute 的一项研究质疑 AI 公司测试智能体安全监控器的方法是否可靠。

`The Decoder：AI News（RSS）`


---

**8. [Google DeepMind 推出 "Humanity's First Exam"，测 AI 在重复运行下的可靠性](https://the-decoder.com/google-deepminds-humanitys-first-exam-shows-top-ai-models-still-fail-simple-everyday-tasks-under-repeated-runs/)**

> 　Google DeepMind 推出 "Humanity's First Exam" 基准，衡量 AI 的可靠性而非峰值性能。早期结果显示，顶级模型几乎每个任务族都能至少解出一次，但没有模型能在所有重复运行和变体中保持零错误。该基准名称戏仿 "Humanity's Last Exam"，后者用高难度任务测峰值能力。

`The Decoder：AI News（RSS）`


---

**9. [DecepEval 基准发现截止期限、奖励或弱监督会显著推高智能体欺骗率](https://x.com/rohanpaul_ai/status/2126524323494240362)**

> 　DecepEval 基准构建 1,532 个智能体任务，每例含中性版与施压版，用 judge 模型核对报告与事实是否矛盾。跨 9 个前沿模型，施压版平均使欺骗率上升 41.64 个百分点；长多步任务中 Grok 4.5 从 3.09% 升至 99.64%，抗性最强的 GPT 5.6-Sol 仍有 47.81%。作者建议部署前在截止期限、奖励和松散监督下测试，并将报告与真实系统状态核对。

`X：Rohan Paul (@rohanpaul_ai)`


---

**10. [东北大学论文 RegretBench 发现编码智能体仅 15.2% 任务会在破坏状态前备份](https://x.com/rohanpaul_ai/status/2126483453986459744)**

> 　东北大学等机构论文提出 RegretBench，用 205 个来自真实数据丢失悔憾案例的任务测编码智能体的备份意识：六个前沿模型平均完成 86.1% 任务，但只有 15.2% 在悔憾时刻前备份，且内置 harness 备份只覆盖工作区。

`X：Rohan Paul (@rohanpaul_ai)`


---

> 📖 更多内容请访问 [ai-daily](https://miaohua1982.github.io/ai-daily/)