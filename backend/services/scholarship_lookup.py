"""
Scholarship Lookup Service
--------------------------
A deterministic retrieval system for answering scholarship queries.
Returns formatted markdown lists of available scholarships and application instructions.
"""

import json
import os
from typing import Optional


class ScholarshipLookup:
    def __init__(self):
        self.scholarship_data = {}

    def load_data(self):
        file_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "scholarships_data.json"
        )
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                self.scholarship_data = json.load(f)
            print(f"Scholarship Data: Loaded successfully.")
        else:
            print(f"Scholarship Data: WARNING - file not found at {file_path}")

    def lookup(self, query: str) -> Optional[str]:
        if not self.scholarship_data:
            return None

        lower = query.lower().strip()

        # Is it asking about scholarships/financial aid?
        if not self._is_scholarship_query(lower):
            return None

        # Determine the intent of the query
        if self._wants_specific_eligibility(lower):
            return "This information is not available in the official knowledge base."

        if self._wants_application_process(lower):
            return self._format_application_process()
            
        if self._wants_contact_info(lower):
            return self._format_contact_info()
            
        if self._wants_available_scholarships(lower):
            return self._format_available_scholarships()

        # Fallback to available scholarships for generic queries
        return self._format_available_scholarships()


    # Keywords
    _SCHOLARSHIP_KEYWORDS = [
        "scholarship", "scholarships", "financial aid", "peef", "ehsaas", "concession"
    ]
    
    _APPLY_KEYWORDS = [
        "how to apply", "apply", "application", "procedure", "process", "where to apply", "submit"
    ]
    
    _ELIGIBILITY_KEYWORDS = [
        "eligibility", "eligible", "who can", "criteria", "requirements", "marks required", "merit"
    ]
    
    _CONTACT_KEYWORDS = [
        "contact", "phone", "email", "office hours", "number", "address", "where is", "help"
    ]

    def _is_scholarship_query(self, lower: str) -> bool:
        return any(kw in lower for kw in self._SCHOLARSHIP_KEYWORDS)

    def _wants_application_process(self, lower: str) -> bool:
        return any(kw in lower for kw in self._APPLY_KEYWORDS)
        
    def _wants_specific_eligibility(self, lower: str) -> bool:
        # Note: Right now we don't have exact eligibility criteria per scholarship.
        # This will trigger the "not available" message as requested by the user.
        return any(kw in lower for kw in self._ELIGIBILITY_KEYWORDS)
        
    def _wants_contact_info(self, lower: str) -> bool:
        return any(kw in lower for kw in self._CONTACT_KEYWORDS)

    def _wants_available_scholarships(self, lower: str) -> bool:
        return any(kw in lower for kw in ["what", "list", "available", "types", "which"])

    # Formatters
    def _format_available_scholarships(self) -> str:
        output = "### \ud83c\udf93 Available Scholarships & Financial Aid\n\n"
        for scholarship in self.scholarship_data.get("available_scholarships", []):
            output += f"- {scholarship}\n"
        
        output += "\n💡 **Tip:** Ask me *how to apply* or for the *scholarship office contact info*."
        return output

    def _format_application_process(self) -> str:
        output = "### \ud83d\udcc4 How to Apply for Scholarships\n\n"
        for step in self.scholarship_data.get("how_to_apply", []):
            output += f"- {step}\n"
        return output

    def _format_contact_info(self) -> str:
        contact = self.scholarship_data.get("contact", {})
        output = "### \ud83d\udce7 Scholarships & Financial Aid Office Contact\n\n"
        output += f"- **Email:** [{contact.get('email')}](mailto:{contact.get('email')})\n"
        output += f"- **Phone:** {contact.get('phone')}\n"
        output += f"- **Office Hours:** {contact.get('office_hours')}\n"
        return output

# Singleton
scholarship_lookup = ScholarshipLookup()
