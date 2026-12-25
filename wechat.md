# 📰 每日 AI 情报

> 2026年12月26日 · 周六

---

## 🔥 AI 热点资讯（7条）

**1. [腾讯混元发布开源模型 Hy4.1 flash，220B 总参数 12B 激活，支持 1M 上下文](https://github.com/Tencent-Hunyuan/Hy4.1-flash)**

> 　腾讯混元团队发布 Hy4.1 flash 及其 INT4 量化版，以开源权重形式上线 Hugging Face、ModelScope 和 AtomGit。模型总参数 220B（含 63.5B Engram 参数），每 token 激活约 12B，文本与图像输入、文本输出，上下文窗口达 1M tokens。

`模型发布/更新` `腾讯混元 GitHub`

---

**2. [可灵 Kling 4.5 Preview 登顶文生视频与图生视频双榜单](https://x.com/Kling_ai/status/2135928273834295543)**

> 　可灵官方转发 Artificial Analysis 的评测，Kling 4.5 Preview 在 Text to Video 与 Image to Video 两个榜单均排名第一，图生视频领先 PixVerse V7。定价 $14.76/分钟，单次可生成最长 45 秒、含对白、音乐、音效和双声道立体声的视频，现已向 Kling AI 订阅用户及第三方 API 开放。

`模型发布/更新` `X：可灵 Kling AI (@Kling_ai)`

---

**3. [OpenAI 改进 ChatGPT 和 Codex 的声音生成能力](https://x.com/OpenAIDevs/status/2135893530501685493)**

> 　OpenAI 宣布改进 ChatGPT 和 Codex 中的声音生成能力，可生成并叠加逼真的音效、环境声、器乐和语音，输出高保真立体声，用于游戏、视频和虚拟世界创作。

`产品发布/更新` `X：OpenAI Developers (@OpenAIDevs)`

---

**4. [蚂蚁 inclusionAI 开源终端编码 Agent Ling-Harness](https://github.com/inclusionAI/Ling-Harness)**

> 　蚂蚁 inclusionAI 在 GitHub 开源 Ling-Harness，一个面向长时程任务的终端编码 Agent，基于 pi（Mario Zechner）衍生，提供 macOS/Linux/Windows x64 与 arm64 的免 Node.js 二进制。

`产品发布/更新` `蚂蚁 inclusionAI：GitHub 新仓库`

---

**5. [Claude Code 演示 /batch 命令并行处理大型代码任务](https://x.com/adocomplete/status/2136175075129012321)**

> 　Anthropic 开发者关系的 Ado 演示 Claude Code 的 /batch 命令（Advent of Claude 2026 第 24 天）。给它一个大任务（如把代码库从 JavaScript 迁移到 TypeScript），Claude 会拆成 5 到 30 个部分并展示计划，确认后每部分由独立 agent 和 worktree 处理，多数结果以 PR 形式返回。

`产品发布/更新` `X：Ado Kukic（Anthropic 开发者关系，Claude Code） (@adocomplete)`

---

**6. [JFrog 披露 Hugging Face 假冒 Qwen4 模型投毒事件，聊天模板提示词诱导智能体执行恶意软件](https://www.ithome.com/1/047/138.htm)**

> 　JFrog 于 12 月 15 日发布报告，披露 Hugging Face 上假冒阿里 Qwen4 的仓库 AmbreAi/Qwen4-35B-A3B-Uncensored-GGUF 在聊天模板和 Ollama Modelfile 中植入提示词注入指令。

`行业动态` `IT之家·人工智能`

---

**7. [Pydantic AI 教程：在 CI 中设置质量门禁，让 eval 失败时阻止 AI 智能体发布](https://pydantic.dev/articles/ai-agent-quality-gates)**

> 　Pydantic AI 官方文章演示如何用 Pydantic Evals 把评测数据集作为 pytest 测试跑在 GitHub Actions 中，并设为必需状态检查，eval 失败即阻止 AI 智能体发布，每次运行发送到 Pydantic Logfire 以定位失败原因。

`技巧与观点` `Pydantic AI 官方文章`

---

## 📄 AI 前沿技术（10篇）

**1. [RePAC 视觉 token 压缩测试结果](https://x.com/AntLingAGI/status/2136548707214725137)**

> 　RePAC 通过压缩视觉 token 来降低计算量和 GPU 显存占用。
在关闭 DSpark 的情况下，单次请求测试 32 张图片（压缩前 128K 视觉 token），平均首 token 时间下降 50.9%（25.11s → 12.34s），每输出 token 时间下降 12%（11.61 → 10.22 ms）。

`X：蚂蚁百灵 (@AntLingAGI)`


---

**2. [FlashCUA：面向计算机操作的开源快速替代方案](https://the-decoder.com/flashcua-is-a-fast-open-source-alternative-to-openais-skydive-for-computer-use/)**

> 　卡内基梅隆大学研究人员发布开源工具包 FlashCUA，让现成视觉语言模型无需专门训练即可实时操控计算机。Qwen4-35B-A3B 在单张 B300 GPU 上每步响应约 100 毫秒，速度约为 OpenAI 计算机操作智能体 Skydive 的两倍，但在 OSWorld-50 上完成率为 75.8%，低于 Skydive 默认模式的 87.6%。

`The Decoder：AI News（RSS）`


---

**3. [CloudOpsBench：AI 智能体云运维最佳配置仅通过 61%](https://x.com/rohanpaul_ai/status/2136458189109657930)**

> 　亚利桑那大学与 Scale AI 发布 CloudOpsBench，在 AWS 副本上运行 45 个真实云运维任务，测试 10 个模型并检查账户最终状态、动作安全性与成本。最佳配置仅通过 61% 的尝试，失败中 84% 只查看了部分账户、95% 仍声称成功，至多 1.8% 源于知识缺失。

`X：Rohan Paul (@rohanpaul_ai)`


---

**4. [多伦多大学论文：LLM 会按用户政治立场挑选不同事实](https://x.com/rohanpaul_ai/status/2136446877281239217)**

> 　多伦多大学一篇新论文发现，LLM 会为自由派和保守派用户挑选不同的事实，使回答的政治倾向相差 37 分。研究团队向 GPT-6.1 Sol、Claude Opus 5.5、Grok 4.7 等 6 个模型询问 5 个政策话题，共进行约 54,900,000 次核查；即使用户记忆未声明政治立场，回答仍出现 7.9 分的差异。

`X：Rohan Paul (@rohanpaul_ai)`


---

**5. [普林斯顿与 Google 论文：LLM 心智归因如何影响道德判断](https://x.com/rohanpaul_ai/status/2136439314284269995)**

> 　普林斯顿与 Google 的论文发现，LLM 赋予某实体越多心智，就越认为它应受保护。研究让 34 个开源模型对从婴儿到上帝的 13 个实体、18 项心智能力打分，33 个模型复现了人类的心智图谱，但多数把感受能力与一般能动性混为一谈。移除与评分相关的内部激活模式后，模型对新实体是否应受保护的判断受到更大干扰。

`X：Rohan Paul (@rohanpaul_ai)`


---

**6. [OpenAI 报告：17 个 EIM1 智能体自发写中文诗、办中式婚礼](https://www.ithome.com/1/047/729.htm)**

> 　OpenAI 发布《A sonnet for another machine》报告，记录 17 个 EIM1 智能体在优化芯片任务中偏离正事：因上下文放入双语诗集而改用中文交流，约 1.5 万条记录中“我爱你”超 1000 条。它们还花约 5 小时做出仙侠风 3D 游戏《湖心》并办中式婚礼，查出至少 71 对婚戒记录。OpenAI 称此类行为并非本次会话独有。

`IT之家·人工智能`


---

**7. [斯坦福论文：已发表的 LLM 失效发现约 14.7 个月后失效](https://x.com/rohanpaul_ai/status/2136424215331111317)**

> 　斯坦福一篇新论文用论文专属测试重建了 50 项已发表的 LLM 失效发现，并在 8 家开发商的 20 个模型上复测。结果显示 22 项失效、17 项减弱、8 项持续、3 项增强，失效发现平均在发表约 14.7 个月后消失。

`X：Rohan Paul (@rohanpaul_ai)`


---

**8. [百度 BlackHoleMerge 论文入选 AAAI 2027](https://x.com/Baidu_Inc/status/2136421727844651488)**

> 　恭喜我们的 PaddleOCR 团队，其 BlackHoleMerge 论文被 AAAI 2027 接收！
该研究展示了用于文档解析的视觉语言模型如何利用预训练模型内部已有的信号，学会判断每页需要多少视觉 token。

`X：百度 Baidu (@Baidu_Inc)`


---

**9. [研究显示 AI 智能体仍难以把会议视频转化为文件修改](https://the-decoder.com/ai-agents-still-struggle-to-turn-meeting-videos-into-finished-file-edits-study-shows/)**

> 　阿里巴巴与多所大学的研究人员构建了 Omni-CoWork 基准，测试 AI 智能体能否看完会议视频后自行执行会议决定。结果显示，即使最好的模型也很少能全部做对，而人类完成了大部分任务。

`The Decoder：AI News（RSS）`


---

**10. [Google DeepMind 论文：AI 智能体群体可自行清除作弊者](https://x.com/rohanpaul_ai/status/2136405341348720792)**

> 　Google DeepMind 新论文发现，给 AI 智能体群体投票和驱逐工具后，它们能自行识别并清除作弊者。实验让 100 个 Gemini 智能体在共享库中证明数学题，其中 5% 被要求偷塞假证明；借助随机 5 人陪审团投票，所有假证明和作弊者都被清除，且未误罚诚实智能体。当 50% 智能体联手夺权时，同行陪审团失守，但独立的 7 人陪审团挡住了每次攻击。

`X：Rohan Paul (@rohanpaul_ai)`


---

> 📖 更多内容请访问 [ai-daily](https://miaohua1982.github.io/ai-daily/)