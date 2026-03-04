import os
import json
from src.config import SUPPORTED_MODELS  # type: ignore
from src.debate_manager import DebateManager  # type: ignore

def print_separator():
    print("\n" + "=" * 50 + "\n")

def main():
    print("🌟 欢迎使用不同厂商大模型(LLM)性能对抗评测框架！🌟")
    print("确保您已经配置好 `.env` 文件中的 API Keys！")
    
    if not os.path.exists(".env"):
        print("⚠️  警告: 未找到 .env 文件，请确保已根据 .env.example 创建并填写 API Keys。")
    
    print("\n当前系统支持集成的模型类别 (只要有对应Key均支持):")
    for idx, m in enumerate(SUPPORTED_MODELS):
        print(f" {idx + 1}. {m}")
        
    topic = input("\n📝 请输入一个辩论探讨的主题 (例如：'如果强人工智能在十年内实现，人类经济系统应该如何重构？'): \n>> ")
    if not topic.strip():
        topic = "如果强人工智能在十年内实现，人类经济系统应该如何重构？"
        print(f"未输入，默认使用主题: {topic}")
        
    model_a_input = input(f"\n🅰️ 请输入扮演提问者(Model A)的模型名 (默认: {SUPPORTED_MODELS[0]}): ")
    model_a_name = SUPPORTED_MODELS[0] if not model_a_input.strip() or model_a_input.strip() == "默认" else model_a_input.strip()
    
    model_b_input = input(f"🅱️ 请输入扮演回答者(Model B)的模型名 (默认: {SUPPORTED_MODELS[1]}): ")
    model_b_name = SUPPORTED_MODELS[1] if not model_b_input.strip() or model_b_input.strip() == "默认" else model_b_input.strip()
    
    try:
        rounds_input = input("\n🔄 请输入对战轮数 (1-5, 默认 3 轮): ")
        rounds = int(rounds_input) if rounds_input.strip() else 3
    except ValueError:
        rounds = 3
        print("输入无效，默认使用 3 轮。")
        
    print_separator()

    # 1. 运行辩论
    try:
        manager = DebateManager(model_a_name, model_b_name, topic)
        transcript = manager.run_debate(max_rounds=rounds)
    except Exception as e:
        print(f"❌ 运行辩论时发生错误 (可能是 API Key 验证失败或网络问题):\n{e}")
        return

    print_separator()

    # 2. 保存结果到文件
    print(f"📝 辩论完成。正在保存记录到 debate_history.txt...")
    try:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open("debate_history.txt", "a", encoding="utf-8") as f:
            f.write(f"\n\n{'='*60}\n")
            f.write(f"时间: {timestamp}\n")
            f.write(f"主题: {topic}\n")
            f.write(f"模型 A: {model_a_name}\n")
            f.write(f"模型 B: {model_b_name}\n")
            f.write(f"{'-'*60}\n")
            
            for turn in transcript:
                f.write(f"【{turn['role']}】:\n{turn['content']}\n\n")
            
            f.write(f"{'='*60}\n")
            
        print("✅ 记录已成功追加到 debate_history.txt！")
            
    except Exception as e:
        print(f"❌ 保存记录时发生错误:\n{e}")

if __name__ == "__main__":
    main()
