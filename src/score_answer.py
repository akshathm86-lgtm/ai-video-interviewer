import os, json, urllib.request
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY")) if os.environ.get("GROQ_API_KEY") else None
QUESTIONS = ["Explain what RAG is and when you would use it instead of fine-tuning.", "What is an AI agent, and how is it different from a plain LLM call?", "Walk me through how you would build a simple chatbot using an LLM.", "What is a vector database, and why is it used in RAG?", "Tell me about a project you built with AI and what went wrong in it."]
RUBRIC = "Score the answer from 0 to 5 on Technical Accuracy, Clarity, Structure, Depth. Return JSON only."
POLLINATIONS_URL = "https://text.pollinations.ai/openai"

def parse_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    return json.loads(text)

def ask(question, ans):
    messages = [{"role": "system", "content": RUBRIC}, {"role": "user", "content": f"Question: {question}\nAnswer: {ans}"}]
    if client is not None:
        try:
            resp = client.chat.completions.create(model="openai/gpt-oss-120b", messages=messages, response_format={"type": "json_object"})
            return parse_json(resp.choices[0].message.content)
        except Exception as e:
            print("Groq failed, using Pollinations:", e)
    payload = json.dumps({"model": "openai", "messages": messages}).encode()
    req = urllib.request.Request(POLLINATIONS_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = json.loads(r.read())
    return parse_json(data["choices"][0]["message"]["content"])

results = []
for i, q in enumerate(QUESTIONS, 1):
    print(f"\n--- Question {i} of {len(QUESTIONS)} ---")
    print(q)
    ans = input("Your answer: ")
    score = ask(q, ans)
    results.append({"question": q, "answer": ans, "score": score})
    print("Score:", score)
print("\n=== SUMMARY ===")
for i, r in enumerate(results, 1):
    print(f"Q{i}: {r['score']}")
with open("data/results.json", "w") as f:
    json.dump(results, f, indent=2)
print("Saved to data/results.json")
