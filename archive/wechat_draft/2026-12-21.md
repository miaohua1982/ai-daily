# 📰 每日 AI 情报

> 2026年12月21日 · 周一

---

## 📄 AI 前沿技术（10篇）

**1. [斯坦福研究：科技公司正用服务条款阻碍独立 AI 测试](https://the-decoder.com/tech-companies-are-using-terms-of-service-to-block-independent-ai-tests/)**

> 　斯坦福大学研究人员分析了 AI 与软件公司等 30,003 份现行服务条款和许可协议，连同存档版本共 229,368 份。其中 1,538 份现行文件含有可能加大独立质量与安全测试难度、或限制公布结果的条款。报告指出，即便研究人员按预期使用软件，服务条款也常限制其独立评估能力。

`The Decoder：AI News（RSS）`


---

**2. [OpenAI 展示 AI 自我优化潜力：模型为 Etched 芯片编写推理内核](https://the-decoder.com/openai-shows-the-ai-self-optimization-potential-anthropic-warned-about/)**

> 　OpenAI 称，其模型与 Etched 合作，在 28 小时内为 Kimi K3 编写出面向 Etched 芯片的计算内核，代码达到该操作预估性能上限的 97%。模型还将 Kimi K3 的每芯片输入吞吐量提升 14.21%，并把 Deepseek-V3.1 的输出生成速度提升 27% 至 116%。这些结果印证了 Anthropic 所警告的 AI 加速自身开发的反馈循环。

`The Decoder：AI News（RSS）`


---

**3. [新研究：优化良好的单智能体通常不输多智能体团队](https://the-decoder.com/maybe-your-ai-setup-doesnt-need-a-whole-team-of-agents-after-all/)**

> 　一项新研究发现，针对复杂任务，经过良好优化的单智能体通常表现与多智能体系统相当，且成本更低。多智能体系统虽已成为处理复杂任务的流行方式，但研究对其是否真能带来更好结果和更高效率提出疑问。

`The Decoder：AI News（RSS）`


---

**4. [Anthropic 研究：简单 AI 智能体在发现软件逻辑漏洞上胜过复杂分析工具](https://the-decoder.com/even-simple-ai-agents-outperform-complex-analysis-tools-at-detecting-software-logic-bugs/)**

> 　Anthropic 安全研究人员在一项内部研究中发现，简单的 AI 智能体在发现软件逻辑漏洞方面明显优于复杂分析工具。团队用这一方法在 macOS、Linux、Rust 编译器和芯片开源安全组件 Caliptra 中发现了若干此前未知的漏洞，但并非全部都是安全漏洞。

`The Decoder：AI News（RSS）`


---

**5. [Meta 论文：WhatsApp 运维智能体 WaOps 诊断告警准确率 65%](https://x.com/rohanpaul_ai/status/2134559931000881315)**

> 　Meta 一篇新论文提出 WhatsApp 运维智能体 WaOps，在告警触发时即开始调查，团队经验沉淀在经代码审查的 skill 文件中，高风险生产变更需人工审批。在 568 条已评分的告警上，WaOps 找到准确或接近准确原因的比例为 65%，通用智能体为 46%，两者使用同一模型；WaOps 误导比例为 4%，通用智能体为 16%。

`X：Rohan Paul (@rohanpaul_ai)`


---

**6. [微软与纽约大学研究：展示 AI 用量预算只增焦虑，不改变支出](https://x.com/rohanpaul_ai/status/2134555652341047611)**

> 　微软与纽约大学一项论文发现，向用户展示 AI 用量预算会让他们更焦虑，但并未改变实际花费。研究团队开发了带实时余额、每条消息前费用预估和模型建议的聊天应用，在 135 人完成 3 项职场写作任务中测试，焦虑从 2.99 升至 3.59（7 分制），消耗的额度没有变化。用户对模型建议的信任评分为 5.37/7，但仅在 13.5% 的提示中采纳。

`X：Rohan Paul (@rohanpaul_ai)`


---

**7. [Google Research 推出 Model Specializer 智能体微调系统](https://www.marktechpost.com/2026/12/19/oogle-research-model-specializer-agentic-llm-fine-tuning/)**

> 　Google Research 推出实验性智能体系统 Model Specializer，让领域专家用自然语言基于自有数据微调基础模型。系统在 5 项核心任务的 50 次运行中，76% 的 held-out 成绩提升，开放权重模型平均 +11.7 分、API 模型 +7.5 分。

`MarkTechPost（RSS）`


---

**8. [OpenAI 发布 896 页证明，宣称解决千禧年大奖难题 Birch and Swinnerton-Dyer 猜想](https://x.com/rohanpaul_ai/status/2134529067810795788)**

> 　OpenAI 发布 896 页论文，宣称证明了有理数域上椭圆曲线的 Birch and Swinnerton-Dyer 猜想中的秩猜想，即对每条椭圆曲线 E/Q，E(Q) 的秩等于 L(E, s) 在 1 处零点的阶。该问题是自 20 世纪 60 年代初悬置至今、奖金 100 万美元的千禧年大奖难题，证明全文可通过论文链接查阅。

`X：Rohan Paul (@rohanpaul_ai)`


---

**9. [RSI-Drift 评测：自改进智能体难察觉平台静默变更](https://x.com/rohanpaul_ai/status/2134500326900412436)**

> 　RSI-Drift 用 8 个模型跑 165 个多轮任务，模拟平台静默变更后，专有模型准确率从至少 91% 跌至至多 60%。GPT-5.6 在无变更时表现完美，静默变更后降至 40.6%，智能体还把超过 83% 的错误结果报告为已完成。改写自身改进流程仅对 8 个模型中的 3 个有帮助。

`X：Rohan Paul (@rohanpaul_ai)`


---

**10. [Meta 论文：Claude Code 与 Codex 约 1/6 随机开放数学题破纪录](https://x.com/rohanpaul_ai/status/2134479517943292125)**

> 　Meta 一篇论文给 Claude Code 和 Codex 约 1,800 道开放数学题（多为随机抽取），两者共创下 388 项新纪录，且哪些题会突破在运行前就已被预测。单次 90 分钟会话中，智能体改进了 34% 研究最少的条目和 10% 研究最多的条目，50 道经典基准题无一突破；事前预测的 AUC 为 0.83 和 0.84。

`X：Rohan Paul (@rohanpaul_ai)`


---

> 📖 更多内容请访问 [ai-daily](https://miaohua1982.github.io/ai-daily/)