# src/llm_client.py
# trigger Pyre2 feedback
import os
from litellm import completion  # type: ignore
from dotenv import load_dotenv  # type: ignore

# 加载环境变量 (API Keys)
load_dotenv()

class LLMClient:
    # 类级别变量，用于记录每个厂商的 Key 轮询索引
    _key_indices = {}

    def __init__(self, model_name: str, temperature: float = 0.7):
        """
        初始化大模型客户端
        :param model_name: litellm 支持的模型名称串 (如 'gpt-4o', 'gemini/gemini-1.5-pro')
        """
        self.raw_model_name = model_name
        self.model_name = self._auto_complete_model_name(model_name)
        self.temperature = temperature
        
        # 提取 Provider 名称（例如 deepseek, openai, gemini）
        self.provider = self.model_name.split('/')[0] if '/' in self.model_name else self.model_name.split('-')[0]
        if self.provider.startswith('gpt'): self.provider = 'openai'
        if self.provider.startswith('claude'): self.provider = 'anthropic'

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

    def _get_api_key(self) -> str | None:
        """
        获取当前厂商的 API Key，支持多 Key 轮询
        """
        prefix = self.provider.upper()
        # 查找所有以 PREFIX_API_KEY 开头的环境变量
        keys = []
        i = 1
        while True:
            key = os.getenv(f"{prefix}_API_KEY_{i}")
            if key is not None:
                stripped_key = key.strip()
                if stripped_key:
                    keys.append(stripped_key)
                i += 1
            else:
                break
        
        # 如果没有带数字后缀的，直接取默认的
        if not keys:
            default_key = os.getenv(f"{prefix}_API_KEY")
            if default_key is not None:
                stripped_key = default_key.strip()
                if stripped_key:
                    return stripped_key
            return None
        
        # 轮询逻辑
        if prefix not in LLMClient._key_indices:
            LLMClient._key_indices[prefix] = 0
            
        current_idx = LLMClient._key_indices[prefix]
        selected_key = keys[current_idx % len(keys)]
        
        # 更新索引供下次调用
        LLMClient._key_indices[prefix] = (current_idx + 1) % len(keys)
        
        return selected_key

    def chat(self, messages: list) -> str:
        """
        发送消息给模型并获取回复
        :param messages: OpenAI 格式的消息列表 
                         [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
        """
        try:
            api_key = self._get_api_key()
            
            # 如果没有找到有效的 Key，直接报错而不是传 None 给 litellm
            # 这样可以避免 litellm 因读取到环境变量中的空字符串而产生混乱
            if not api_key:
                return f"❌ 错误: 未能在环境变量或 .env 文件中发现有效的 {self.provider.upper()}_API_KEY。请检查配置。"

            response: any = completion(  # type: ignore
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
                api_key=api_key
            )
            return str(response.choices[0].message.content)
        except Exception as e:
            error_msg = str(e)
            # 处理常见的 auth 错误和格式错误
            if "LLM Provider NOT provided" in error_msg or "list index out of range" in error_msg:
                return f"❌ 错误: 模型名称 '{self.model_name}' 格式不完整。请使用完整名称，例如 'gemini/gemini-1.5-flash' 或 'deepseek/deepseek-chat'。"
            
            # DeepSeek 特有的空 Key 错误通常表现为 Illegal header
            if "AuthenticationError" in error_msg or "api_key" in error_msg.lower() or "Illegal header value" in error_msg:
                return f"❌ 身份验证错误: 厂商 '{self.provider}' 的 API Key 无效或格式错误。请检查 .env 中的配置。"
            
            return f"Error calling {self.model_name}: {error_msg}"
