import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=api_key)

models = []
print("Available models:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")
        models.append(model.name)

with open("available_models.txt", "w") as f:
    f.write("\n".join(models))
    
print(f"\n{len(models)} models saved to available_models.txt")
