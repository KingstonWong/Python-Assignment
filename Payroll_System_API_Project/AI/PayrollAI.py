import os
import json
from google import genai
from google.genai import types

os.environ["GEMINI_API_KEY"] = "AIzaSyCJDyVlzJqjvrjgM7na-hTK0Z3so0LOGCM"
client = genai.Client()

def ask_ai_payroll(user_input):
    system_prompt = """
    You are a Payroll SQL assistant.

    Convert the user request into a SAFE SQL SELECT query only.

    Database: Payroll_System

    Tables:
    EmployeeTable(employee_id, first_name, last_name, job_title, salary)
    PayslipTable(request_id, employee_id, start_date, end_date, gross_pay, deductions, benefit, net_pay, pay)

    Rules:
    - EPF Employer = gross_pay * 0.12
    - EPF Employee = gross_pay * 0.11
    - Only SELECT queries allowed
    - NO INSERT, UPDATE, DELETE
    - Output JSON only

    Output format:
    {
      "action": "SQL",
      "query": "SELECT ..."
    }
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=user_input,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json"
        )
    )

    return json.loads(response.text)
