# AI 模型对抗评测与测试框架 (AI Defender Bench)

这是一个通过让两个不同的 AI 大语言模型（LLM）互相探讨、提问和挑战，来判定它们真实逻辑与知识水平的框架。
基于 Python + `litellm` 构建，只需要一份代码逻辑，就可以在 OpenAI, Google Gemini, Anthropic Claude, 阿里通义, 智谱, DeepSeek 等等几十种全球顶尖大模型之间发起“战斗”。

## 架构说明

* **Model A (提问者)**：获得“极端苛刻考官”的系统提示，负责向另一方发难、寻找对方回答的逻辑漏洞并进行多轮追问。
* **Model B (回答者)**：获得“行业专家”的系统提示，必须完美防御 Model A 的提问，进行有理有据的反驳和自我修正。
* **Judge模型 (裁判)**：在数轮激烈的交锋后，由一个能力最强大的中立模型（默认为 `gpt-4o`）阅读聊天记录，输出 `JSON` 格式的分数和详细点评。

## 安装步骤

### 1. 克隆 / 下载项目
在工作目录下打开终端。

### 2. 创建虚拟环境 (可选但推荐)
```bash
python -m venv venv
# Windows 激活
venv\Scripts\activate
# Mac/Linux 激活
source venv/bin/activate
```

### 3. 安装依赖核心包
```bash
pip install -r requirements.txt
```

### 4. 配置 API Key 环境变量
复制 `.env.example` 并重命名为 `.env`。
然后打开 `.env` 文件，把你手里可用的厂商 API 密钥都填进去（如果是国内中转代理API，也可以通过指定 `OPENAI_BASE_URL` 的方式注入）。

```env
OPENAI_API_KEY="sk-xxxx"
GEMINI_API_KEY="AIzaSyxxxx..."
# 根据需要填写你拥有的 Key

# 支持多 Key 轮询 (可选)
# 如果你想分摊额度，可以配置多个 Key（当前支持所有厂商）
DEEPSEEK_API_KEY_1="sk-key1"
DEEPSEEK_API_KEY_2="sk-key2"
```

## 进阶功能：多 API Key 自动轮询

当你在 `.env` 中为同一个厂商配置了带数字后缀的 Key（如 `DEEPSEEK_API_KEY_1`, `DEEPSEEK_API_KEY_2`）时，框架在发起请求时会自动在这些 Key 之间进行**轮询切换**。

*   **分摊负载**：有效分摊不同 Key 的 Rate Limit 限制。
*   **无需手动干预**：逻辑由 `src/llm_client.py` 自动处理，对业务逻辑透明。

## 开始交锋

在命令行中直接运行主入口文件：

```bash
python main.py
```

根据界面提示：
1. **输入你想给定的探讨主题**（也可直接回车使用内置的高难度议题）。
2. **分别输入充当提问方和回答方的模型名称**（如 `gpt-4o`, `deepseek/deepseek-chat`）。
3. **输入对战轮次 (建议 2-4 轮)**。
4. 躺平等待，观看控制台打印的它们你来我往的交互过程。最后框架会打印出胜负结论和点评！
