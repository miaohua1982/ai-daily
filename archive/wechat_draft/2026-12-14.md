# 📰 每日 AI 情报

> 2026年12月14日 · 周一

---

## 🔥 AI 热点资讯（2条）

**1. [Advent of Claude 2026 Day 13：演示在 Claude API 中使用 Agent Skills 生成 .pptx](https://x.com/adocomplete/status/2132219006992142626)**

> 　Anthropic 的 Ado Kukic 在 Advent of Claude 2026 第 13 天演示 Claude Platform API 中的 Agent Skills 用法：向 Messages 请求中加入 Skills 并索要幻灯片，可直接返回真实的 .pptx 文件。官方预置的 pptx、xlsx、docx、pdf Skills 以及用户自行上传的 Skills 都能在请求中加载。

`产品发布/更新` `X：Ado Kukic（Anthropic 开发者关系，Claude Code） (@adocomplete)`

---

**2. [数学教授评 OpenAI 扩展黎曼猜想证明：像超人类 AI 营造的迷幻梦境](https://the-decoder.com/math-professor-calls-openais-new-extended-riemann-hypothesis-proof-a-psychedelic-dream-conjured-up-by-a-superhuman-ai/)**

> 　OpenAI 发布 12 篇数学论文，其中约 150 页的扩展黎曼猜想证明被数学教授 Abhishek Saha 评价为依赖 AI 生成的另两篇论文、不同于人类数论传统的全新理论。

`行业动态` `The Decoder：AI News（RSS）`

---

## 📄 AI 前沿技术（10篇）

**1. [LongContextVLA 让机器人实时用长上下文](https://x.com/chelseabfinn/status/2132297141213393147)**

> 　多数方法试图压缩机器人策略的上下文。我们发现，通过缓存优化推理、并行解码和分组动作 token，并训练 VLA 对记忆进行叙述与推理，可以把数百帧传入 VLA。

引用推文：机器人能实时使用 1M token 上下文吗？LongContextVLA 基于 Qwen3.5-4B，可处理最多 14,000 张图像，延迟 0.82s（0.5Hz 下约 8 小时记忆）。并行解码推理与动作、KV 缓存复用过去计算让它变快。

`X：Chelsea Finn（Stanford 助理教授） (@chelseabfinn)`


---

**2. [Meta论文：长会话智能体更省token但会跳过检查](https://x.com/rohanpaul_ai/status/2132252980032536589)**

> 　Meta一篇新论文发现，智能体在同一会话中连续执行任务时，写出的token减少20%到60%，但会跳过检查，且1M token上下文会让所有模型表现变差。研究在GAIA2和SWE-Bench Pro上以最多40个任务的序列测试，并用Seq-RL训练30B模型；在未参与训练的SWE-Bench Pro上，Seq-RL把性能下降缩小到6.0分，单任务RL为21.9分。

`X：Rohan Paul (@rohanpaul_ai)`


---

**3. [微软研究：编码智能体过半过程规则被违反](https://x.com/rohanpaul_ai/status/2132249207306379718)**

> 　微软一篇新论文发现，编码智能体违反约一半甚至更多的工作过程规则，而测试通过并不能反映这一点。研究从 51 个来源提取 771 条规则，在 mini-SWE-agent 中用 4 个模型跑 100 个 SWE-bench Pro 任务，模型仅遵循 38.4%–52.5% 的规则；删除规则后仍有 28.2%–42.4% 的遵循率。作者建议团队检查智能体运行中的违规，而非只依赖测试通过。

`X：Rohan Paul (@rohanpaul_ai)`


---

**4. [伊利诺伊大学研究：智能体如何自建研究 harness](https://x.com/rohanpaul_ai/status/2132236315072885163)**

> 　伊利诺伊大学新论文发现，搭建好的初始 harness 与改进它是两种不同能力。研究提出 HER-Bench，含 37 篇 ICLR 2025 论文的 164 个任务，7 个 builder 按规格写 harness 并用打分反馈迭代 4 轮。

`X：Rohan Paul (@rohanpaul_ai)`


---

**5. [牛津论文：AI Agent 重复分析为何趋同](https://x.com/rohanpaul_ai/status/2132195138424484144)**

> 　牛津大学一篇新论文发现，让 AI Agent 反复做方法选择时，多次运行整体探索的方法多样性低于人类团队，100 次 Agent 运行远不如 100 个人类团队独立。

`X：Rohan Paul (@rohanpaul_ai)`


---

**6. [NVIDIA 研究提出 Nanolize：用 AI 智能体重写臃肿代码库](https://the-decoder.com/nvidias-nanolize-uses-ai-agents-to-rebuild-bloated-codebases-from-scratch/)**

> 　NVIDIA Research 提出 Nanolize 方法，让编码智能体从零重写臃肿软件，平均削减 45% 至 59% 的代码量。该方法把写代码的智能体与设计测试的智能体严格分开，以应对项目多年累积的可选功能、兼容层和散落各处的辅助函数。

`The Decoder：AI News（RSS）`


---

**7. [MemSurgeon：清除智能体记忆中的投毒副本](https://x.com/rohanpaul_ai/status/2132083113836605816)**

> 　新论文提出 MemSurgeon，针对智能体长期记忆被普通邮件或网页投毒的问题：从 1 次已报告失败出发，逐步移除记忆片段重放智能体，追踪所有维持攻击的记忆条目，再删除最小集合并在留出查询上验证攻击已停止。

`X：Rohan Paul (@rohanpaul_ai)`


---

**8. [MiniMax 新基准：金融智能体最高仅 38.3 分](https://x.com/rohanpaul_ai/status/2132068034286129199)**

> 　MiniMax 新论文提出 Finance Last Exam 基准，用 28 个长任务、最多 587 个文件的数据室和 1,346 项检查评测金融智能体。计入 89 项硬性门槛后，各模型分数下降 19.8 至 24.8 分，最高的 Claude Opus 5.5 也只有 38.3 分，无一达到 40 分。模型在机械性检查上通过率 59.3%，高于需要判断的环节的 48.8%。

`X：Rohan Paul (@rohanpaul_ai)`


---

**9. [Google DeepMind 发布 AlphaFold Kinome：预测激酶-底物配对](https://www.marktechpost.com/2026/12/13/google-deepmind-alphafold-kinome-kinase-signaling-predictions/)**

> 　Google DeepMind 发布基于 AlphaFold 3 的 AlphaFold Kinome，用于预测哪个激酶会在特定位点给蛋白质加上磷酸基团，并在 AlphaFold Database 中公开 6 个物种共 154,683,151 条预测。

`MarkTechPost（RSS）`


---

**10. [开放模型并未真正推理物理思想实验](https://x.com/rohanpaul_ai/status/2132052913451139098)**

> 　一项研究用 4 种 lens 读取 14 个 7B 至 27B 开放模型的隐藏状态，在 7 个经典物理思想实验及其改动前提版本中均未发现完整论证过程。改动前提使经典答案失效时，24B 至 27B 模型得分仅 17% 至 18%，低于 33% 的随机水平，说明大模型更依赖记忆的经典答案。作者建议测试推理时改动著名问题的前提，因为答对可能只是回忆。

`X：Rohan Paul (@rohanpaul_ai)`


---

> 📖 更多内容请访问 [ai-daily](https://miaohua1982.github.io/ai-daily/)