# src/config.py
# trigger Pyre2 feedback

# 我们可以预先定义想要测试的模型列表
# Litellm 需要特定的前缀来识别模型提供商，例如: 'gpt-4o', 'claude-3-opus-20240229', 'gemini/gemini-1.5-pro', 'deepseek/deepseek-chat'
SUPPORTED_MODELS = [
    "gpt-4o",
    "deepseek/deepseek-chat",
    "gemini/gemini-2.0-flash",
    "claude-3-haiku-20240307",
    "dashscope/qwen-turbo"
]

# 担任裁判的模型，通常选择能力最强、最中立的模型
JUDGE_MODEL = "gpt-4o"

# 默认的系统提示模板
PROMPTER_SYSTEM_PROMPT = """你是一个资深的并且非常刁钻的考官。
你的任务是针对主题【{topic}】向另一位AI提问，通过不断深挖细节来测试它的真实水平。
你需要仔细倾听对方的回答，如果对方回答表面化、有逻辑漏洞或事实错误，你必须直接指出并继续追问。
每次只提一个问题。"""

RESPONDER_SYSTEM_PROMPT = """你是一个行业专家。
请回答考官关于【{topic}】的问题，尽力展现你的逻辑和知识准确性。
如果考官的质疑是错的，请有理有据地反驳；如果你的确有疏漏，请补充完善。"""
