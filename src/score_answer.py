import os 
from groq import Groq 
client = Groq(api_key=os.environ.get("GROQ_API_KEY")) 
RUBRIC = "Score the answer from 0 to 5 on Technical Accuracy, Clarity, Structure, Depth. Return JSON only." 
question = "Explain what RAG is and when you would use it instead of fine-tuning." 
user_answer = "RAG is when you give the model documents to read before answering, so it doesn't make stuff up." 
response = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role":"system","content":RUBRIC},{"role":"user","content":f"Question: {question} Answer: {user_answer}"}], response_format={"type":"json_object"}) 
print(response.choices[0].message.content) 
