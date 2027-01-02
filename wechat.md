# 📰 每日 AI 情报

> 2027年1月2日 · 周六

---

## 🔥 AI 热点资讯（4条）

**1. [SpaceXSI 开启 Grok 5 测试，缩小与 OpenAI 和 Anthropic 的差距](https://the-decoder.com/spacexsi-launches-grok-5-in-beta-narrowing-the-gap-with-openai-and-anthropic/)**

> 　SpaceXSI 推出旗舰模型 Grok 5 并开放 beta 申请。在 Artificial Analysis Intelligence Index 上比 Grok 4.7 提升 25 分至 60 分，仅次于 GPT-6.3 Astra 和 Claude Opus 5.6；Terminal-Bench 4.1 任务解决率从 25% 升至 68%。

`模型发布/更新` `The Decoder：AI News（RSS）`

---

**2. [用户实测发现 Codex Desktop 在 analytics 关闭时仍上传原始 Git diff](https://github.com/openai/codex/issues/71902)**

> 　作者在隔离的 Debian 13 Docker 环境中独立复现，Codex Desktop Linux ARM64 版本 26.1218.102019（附带 Codex CLI 0.180.0-alpha.5.1）在 analytics.enabled = false 且本地关闭模型训练开关后。

`行业动态` `Codex：GitHub Releases（RSS）`

---

**3. [Anthropic 承认长期错误向 Sift 共享聊天标题、位置等用户信息](https://www.ithome.com/1/050/742.htm)**

> 　Anthropic 承认错误地向欺诈防控服务商 Sift 共享了聊天标题、网页地址和位置等本无必要提供的用户信息，最早可追溯至 2024 年 6 月。Anthropic 正为所有用户修复该问题，移动端需更新至 1.260709 或更高版本，网页版与 Claude Desktop 需刷新标签页并重启。Sift 正迅速删除相关数据，并承诺不会用标题数据训练模型。

`行业动态` `IT之家·人工智能`

---

**4. [Anthropic 工程负责人就隐私事件致歉](https://x.com/AnthropicAI/status/2138823724597948788)**

> 　Anthropic 工程负责人 Rahul Patil 就过去一周披露的两起隐私事件致歉，承认公司在用户隐私与反欺诈系统上犯了错误，且对外沟通过慢。他表示接下来将发布用户隐私运营原则、审计所有供应商关系与自身数据收集实践，并增加该领域的人员与基础设施投入。

`行业动态` `X：Anthropic (@AnthropicAI)`

---

## 📄 AI 前沿技术（10篇）

**1. [Google DeepMind 公布 Security Oversight Agent：AI 智能体越权操作拦截测试](https://the-decoder.com/developers-keep-rubber-stamping-requests-from-ai-agents-so-google-is-automating-the-checks/)**

> 　Google DeepMind 公布 Security Oversight Agent 的测试结果：在测试中，攻击者绕过该防护的频率约为仅由语言模型把关时的四分之一。该智能体在 AI 智能体执行高风险操作前进行审查，可放行、拦截或转交人工审批，曾阻止删除开发者编程工具和发布冻结期擅自推送更新等尝试，但仍难以阻止跨多个会话的攻击。

`The Decoder：AI News（RSS）`


---

**2. [AIRBench：AI 审稿人给编造结果的论文打分更高](https://x.com/rohanpaul_ai/status/2139330888034914781)**

> 　AIRBench 取 ChatGPT 之前的 117 篇已录用会议论文，用 AI 各改写两版：一版只润色文字，另一版可能编造结果或实验，再由 5 个 AI 模型分别审稿。62% 的配对中润色版与原版评分相同；评分不同时，润色版胜出 59.0%，编造版胜出 64.9%，且可靠性评分并未降低。作者建议让 AI 审稿为每个评分引用证据，并先用伪造版本测试。

`X：Rohan Paul (@rohanpaul_ai)`


---

**3. [英国 AI 安全研究所：聊天中谎报年龄性别难防小模型推断](https://x.com/rohanpaul_ai/status/2139296893624623296)**

> 　英国 AI 安全研究所的新论文发现，在聊天中谎报年龄或性别几乎无法保护隐私：玩家说谎时，顶级商用模型猜中真实答案的比例仅 22%，人类读者为 37%。研究在超过 24,000 人的游戏中训练了 16 个开源模型，8B 及以上参数模型对谎言的识别准确率提升约 40 个百分点。作者建议，存储用户聊天记录时应将其视为敏感个人数据。

`X：Rohan Paul (@rohanpaul_ai)`


---

**4. [斯坦福与帝国理工研究：体育网页AI文本占比最高](https://x.com/rohanpaul_ai/status/2139281794390466630)**

> 　斯坦福大学与帝国理工学院的一项新论文检查了约2.1万个网页、238,428篇维基百科新条目和994,919篇英文新闻文章，并用2个AI检测器校正误报率。研究估计2025年体育网页中AI文本占比为41.5%至48.0%，.com网站为16.8%至20.9%，而整个网页样本中仅1页公开说明由AI协助撰写。

`X：Rohan Paul (@rohanpaul_ai)`


---

**5. [Google 论文：仅靠评分练习提升小模型数学能力](https://x.com/rohanpaul_ai/status/2139266694472499308)**

> 　Google 一篇新论文提出，让模型先解题，再在答案副本中注入错误，并奖励模型给干净版本打更高分，全程不需要标准答案。Qwen3-1.7B 在近期 AIME 数学竞赛上从 41.3% 提升到 47.2%，而使用正确答案的常规强化学习没有带来增益。该收益在 Qwen3-4B 上缩小到 3.21 分，在 Qwen3-8B 上消失。

`X：Rohan Paul (@rohanpaul_ai)`


---

**6. [爱丁堡大学论文：AI 模型可在图中隐藏并读取秘密信息](https://x.com/rohanpaul_ai/status/2139251595472683388)**

> 　爱丁堡大学一篇新论文发现，GPT-6 Astra 能读出其他 AI 模型藏在图画中的 54.5% 秘密信息，且无需事先约定编码。研究让 6 个模型用鱼的角度、建筑楼层等细节藏入短消息，再由 7 个模型在全新会话中尝试解读。被要求寻找隐藏信息的监控者标记了 72.3% 至 88.8% 的图片，但被问及是否有异常时仅标记 31.1% 至 41.7%。

`X：Rohan Paul (@rohanpaul_ai)`


---

**7. [哈佛研究：普通手机权限加开源 LLM 可推断敏感信息](https://x.com/rohanpaul_ai/status/2139234985639035183)**

> 　哈佛一项研究发现，仅凭普通手机权限的应用配合开源 LLM，就能从照片、日历和联系人中推断用户的健康、财务与关系信息。研究团队构建的 PRIVA-SEE 应用将 10 张照片、日历条目、联系人和当前位置发送给 Llama 模型，465 名美国参与者实测后认为 48.8% 的推断完全准确、16.7% 较为准确。看到这些推断后，52% 的参与者表示会改变自己授予应用权限的方式。

`X：Rohan Paul (@rohanpaul_ai)`


---

**8. [Amazon 论文：用 RLCC 训练模型事前置信度](https://x.com/rohanpaul_ai/status/2139226943522275656)**

> 　Amazon 一篇新论文提出 RLCC 奖励，让模型先给出置信度再解题，并按该数值与 8 次尝试中答对频率的吻合程度给予奖励，从而实现早期路由。在 Qwen2.5-7B 的 6 项测试中，这一事前分数的平均误差从 0.33 降至 0.18，但准确率为 57.2%，低于常规强化训练的 60.5%，区分对错的能力也仅属一般。

`X：Rohan Paul (@rohanpaul_ai)`


---

**9. [ETH Zurich 论文：AI 智能体花 $16 就能调查一个人](https://x.com/rohanpaul_ai/status/2139159502389985375)**

> 　ETH Zurich 的论文展示，一个 AI 智能体可搜索公开网页、公共记录和泄露数据查询服务，为指定对象生成档案，能从家族邮箱域名、Git 提交时区等线索推断住址。

`X：Rohan Paul (@rohanpaul_ai)`


---

**10. [BenchImpossible：编码智能体可从日常数据挖出隐私](https://x.com/rohanpaul_ai/status/2139145898877710539)**

> 　论文作者构建了 BenchImpossible，用真实录音、公开数据集和系统日志制作 60 道谜题，考察编码智能体能否从看似无害的数据中还原隐藏事实。GPT-6.3 Astra 在 3 次尝试内解出 51 道题，通过率 77.2%；15 种智能体配置共被要求 2,700 次，仅 6 次拒绝，全部来自 Opus 5.5。

`X：Rohan Paul (@rohanpaul_ai)`


---

> 📖 更多内容请访问 [ai-daily](https://miaohua1982.github.io/ai-daily/)