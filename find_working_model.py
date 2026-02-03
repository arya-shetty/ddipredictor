import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=api_key)

candidates = [
    "gemini-2.0-flash-exp",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-pro",
]

log_path = r"C:\Users\ARYA\Desktop\ddipredictor\model_test_log.txt"

with open(log_path, "w") as f:
    f.write("Starting test...\n")
    found = False
    for model_name in candidates:
        try:
            f.write(f"Testing {model_name}...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Test")
            f.write(f"SUCCESS: {model_name} worked!\n")
            found = True
            break
        except Exception as e:
            f.write(f"Failed {model_name}: {e}\n")

    if not found:
        f.write("\nListing all available models:\n")
        try:
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    f.write(f"Available: {m.name}\n")
        except Exception as e:
            f.write(f"List models failed: {e}\n")
