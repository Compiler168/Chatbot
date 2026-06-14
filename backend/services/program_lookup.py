"""
Program & Eligibility Lookup Service
------------------------------------
A dedicated, structured retrieval system for answering program and eligibility queries.
Performs deterministic matching against programs_data.json and returns Markdown answers.
"""

import json
import os
import re
from typing import Optional


class ProgramLookup:
    def __init__(self):
        self.programs_data = None
        self.program_groups = []

    def load_data(self):
        file_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "programs_data.json"
        )
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                self.programs_data = json.load(f)
                self.program_groups = self.programs_data.get("program_groups", [])
            print(f"Program Data: Loaded {len(self.program_groups)} program groups.")
        else:
            print(f"Program Data: WARNING — file not found at {file_path}")

    def lookup(self, query: str) -> Optional[str]:
        if not self.program_groups:
            return None

        lower = query.lower().strip()

        # Check if the query is asking about programs or eligibility
        if not self._is_program_or_eligibility_query(lower):
            return None

        # Determine the user's intent
        wants_eligibility = self._wants_eligibility(lower)
        program_alias = self._extract_program(lower)

        # Case 1: Wants eligibility for a specific program
        if wants_eligibility and program_alias:
            return self._format_eligibility(program_alias)

        # Case 2: Wants general eligibility criteria (no specific program)
        if wants_eligibility and not program_alias:
            return self._format_all_eligibility()

        # Case 3: Asking about programs offered (specific department/faculty implies search, but we just list all or matching)
        if program_alias:
            # Maybe they just mentioned a program name, if they didn't ask for eligibility or fees, we can show program info
            return self._format_program_info(program_alias)

        # Case 4: General list of programs
        if self._wants_program_list(lower):
            return self._format_all_programs()

        return None

    # --- Detection Helpers ---

    _PROGRAM_KEYWORDS = [
        "program", "programs", "course", "courses", "degrees", "degree",
        "offer", "offered", "available", "list of", "department", "departments",
        "apply", "admission", "admissions", "eligibility", "criteria",
        "eligible", "qualification", "qualifications", "marks required", "percentage required",
        "diploma"
    ]

    def _is_program_or_eligibility_query(self, lower: str) -> bool:
        # Avoid intercepting fee queries which are handled by fee_lookup
        if any(w in lower for w in ["fee", "fees", "cost", "charges", "price", "kitni", "kitna"]):
            return False
            
        return any(kw in lower for kw in self._PROGRAM_KEYWORDS)

    def _wants_eligibility(self, lower: str) -> bool:
        return any(kw in lower for kw in [
            "eligibility", "criteria", "eligible", "qualification", 
            "marks required", "percentage required", "can i apply", "requirements"
        ])

    def _wants_program_list(self, lower: str) -> bool:
        return any(kw in lower for kw in [
            "what programs", "list programs", "available programs", 
            "programs offered", "list of programs", "all programs", "which programs", "what courses"
        ])

    def _extract_program(self, lower: str) -> Optional[str]:
        """Returns the best-matching alias string from program groups."""
        all_aliases = set()
        for g in self.program_groups:
            for a in g.get("aliases", []):
                all_aliases.add(a.lower())
            for p in g.get("programs", []):
                all_aliases.add(p.lower())

        # Sort by length descending to match longest phrase first
        sorted_aliases = sorted(all_aliases, key=len, reverse=True)
        for alias in sorted_aliases:
            # Ensure it matches as a whole word or significant part
            if alias in lower:
                return alias
        return None

    def _find_groups_for_program(self, alias: str) -> list:
        results = []
        alias_lower = alias.lower()
        for g in self.program_groups:
            all_names = [a.lower() for a in g.get("aliases", [])] + \
                        [p.lower() for p in g.get("programs", [])]
            if alias_lower in all_names:
                results.append(g)
        return results

    # --- Formatters ---

    def _format_eligibility(self, alias: str) -> str:
        groups = self._find_groups_for_program(alias)
        if not groups:
            return None

        # Just take the first matching group for eligibility
        group = groups[0]
        note = self.programs_data["metadata"]["note"]
        
        # Find the exact program name that matched if possible, or just use the category
        program_name = alias.title()
        
        return (
            f"### 📋 Eligibility Criteria for {program_name}\n\n"
            f"**Category:** {group['category']}\n\n"
            f"**Criteria:**\n"
            f"{group['eligibility']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Admissions*"
        )

    def _format_program_info(self, alias: str) -> str:
        groups = self._find_groups_for_program(alias)
        if not groups:
            return None
            
        group = groups[0]
        return (
            f"### 🎓 {alias.title()} at University of Layyah\n\n"
            f"This program is offered under **{group['category']}**.\n\n"
            f"**Eligibility Criteria:**\n"
            f"{group['eligibility']}\n\n"
            f"💡 **Tip:** You can also ask me about the *fee structure* for {alias.title()}!"
        )

    def _format_all_eligibility(self) -> str:
        note = self.programs_data["metadata"]["note"]
        rows = ""
        for g in self.program_groups:
            # We don't want to list all programs here, just the categories and their criteria
            category = g["category"]
            eligibility = g["eligibility"].replace('\n', '<br>')
            rows += f"| **{category}** | {eligibility} |\n"

        return (
            f"### 📋 General Eligibility Criteria\n\n"
            f"| Program Category | Eligibility |\n"
            f"|------------------|-------------|\n"
            f"{rows}\n"
            f"> ℹ️ *{note}*\n\n"
            f"💡 **Tip:** Ask me about the eligibility for a *specific program* (e.g., 'BSCS eligibility')."
        )

    def _format_all_programs(self) -> str:
        note = self.programs_data["metadata"]["note"]
        output = f"### 🏫 Programs Offered at University of Layyah\n\n"
        
        for g in self.program_groups:
            output += f"#### {g['category']}\n"
            for p in g["programs"]:
                output += f"- {p}\n"
            output += "\n"
            
        output += (
            f"> ℹ️ *{note}*\n\n"
            f"💡 **Tip:** Ask me about the *eligibility criteria* or *fee structure* for any of these programs!\n\n"
            f"*Source: Official University of Layyah*"
        )
        return output

# Singleton
program_lookup = ProgramLookup()
