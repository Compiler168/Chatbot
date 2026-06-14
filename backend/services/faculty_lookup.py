"""
Faculty Lookup Service
----------------------
A deterministic retrieval system for answering faculty and staff queries.
Returns exactly formatted markdown lists of department faculty.
"""

import json
import os
from typing import Optional


class FacultyLookup:
    def __init__(self):
        self.faculty_data = None
        self.departments = []

    def load_data(self):
        file_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "faculty_data.json"
        )
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                self.faculty_data = json.load(f)
                self.departments = self.faculty_data.get("departments", [])
            print(f"Faculty Data: Loaded {len(self.departments)} departments.")
        else:
            print(f"Faculty Data: WARNING \u2014 file not found at {file_path}")

    def lookup(self, query: str) -> Optional[str]:
        if not self.departments:
            return None

        lower = query.lower().strip()

        # Is it asking about faculty/teachers?
        if not self._is_faculty_query(lower):
            return None

        # Check for specific department
        matched_dept = self._extract_department(lower)
        if matched_dept:
            return self._format_department_faculty(matched_dept)

        return None

    _FACULTY_KEYWORDS = [
        "faculty", "staff", "teacher", "teachers", "professor", "professors",
        "lecturer", "lecturers", "dean", "who is teaching", "instructor", "instructors"
    ]

    def _is_faculty_query(self, lower: str) -> bool:
        return any(kw in lower for kw in self._FACULTY_KEYWORDS)

    def _extract_department(self, lower: str) -> Optional[dict]:
        for dept in self.departments:
            for alias in dept.get("aliases", []):
                if alias in lower:
                    return dept
        return None

    def _format_department_faculty(self, dept: dict) -> str:
        dept_name = dept['department_name']
        output = f"{dept_name} \u2013 Faculty Members\n\n"
        
        for member in dept['faculty']:
            name = member['name']
            designation = member['designation']
            qual = f" ({member['qualification']})" if member['qualification'] else ""
            
            # Combine designation, role and qual properly to match exactly what user wants
            # Format: Name — Role, Designation (Qualification)(URL) or just what is specified.
            # User format: Professor Muhammad Amjad — Dean, Faculty of Engineering(URL)
            # Engr. Dr. Muhammad Faheem Khalil Paracha — Incharge Computer Engineering Program, Lecturer (PhD)(URL)
            
            # Let's piece it together:
            if member['qualification']:
                title_part = f" \u2014 {member['role']}, {member['designation']} ({member['qualification']})"
                if member['role'] == member['designation']:
                    title_part = f" \u2014 {member['designation']} ({member['qualification']})"
            else:
                title_part = f" \u2014 {member['designation']}"
            
            # Use exactly the structure provided in the example
            url = f"({member['url']})" if member['url'] else ""
            
            # Override for dean specifically to match example exactly
            if "Dean" in member['designation']:
                title_part = f" \u2014 {member['designation']}"
            
            output += f"\u2022 {name}{title_part}{url}\n"

        return output

# Singleton
faculty_lookup = FacultyLookup()
