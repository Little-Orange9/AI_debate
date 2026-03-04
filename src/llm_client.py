# src/llm_client.py
# trigger Pyre2 feedback
import os
from litellm import completion  # type: ignore
from dotenv import load_dotenv  # type: ignore

# 加载环境变量 (API Keys)
load_dotenv()

class LLMClient:
    def __init__(self, model_name: str, temperature: float = 0.7):
        """
        初始化大模型客户端
        :param model_name: litellm 支持的模型名称串 (如 'gpt-4o', 'gemini/gemini-1.5-pro')
        """
        self.model_name = self._auto_complete_model_name(model_name)
        self.temperature = temperature

    def _auto_complete_model_name(self, name: str) -> str:
        """
        智能补全模型名称，将简写映射为完整路径
        """
        mapping = {
            "gemini": "gemini/gemini-2.0-flash",   # 对应用户提到的 2.x Flash
            "deepseek": "deepseek/deepseek-chat", # 对应 DeepSeek V3
            "claude": "claude-3-haiku-20240307",
            "openai": "gpt-4o",
            "gpt4": "gpt-4o",
            "gpt3": "gpt-3.5-turbo",
            "qwen": "dashscope/qwen-turbo",
        }
        
        lower_name = name.lower().strip()
        return mapping.get(lower_name, name)

    def chat(self, messages: list) -> str:
        """
        发送消息给模型并获取回复
        :param messages: OpenAI 格式的消息列表 
                         [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
        """
        try:
            response: any = completion(  # type: ignore
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
            )
            return str(response.choices[0].message.content)
        except Exception as e:
            error_msg = str(e)
            if "LLM Provider NOT provided" in error_msg or "list index out of range" in error_msg:
                return f"❌ 错误: 模型名称 '{self.model_name}' 格式不完整。请使用完整名称，例如 'gemini/gemini-1.5-flash' 或 'deepseek/deepseek-chat'。"
            if "AuthenticationError" in error_msg or "api_key" in error_msg.lower():
                return f"❌ 身份验证错误: 请检查 .env 文件中的 API Key 是否正确配置。"
            return f"Error calling {self.model_name}: {error_msg}"
