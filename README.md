<div align="center">
  <h1>🚀 小红书 AI 全自动运营矩阵 (Xiaohongshu AI Auto-Publishing Matrix)</h1>
  <p><b>基于 OpenClaw 智能体架构的 24/7 全时段科技资讯抓取、爆款文案生成与小红书全自动存草稿系统。</b></p>
</div>

---

## 📖 项目简介
本项目是一个企业级全栈 AI 自动化工作流，旨在让您的“科技/AI热点”小红书账号实现真正的“全自动无人值守”运营。

通过打通 **OpenClaw** (智能体中枢)、**Pollinations AI** (轻量级大模型中翻)、**Zhipu CogView-3** (爆款配图生成) 以及定制的 **xHS-MCP Go 插件** (无头浏览器防封杀投递)，本系统能够静默在后台搜刮全球最新 AI 突破，把难懂的万字英文论文压缩成 2 句话中文推送到你的 Slack，并在你打字确认的瞬间，全自动写好文案、配好 3 张网感大图，直接塞进你的小红书草稿箱！

### ✨ 核心特性
- **🕒 一日三更定时矩阵**: 守护进程每天在用户活跃高峰 (08:30, 14:00, 19:30) 准时唤醒引擎。
- **🕷️ 外网学术与热点级穿透**: 绕过复杂 WAF 墙，无情剥离 DaheiAI 资讯内部的垃圾 GitHub 链接，并直连 Arxiv 获取全球最高热度英文学术论文。
- **🧠 万字外语强制 100% 中文化**: 采用工业级 JSON POST 请求重写了翻译调用，最高支持 45 秒超长阅读耐受，无论输入的学术论文有多长，绝对不爆 414 URI 错误，强制输出 2 句极简纯中文摘要。
- **💅 Slack “子弹笔记”式 UI 推送**: 摈弃花里胡哨的排版和长篇大论，把最硬核的 7 条资讯变成整整齐齐的纯点列式清单，直接喂到你的 Slack 聊天框中。
- **🎨 智谱 CogView-3 多机位摄影**: 拒绝千篇一律的 AI 头像！系统撰写文案时，会同步召唤 Zhipu 连出三张截然不同的配图（宏大场景 Cinematic、微距交互 Macro、数据震撼图 Data Impact）。
- **🤖 MCP 幽灵隐身投递**: 丢掉容易被封号的野生 Python 收发包。通过搭载 `go-rod` 的无头 Chromium 矩阵与预注入的 Cookie，系统完全模拟真人鼠标和打字轨迹，并且**强制将内容保存在您的“草稿箱”中（`save_draft: true`）**，在确保您拥有最终发布权的同时，100% 躲开机器人封禁。

---

## 📂 开源核心文件结构
如果要将本工程上传至 GitHub，您只需要打包以下核心骨架（**上传前请务必删除您个人的 API Keys 和 Cookie 文件！**）：

1. **`/scripts/ai_hotspot_search.py`** 
   *抓取与 Slack 推送引擎。* 它负责爬取大黑和 Arxiv，利用 Pollinations AI 做极速中翻摘要（纯 JSON POST 请求），格式化“早中晚”问候语，并触发 Slack Webhook 发布清单。
2. **`/scripts/create_xhs_note.py`** 
   *内容主理人（Content Creator）。* 当 OpenClaw 接到指令后会执行它。它接管指定的话题，重度调用大模型生成带有 Emoji 的爆款文案（标题严格锁死 20 字），向智谱进发连捞 3 张风格图，最后呼叫底层 MCP。
3. **`/scripts/xiaohongshu_daily.py`** 
   *定时起搏器（The Timekeeper Daemon）。* 一个通过 `schedule` 库编写的常驻 Python 后台守护进程，负责每天准时扣动第一发扳机。
4. **`xiaohongshu-mcp/` (完整的 Go 语言插件目录)**
   *无头投递员。* 接收标准的 MCP 指令，控制真实的隐形浏览器与小红书网页版进行登录与交互。
5. **`.agents/workflows/xiaohongshu_autopost.md`**
   *智能体的记忆与法则。* 这个 Markdown 文件教会了 OpenClaw：“当主人发了制作小红书的编号，我该怎么传参，我该调用哪个 Python”。

---

## ⚙️ 部署与架构搭建

### 1. 基础环境
- Python 3.10+
- Go 1.21+ (用于编译 MCP 插件)
- 本地安装有 Chromium 或 Google Chrome
- 正常的 Slack 频道与 Webhook URL
- 智谱 AI API Key 工具台密钥

### 2. 配置无头浏览器 MCP (xiaohongshu-mcp)
我们需要让浏览器带着你的身份去模拟打字，而不是每次扫码。
1. 在日常浏览器中正常登录小红书创作者中心。
2. 按 `F12`，把代表你身份的 `web_session` 等 Cookie 复制下来。
3. 粘贴进插件目录的 `xiaohongshu-mcp/cookies.json` 文件中。
4. 编译这个 Go 插件：`go build -o build/xiaohongshu-plugin main.go`
5. 把这个插件的执行路径注册进 OpenClaw 的 MCP 配置文件中。

### 3. OpenClaw 中枢与大语言模型 (ModelScope / 硅基流动)
你需要一个接管全局机器人的统帅。
1. 安装 **OpenClaw**。
2. 将 OpenClaw 的底层逻辑模型配置为走 **ModelScope** 或本地 API 接口（如：`http://127.0.0.1:11434/v1` 搭配随便哪个你喜欢的本地闭源管家模型）。
3. 绑定好 OpenClaw 和 Slack 之间的 Token，确保它能听懂你在公屏打字。

### 4. 组装 Python 脚本链
1. 安装必备库: `pip install requests schedule`
2. 在相同的脚本运行环境，把你的 Slack Webhook URL 填入全局配置或环境变量。
3. 在服务器上将 `xiaohongshu_daily.py` 挂入后台无休眠运行：
   ```bash
   nohup python3 /path/to/scripts/xiaohongshu_daily.py &
   ```

---

## 🕹️ 日常实战演示

1. **早晨 08:30**: `xiaohongshu_daily.py` 自己醒了，按下了搜索开关 `ai_hotspot_search.py`。
2. **狂暴搜刮**: 脚本突袭大黑与 Arxiv，砍掉废代码，榨出 7 篇硬核科技资讯原文。
3. **LLM 极致浓缩**: 几千字的英文摘要被硬塞进 JSON POST 报文砸向 Pollinations AI 节点。在 45秒 的容忍等待中，模型被强令必须“只讲两句纯中文”。
4. **Slack 汇报**: 此时您的手机 Slack 弹出 7 条排版极致干净的“子弹笔记”。结尾问你：“💡 *回复选择制作小红书 [编号]*”。
5. **人类最高拍板（Human in the loop）**: 您扫了一眼，觉得 第 3 条 和 第 7 条 很牛。您在 Slack 群里打字：`制作小红书 3, 7`。
6. **OpenClaw 发力**: OpenClaw 翻开它的 `xiaohongshu_autopost.md` 记忆本，看懂了你的意思，转身调取 `create_xhs_note.py` 并传入这俩 ID。
7. **创作黑箱**: 创作脚本瞬间写完带满 🔥 和 💡 的绝佳文案，并从智谱 AI 那儿下发了 3 张刚刚画好的电影级网感美图。
8. **落库上树**: 隐形浏览器接管大局，以您的名义登入系统，熟练地填入标题、正文、上传三张美图，并乖乖地按下了 **“保存草稿”** 键。

*到这一步，您所要做的，只是睡醒了躺在床上，拿起手机点开小红书，检查一下这篇惊艳的草稿，然后点击发布！*
