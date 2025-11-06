import os
import requests
from app.config import Config

HF_API_URL = Config.HF_MODEL_URL
HF_API_KEY = Config.HF_API_KEY

def analyze_complaint_hf(complaint_text: str):
    """
    Calls the Hugging Face Inference API to analyze complaint text.
    NOTE: This requires a paid or private model for true legal reasoning.
    For this demo, we use a general-purpose model to show an end-to-end connection.
    """
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    
    # A simple prompt for a general-purpose model
    prompt = f"""
    Analyze the following legal complaint and provide a structured JSON response.
    The complaint is: "{complaint_text}"
    
    Your response must be a JSON object with these exact keys:
    - "summary": A brief summary of the incident.
    - "suggested_sections": A list of relevant legal sections (e.g., ["IPC 302", "IPC 379"]).
    - "reasoning": A list of strings, where each string explains the reasoning for a suggested section.
    
    Example response format:
    {{
        "summary": "The complainant's wallet was stolen at the market.",
        "suggested_sections": ["IPC Section 379"],
        "reasoning": ["IPC Section 379 (Theft) is suggested because the complainant reports property being taken without permission."]
    }}
    
    Now, analyze the complaint:
    """
    
    try:
        response = requests.post(HF_API_URL, headers=headers, json={"inputs": prompt})
        
        if response.status_code == 200:
            # The output format depends heavily on the model.
            # A T5 model might return: [{'generated_text': '{...}'}]
            # A GPT-2 model might return: [{'generated_text': 'prompt... {...}'}]
            # We must parse this. This is a common point of failure.
            
            # This parsing is highly speculative and depends on the model
            generated_text = response.json()[0]['generated_text']
            
            # Try to find the JSON block
            json_start = generated_text.find('{')
            json_end = generated_text.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                json_str = generated_text[json_start:json_end]
                return json.loads(json_str)
            else:
                return {"error": "AI response parsing failed. Raw: " + generated_text}
                
        else:
            return {"error": f"AI API Error: {response.status_code}", "details": response.text}
            
    except Exception as e:
        return {"error": f"An exception occurred: {str(e)}"}


def analyze_complaint_mock(complaint_text: str):
    """
    A mock function that returns a realistic AI response.
    This ensures the app is fully testable end-to-end without a live API.
    """
    # Simple logic to make the mock slightly dynamic
    sections = []
    reasoning = []
    
    if "stole" in complaint_text or "theft" in complaint_text:
        sections.append("IPC Section 379")
        reasoning.append("IPC Section 379 (Theft) is suggested due to the report of property being taken without consent.")
    if "hit" in complaint_text or "assault" in complaint_text:
        sections.append("IPC Section 323")
        reasoning.append("IPC Section 323 (Voluntarily causing hurt) is suggested due to physical assault being mentioned.")
    if "cyber" in complaint_text or "online" in complaint_text:
        sections.append("IT Act Section 66")
        reasoning.append("IT Act Section 66 is suggested as the incident involves a computer or online fraud.")
        
    if not sections:
        sections = ["IPC Section 500"]
        reasoning = ["IPC Section 500 (Defamation) suggested as a placeholder. Please review the complaint for specific offenses."]

    return {
        "summary": f"Mock summary of the incident: '{complaint_text[:50]}...'",
        "suggested_sections": sections,
        "reasoning": reasoning,
        "generated_fir_draft": f"""
FIRST INFORMATION REPORT (DRAFT)
---------------------------------

1. Date and Time of Incident: [Please specify]
2. Place of Incident: [Please specify]
3. Complainant's Details: [Please specify name and address]
4. Accused Person(s): [If known, or 'Unknown']

5. Brief Description of Incident (As reported):
{complaint_text}

6. AI-Generated Summary:
{f"Mock summary of the incident: '{complaint_text[:50]}...'"}

7. AI-Suggested Legal Sections:
{', '.join(sections)}

8. Legal Reasoning:
{' '.join(reasoning)}

---------------------------------
Disclaimer: This is an AI-generated draft. It must be reviewed and verified by a qualified Police Officer.
        """
    }