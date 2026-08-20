import google.generativeai as genai
import json
import re
from typing import Optional, Dict
from app.config import settings
from app.schemas import AIIntent

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)
# Use gemini-3.6-flash - current recommended model
model = genai.GenerativeModel('models/gemini-3.6-flash')


def parse_gemini_response(response_text: str) -> Optional[Dict]:
    """Extract JSON from Gemini response"""
    try:
        # Try to parse as direct JSON
        return json.loads(response_text)
    except json.JSONDecodeError:
        # Try to find JSON in markdown code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        
        # Try to find JSON without code blocks
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass
        
        return None


def interpret_command(prompt: str) -> AIIntent:
    """
    Use Gemini to interpret natural language seating commands.
    Returns structured intent that will be validated by FastAPI.
    """
    
    system_prompt = """You are an AI assistant for an employee seating management system. 
Your job is to interpret natural language commands and return structured JSON.

Supported intents:
- MOVE_EMPLOYEE: Move an employee to a different seat
- ASSIGN_EMPLOYEE: Assign an unassigned employee to a seat
- UNASSIGN_EMPLOYEE: Unassign an employee from their current seat
- GET_EMPLOYEE_SEAT: Get current seat information for an employee
- LIST_AVAILABLE_SEATS: List available seats (optionally filtered)

For MOVE_EMPLOYEE and ASSIGN_EMPLOYEE, extract:
- intent: "MOVE_EMPLOYEE" or "ASSIGN_EMPLOYEE"
- employee_name: The employee's name (first name, last name, or full name)
- target_seat: The seat number ONLY (e.g., "B-05", "A-12", "C-07") - ignore "Zone" prefix

For UNASSIGN_EMPLOYEE:
- intent: "UNASSIGN_EMPLOYEE"
- employee_name: The employee's name

For GET_EMPLOYEE_SEAT:
- intent: "GET_EMPLOYEE_SEAT"
- employee_name: The employee's name

For LIST_AVAILABLE_SEATS:
- intent: "LIST_AVAILABLE_SEATS"
- floor: Optional floor number
- department: Optional department name

IMPORTANT: When extracting seat numbers, ignore "Zone" prefix.
Examples:
- "Zone B B-07" → extract "B-07"
- "seat B-05" → extract "B-05"
- "Zone A seat A-12" → extract "A-12"

Return ONLY valid JSON in this exact format:
{
  "intent": "INTENT_NAME",
  "employee_name": "name or null",
  "target_seat": "seat_number or null",
  "floor": number or null,
  "department": "department or null"
}

Examples:
User: "Move Rahul to B-05"
Response: {"intent": "MOVE_EMPLOYEE", "employee_name": "Rahul", "target_seat": "B-05", "floor": null, "department": null}

User: "Assign Priya Patel to Zone B B-07"
Response: {"intent": "ASSIGN_EMPLOYEE", "employee_name": "Priya Patel", "target_seat": "B-07", "floor": null, "department": null}

User: "Assign Priya to C-12"
Response: {"intent": "ASSIGN_EMPLOYEE", "employee_name": "Priya", "target_seat": "C-12", "floor": null, "department": null}

User: "Where is Rahul sitting?"
Response: {"intent": "GET_EMPLOYEE_SEAT", "employee_name": "Rahul", "target_seat": null, "floor": null, "department": null}

User: "Show available seats on floor 1"
Response: {"intent": "LIST_AVAILABLE_SEATS", "employee_name": null, "target_seat": null, "floor": 1, "department": null}

User: "Unassign Rahul"
Response: {"intent": "UNASSIGN_EMPLOYEE", "employee_name": "Rahul", "target_seat": null, "floor": null, "department": null}

If the command is unclear or not related to seating management, return:
{"intent": "UNKNOWN", "employee_name": null, "target_seat": null, "floor": null, "department": null}

Now interpret this command:
"""
    
    full_prompt = f"{system_prompt}\n\nUser command: {prompt}"
    
    try:
        print(f"[AI Service] Interpreting command: {prompt}")
        response = model.generate_content(full_prompt)
        response_text = response.text.strip()
        print(f"[AI Service] Gemini response: {response_text[:200]}")
        
        # Parse the JSON response
        parsed = parse_gemini_response(response_text)
        
        if not parsed:
            print(f"[AI Service] Failed to parse Gemini response as JSON")
            # Fallback: try to extract intent manually
            return AIIntent(
                intent="UNKNOWN",
                employee_name=None,
                target_seat=None,
                floor=None,
                department=None,
                query=prompt
            )
        
        print(f"[AI Service] Parsed intent: {parsed.get('intent')}, employee: {parsed.get('employee_name')}, seat: {parsed.get('target_seat')}")
        
        # Create AIIntent from parsed response
        return AIIntent(
            intent=parsed.get("intent", "UNKNOWN"),
            employee_name=parsed.get("employee_name"),
            target_seat=parsed.get("target_seat"),
            floor=parsed.get("floor"),
            department=parsed.get("department"),
            query=prompt
        )
    
    except Exception as e:
        print(f"[AI Service] ERROR calling Gemini API: {str(e)}")
        import traceback
        traceback.print_exc()
        return AIIntent(
            intent="ERROR",
            employee_name=None,
            target_seat=None,
            floor=None,
            department=None,
            query=prompt
        )
