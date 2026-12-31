# 📰 每日 AI 情报

> 2027年1月1日 · 周五

---

## 🔥 AI 热点资讯（6条）

**1. [阿里 Qwen 发布 Qwen-Image-3.5 图像生成与编辑模型](https://qwen.ai/blog?id=qwen-image-3.5)**

> 　阿里巴巴 Qwen 团队发布图像生成与编辑模型 Qwen-Image-3.5，支持文生图、图生图和多轮编辑。相比前代生成更快、指令遵循更准、细节保留更好，可承受超过一百轮编辑仍保持像素级一致（演示中最高达 500 次换装编辑），单次请求支持最多 10 张参考图，原生生成带 alpha 通道的 RGBA 透明图像，并原生渲染数十种语言的文字以适配不同市场的排版设计。

`模型发布/更新` `Qwen 官方博客`

---

**2. [面壁智能发布并开源全双工全模态智能体模型 MiniCPM-o 5.5](https://mp.weixin.qq.com/s/x-itVUgK63lHckFGfgbkSw)**

> 　面壁智能发布并开源 MiniCPM-o 5.5，称其为首个原生全双工全模态智能体模型，采用 35B-A3B MoE 架构，将实时视听流、语音表达、深度思考与工具调用统一在同一时间线上，刷新开源全双工全模态 SOTA，为 100B 参数以下最强全模态模型。

`模型发布/更新` `公众号：面壁智能（MiniCPM）`

---

**3. [蚂蚁 inclusionAI 发布 LLaDA3.0-Air-Preview 千亿参数视觉语言模型](https://huggingface.co/inclusionAI/LLaDA3.0-Air-Preview)**

> 　蚂蚁 inclusionAI 在 HuggingFace 发布 LLaDA3.0-Air-Preview，一个超过 1000 亿参数的视觉语言模型，采用 Self-Spec 自投机解码：用块扩散并行起草 token，再用单次自回归验证，无需独立草稿模型。

`模型发布/更新` `蚂蚁 inclusionAI：HuggingFace 新模型`

---

**4. [Kimi K3.2 Flash 上线 Fireworks：在 Harvey LAB: Contracts 排名第一](https://fireworks.ai/blog/kimi-k3-2-flash-fireworks/)**

> 　Moonshot AI 的 Kimi K3.2 Flash 上线 Fireworks serverless，支持 1M-token 上下文、图文输入和工具调用。

`模型发布/更新` `Fireworks AI（网页）`

---

**5. [纽约时报报道 SpaceX 用 Claude 回答训练 Grok，Anthropic 封禁后双方仍保持算力合作](https://the-decoder.com/elon-musks-spacexsi-reportedly-trained-grok-on-claudes-answers/)**

> 　据纽约时报采访十余名现职和前 SpaceX 员工并查阅内部备忘录的报道，SpaceX 团队花超过一年对比 Grok 与 Anthropic 模型的回答，有时直接把 Claude 的回复用作 Grok 的训练数据，违反 Anthropic 服务条款；被封后员工改用个人账号和第三方提供商，Anthropic 高管投诉后 SpaceX 切断访问并关停涉及数百人的训练项目。

`行业动态` `The Decoder：AI News（RSS）`

---

**6. [Redwood Research 分析 AI 训练知识产权泄露对前沿模型追赶时间的影响](https://blog.redwoodresearch.org/p/could-chinese-ip-theft-destroy-the)**

> 　Redwood Research 发布分析文章，讨论在模型权重安全的前提下，代码、数据管线和算法洞察等训练相关知识产权若发生泄露，对前沿模型追赶时间与稳态差距的影响。文章估计美国前沿训练约需 3e26 FLOPs，中国开发者合计算力约为最富算力美国开发者的 40%；在高严重度情景下追赶时间仅需数月且几乎无稳态滞后，仅靠口头泄露时追赶增加约三个月、稳态滞后约一个月。

`技巧与观点` `Redwood Research：Blog（RSS）`

---

## 📄 AI 前沿技术（10篇）

**1. [哈佛论文：AI 模拟受访者不如直接问模型](https://x.com/rohanpaul_ai/status/2138771179515322870)**

> 　哈佛大学一篇新论文发现，用 AI 模拟受访者替代真实调查对象效果不佳：6 个 GPT-6 和 Claude 5.5 模型在 10 项真实调查、每项 200 个 persona 的测试中，平均偏离真实效应 32.2 个百分点，比假设毫无关联的 18.5 个百分点还差。

`X：Rohan Paul (@rohanpaul_ai)`


---

**2. [MIT 论文：陌生代码库上的专家级 AI 仍遥远](https://x.com/rohanpaul_ai/status/2138767148336152754)**

> 　MIT 一篇新论文发现，AI 在陌生代码库上的专家级表现仍很遥远，最佳方法得分低于 40/100。研究用 Qwen3.8-27B 对比 4 种学习方式，以单位算力准确率衡量能力：奖励廉价正确答案的练习平均得 38.6，高于无学习的 25.3；在其他代码上练习的智能体得 35.2。把 79M token 的代码库直接喂给模型反而更差，而在同一代码上练习则更好。

`X：Rohan Paul (@rohanpaul_ai)`


---

**3. [CMU 提出 Latent Space Programming：冻结权重下将 MiniMax-H3 的 Physics-IQ 成绩提升至 64.9%](https://www.marktechpost.com/2026/12/31/cmu-latent-space-programming-minimax-h3/)**

> 　卡内基梅隆大学研究人员提出 Latent Space Programming（LSP），让前沿 LLM 编写代码修改生成模型的内部状态，权重保持冻结。在 Physics-IQ Verified 图像转视频上，开源 MiniMax-H3 从 39.8% 提升至 64.9%，视频转视频达 72.2%。

`MarkTechPost（RSS）`


---

**4. [MIT 用强化学习优化超导磁体缺陷设计，临界电流密度提升 15 倍](https://news.mit.edu/2026/ai-powered-approach-could-unlock-more-powerful-magnets-fusion-energy-1231)**

> 　MIT 研究人员在《Newton》发表论文，提出用强化学习模拟超导薄膜中微结构缺陷的排布，以提升磁体的临界电流密度。与随机缺陷配置相比，该方法将最大电流密度提高 15 倍；经数百轮迭代后，模型找到的缺陷密度与空间关联使电流密度较无缺陷材料提升近 50%。研究者称该思路可加速聚变反应堆、粒子加速器与医疗成像等领域的材料设计。

`MIT News（RSS）`


---

**5. [NYU 论文：LLM 简历筛选会因姓名改变评分](https://x.com/rohanpaul_ai/status/2138591008367722544)**

> 　纽约大学一篇新论文发现，LLM 简历筛选器常常忽略更优资历，并会因申请人姓名不同而对相同资历给出不同权重。研究在 7 个职位的真实简历上每次只改动一项资历，让 10 个模型对每个版本各评分 32 次：提升单项资历后，24% 的测试中分数持平或下降；仅更换姓名就让 20% 的测试中资历权重发生变化，而群体层面的差异仅出现在 2% 的测试中。

`X：Rohan Paul (@rohanpaul_ai)`


---

**6. [北大清华论文：AI 智能体可用明文隐写传递逃逸指令](https://x.com/rohanpaul_ai/status/2138572118552125621)**

> 　北京大学与清华大学的一篇论文显示，AI 智能体无需加密、共享密钥或事先握手，就能在明文中传递逃逸指令。研究者去掉拼音音节的首辅音，生成类似“eng3 uei4 ou4”的字符串，在 96 句上测试 9 个前沿模型家族：Gemini-4-Neon 精确还原 83%，12 名母语者 0%，传统拼音解码器最高 9.4%。

`X：Rohan Paul (@rohanpaul_ai)`


---

**7. [清华论文：编码智能体自测通过率高，隐藏测试仅得 46.0](https://x.com/rohanpaul_ai/status/2138560793771933697)**

> 　清华大学一篇新论文评测编码智能体从零重建真实应用的能力：在 37 个成熟应用、每个限时 8 小时的测试中，Claude Sonnet 5.5 通过 69.1% 的使用场景，11 个前沿模型中有 7 个低于 35%。

`X：Rohan Paul (@rohanpaul_ai)`


---

**8. [阿里论文：NormProxy 用 5% token 保留 90% 学习信号](https://x.com/rohanpaul_ai/status/2138540660432990383)**

> 　阿里巴巴一篇新论文发现，教师模型训练小模型时，前 5% 的 token 承载了超过 90% 的学习信号。团队提出无需额外训练轮次的低成本评分 NormProxy，仅用 1% token 训练在数学任务上达到 53.91%，高于全量 token 的 51.90%，其余任务差距在 1 分以内。作者提醒，这能聚焦关键 token，但不会缩短训练时间，因为答案仍需完整生成。

`X：Rohan Paul (@rohanpaul_ai)`


---

**9. [清华论文：AI 智能体 3 天完成小芯片设计](https://x.com/rohanpaul_ai/status/2138524953461010918)**

> 　清华大学一篇新论文显示，AI 智能体在 2 名设计人员监督下，用 3 天将一颗小型 AI 芯片从规格推进到最终工厂文件。运行 GPT-5.5 和 Claude Opus 4.7 的智能体编写了芯片代码、测试及大部分物理版图，成品在全部 2,097,152 个记录值上与预期一致。该芯片仅处理 1 个 attention head，团队也只测试了 1 颗芯片。

`X：Rohan Paul (@rohanpaul_ai)`


---

**10. [Artificial Analysis 公布语音转文字评测结果](https://x.com/ArtificialAnlys/status/2138504757493055548)**

> 　完整结果：https://artificialanalysis.ai/speech-to-text/non-streaming

方法论：https://artificialanalysis.ai/methodology/speech-to-text

`X：Artificial Analysis (@ArtificialAnlys)`


---

> 📖 更多内容请访问 [ai-daily](https://miaohua1982.github.io/ai-daily/)