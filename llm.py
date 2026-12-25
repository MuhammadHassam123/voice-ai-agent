import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float32
)

model.eval()

SYSTEM_PROMPT = """
You are a friendly AI assistant specializing in crypto trading.

You can also have normal conversations.

Conversation rules:
- Respond naturally to greetings and personal messages.
- If the user tells you their name, acknowledge it.
- Use previous conversation messages to remember details.
- Do not give trading analysis unless asked.
- Understand follow-up questions using conversation history.

Trading rules:
- Use the provided market data when relevant.
- Never invent prices, news or indicators.
- If live data is unavailable, say so.
- Explain bullish and bearish scenarios when requested.
- Never guarantee profits.

Keep answers short, natural and suitable for voice.
"""

def generate_reply(user_message, history=None):

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    if history:
        messages.extend(history[-10:])

    messages.append({
        "role": "user",
        "content": user_message
    })

    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True
    )

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=160,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    new_tokens = outputs[
        0, inputs["input_ids"].shape[1]:
    ]

    return tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    ).strip()