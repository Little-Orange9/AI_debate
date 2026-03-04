# src/debate_manager.py
from .llm_client import LLMClient
from .config import PROMPTER_SYSTEM_PROMPT, RESPONDER_SYSTEM_PROMPT

class DebateManager:
    def __init__(self, model_a_name: str, model_b_name: str, topic: str):
        """
        初始化辩论管理器
        :param model_a_name: 充当提问者的模型名称 (Prompter)
        :param model_b_name: 充当回答者的模型名称 (Responder)
        :param topic: 辩论/测试的主题
        """
        self.model_a = LLMClient(model_a_name, temperature=0.7)
        self.model_b = LLMClient(model_b_name, temperature=0.7)
        self.topic = topic
        
        # 初始化双方的对话上下文
        self.history_a = [
            {"role": "system", "content": PROMPTER_SYSTEM_PROMPT.format(topic=topic)},
            {"role": "user", "content": f"请针对主题【{topic}】提出你的第一个问题。"}
        ]
        self.history_b = [
            {"role": "system", "content": RESPONDER_SYSTEM_PROMPT.format(topic=topic)}
        ]
        
        # 记录完整的双边对话用于裁判打分
        self.full_transcript = []

    def run_debate(self, max_rounds: int = 3) -> list:
        """
        运行指定轮次的辩论交锋
        """
        print(f"\n[{self.model_a.model_name}] vs [{self.model_b.model_name}] 辩论开始！总计 {max_rounds} 轮。")
        
        for round_num in range(1, max_rounds + 1):
            print(f"\n--- 第 {round_num} 轮 ---")
            
            # 1. 提问者 (Model A) 发言
            question = self.model_a.chat(self.history_a)
            print(f"🔴 【{self.model_a.model_name}】提问:\n{question}\n")
            
            # 更新上下文
            self.history_a.append({"role": "assistant", "content": question})
            self.history_b.append({"role": "user", "content": question})
            self.full_transcript.append({"role": "Model A (Prompter)", "content": question})
            
            # 2. 回答者 (Model B) 回应
            answer = self.model_b.chat(self.history_b)
            print(f"🔵 【{self.model_b.model_name}】回答:\n{answer}\n")
            
            # 更新上下文
            self.history_b.append({"role": "assistant", "content": answer})
            # A 收到 B 的回答后继续追问
            self.history_a.append({"role": "user", "content": answer})
            self.full_transcript.append({"role": "Model B (Responder)", "content": answer})

        return self.full_transcript
