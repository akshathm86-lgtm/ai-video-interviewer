import os, json 
from groq import Groq 
client = Groq(api_key=os.environ.get("GROQ_API_KEY")) 
QUESTIONS = ["Explain what RAG is and when you would use it instead of fine-tuning.", "What is an AI agent, and how is it different from a plain LLM call?", "Walk me through how you would build a simple chatbot using an LLM.", "What is a vector database, and why is it used in RAG?", "Tell me about a project you built with AI and what went wrong in it."] 
RUBRIC = "Score the answer from 0 to 5 on Technical Accuracy, Clarity, Structure, Depth. Return JSON only." 
results = [] 
for i, q in enumerate(QUESTIONS, 1): 
    print(f"\n--- Question {i} of {len(QUESTIONS)} ---") 
    print(q) 
    ans = input("Your answer: ") 
    resp = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role":"system","content":RUBRIC},{"role":"user","content":f"Question: {q}\nAnswer: {ans}"}], response_format={"type":"json_object"}) 
    score = json.loads(resp.choices[0].message.content) 
    results.append({"question": q, "answer": ans, "score": score}) 
    print("Score:", score) 
print("\n=== SUMMARY ===") 
for i, r in enumerate(results, 1): 
    print(f"Q{i}: {r['score']}") 
with open("data/results.json", "w") as f: 
    json.dump(results, f, indent=2) 
print("Saved to data/results.json") 
