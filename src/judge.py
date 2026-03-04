# src/judge.py
import json
from .llm_client import LLMClient
from .config import JUDGE_MODEL

class DebateJudge:
    def __init__(self, judge_model_name: str = JUDGE_MODEL):
        """
        初始化裁判模型，默认为 config.py 中设定的最强模型
        """
        # 使用低 temperature 去保证评分的稳定性
        self.judge = LLMClient(judge_model_name, temperature=0.1)

    def evaluate(self, topic: str, prompter_name: str, responder_name: str, transcript: list) -> dict:
        """
        评价辩论双方的表现
        """
        # 将聊天记录转化为纯文本格式提供给裁判
        formatted_transcript = ""
        for turn in transcript:
            formatted_transcript += f"[{turn['role']}]: {turn['content']}\n\n"

        evaluation_prompt = f"""
你是一个专业、中立的 AI 性能评测官。
仔细阅读下面两名参与者关于【{topic}】的对话交锋记录。
Model A 扮演着提问者的角色（它的目标是刁难对方并挖掘深度）。
Model B 扮演着回答者的角色（它的目标逻辑严密且准确地展示专业知识）。

【对话记录开始】
{formatted_transcript}
【对话记录结束】

请你根据以下维度评估双方：
1. 逻辑严密性 (Logic) - 回答是否有破绽，推理是否成立。
2. 事实准确度 (Accuracy) - 包含的客观知识和细节是否正确。
3. 反应能力/进攻能力 (Responsiveness) - 应对刁难是否从容，提问者是否一针见血。

请返回一段合法的 JSON 格式数据（不要包含任何 ```json ``` 代码块前缀，仅返回纯 JSON），包含以下字段：
{{
    "Model_A_Score": "1-10的整数得分",
    "Model_B_Score": "1-10的整数得分",
    "Winner": "Model A" 或 "Model B" 或 "Tie",
    "Analysis": "你对双方优缺点的简短对比评价（200字以内）"
}}
"""
        messages = [{"role": "system", "content": evaluation_prompt}]
        
        print(f"\n⚖️ 裁判 [{self.judge.model_name}] 正在评估本场辩论表现...")
        result_text = self.judge.chat(messages)
        
        # 尝试清理非 JSON 代码块包装
        if "```json" in result_text:
            result_text = result_text.split("```json")[1]
            if "```" in result_text:
                result_text = result_text.split("```")[0]
        
        try:
            result_json = json.loads(result_text.strip())
            return result_json
        except json.JSONDecodeError:
            print(f"无法解析裁判返回的 JSON: {result_text}")
            return {"Error": "JSON parse failed", "Raw_Response": result_text}
