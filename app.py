import gradio as gr
import re
import json
import torch
import spaces
from transformers import AutoModelForCausalLM, AutoTokenizer
from database import init_db
from tools import available_functions, tools_schema

init_db()

MODEL_ID = "Qwen/Qwen2.5-3B-Instruct"

print("Model Yükleniyor...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.bfloat16
)
print("Model Yüklendi!")

@spaces.GPU
def chat_with_agent(user_message, history):
    model.to("cuda")
    
    messages = [{"role": "system", "content": "Sen profesyonel bir yapay zeka seyahat asistanısın. Sana verilen araçları (tools) kullanarak uçuş arayabilir, bilet alabilir ve rezervasyon sorgulayabilirsin. Yanıtlarını her zaman Türkçe ver. Kesinlikle kendi kafandan uçuş veya fiyat bilgisi uydurma; sadece veritabanından (araçlardan) dönen bilgileri kullan."}]
    
    for human, ai in history:
        messages.append({"role": "user", "content": human})
        if "**[Nihai Yanıt]**" in ai:
            clean_ai = ai.split("**[Nihai Yanıt]**")[-1].strip()
        else:
            clean_ai = ai
        messages.append({"role": "assistant", "content": clean_ai})
        
    messages.append({"role": "user", "content": user_message})
    
    output_log = ""
    
    for turn in range(4):
        text = tokenizer.apply_chat_template(messages, tools=tools_schema, add_generation_prompt=True, tokenize=False)
        inputs = tokenizer(text, return_tensors="pt").to(model.device)
        
        with torch.no_grad():
            outputs = model.generate(**inputs, max_new_tokens=256, do_sample=False)
            
        response_text = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
        
        tool_calls = list(re.finditer(r"<tool_call>\n(.*?)\n</tool_call>", response_text, re.DOTALL))
        
        if tool_calls:
            messages.append({"role": "assistant", "content": response_text})
            for match in tool_calls:
                tool_json_str = match.group(1)
                try:
                    tool_data = json.loads(tool_json_str)
                    func_name = tool_data.get("name")
                    func_args = tool_data.get("arguments", {})
                    
                    output_log += f"[Turn {turn+1}] Araç Çağrısı: -> {func_name}({func_args})\n"
                    yield output_log
                    
                    if func_name in available_functions:
                        func_result = available_functions[func_name](**func_args)
                    else:
                        func_result = json.dumps({"error": "Unknown function"})
                        
                    output_log += f"[Turn {turn+1}] DB'den Gelen Veri: <- {func_result}\n\n"
                    yield output_log
                    
                    messages.append({"role": "tool", "name": func_name, "content": func_result})
                except Exception as e:
                    output_log += f"\n[Hata] Tool parsing failed: {str(e)}\n"
                    yield output_log
        else:
            final_answer = output_log + f"**[Nihai Yanıt]**\n{response_text}"
            yield final_answer
            break

with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# ✈️ Agentic Flight Booking Assistant")
    gr.Markdown("Bu asistan, Qwen 2.5 LLM modelini ve SQLite veritabanını kullanarak **uçuş arama (Okuma)** ve **bilet alma (Yazma)** işlemlerini otonom Tool Calling mimarisi ile gerçekleştirir.")
    
    chatbot = gr.ChatInterface(
        fn=chat_with_agent,
        title="Otonom Bilet Asistanı",
        description="Örnek: 'İstanbul'dan Londra'ya uçuş var mı?', '1 numaralı uçuşa Osman adına bilet al.'",
    )

if __name__ == "__main__":
    demo.launch()
