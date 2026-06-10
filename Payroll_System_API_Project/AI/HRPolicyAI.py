import os
from google import genai
from google.genai import types


os.environ["GEMINI_API_KEY"] = "AIzaSyCJDyVlzJqjvrjgM7na-hTK0Z3so0LOGCM"
client = genai.Client()

def load_policy():
    with open("AI/policy.txt", "r", encoding="utf-8") as f:
        return f.read()

def ask_hr_policy(question):
    policy_text = load_policy()

    prompt = f"""
You are an HR Policy Assistant.
Answer ONLY using the policy text below.
If the answer is not found in the policy, say:
"I am sorry, this information is not available in the HR policy."

HR POLICY:
{policy_text}

Question:
{question}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2  # reduce hallucination
        )
    )

    return response.text
