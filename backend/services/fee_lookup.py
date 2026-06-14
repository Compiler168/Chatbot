"""
Fee Structure Lookup Service
----------------------------
A dedicated, structured retrieval system for answering fee-related questions.
This module does NOT depend on the LLM — it performs deterministic keyword-based
matching against the fee_structure.json knowledge base and returns pre-formatted
Markdown answers.
"""

import json
import os
import re
from typing import Optional


class FeeStructureLookup:
    def __init__(self):
        self.fee_data = None
        self.fee_groups = []

    def load_data(self):
        """Load the fee structure JSON from disk."""
        file_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "fee_structure.json"
        )
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                self.fee_data = json.load(f)
                self.fee_groups = self.fee_data.get("fee_groups", [])
            print(f"Fee Structure: Loaded {len(self.fee_groups)} fee groups.")
        else:
            print(f"Fee Structure: WARNING — file not found at {file_path}")

    # ──────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────

    def lookup(self, query: str) -> Optional[str]:
        """
        Main entry point.  Returns a formatted Markdown answer string
        if the query is fee-related, otherwise returns None so the
        RAG pipeline can handle it.
        """
        if not self.fee_groups:
            return None

        lower = query.lower().strip()

        # Quick gate — only proceed if the query is about fees
        if not self._is_fee_query(lower):
            return None

        # Extract structured entities from the query
        program = self._extract_program(lower)
        semester = self._extract_semester(lower)
        year = self._extract_year(lower)
        shift = self._extract_shift(lower)
        wants_total = self._wants_total(lower)
        wants_all_semesters = self._wants_all_semesters(lower)

        # ── Case 1: Generic "fee structure" / "all fees" question ──
        if not program and not semester and not year:
            return self._format_overview()

        # ── Case 2: Program identified ─────────────────────────────
        if program:
            matches = self._find_groups_for_program(program)

            # If shift specified, narrow down
            if shift:
                filtered = [m for m in matches if m["shift"].lower() == shift]
                if filtered:
                    matches = filtered

            # Ambiguity — multiple shifts available, user didn't specify
            if len(matches) > 1 and not shift:
                return self._ask_shift_clarification(matches, program, semester, year, wants_total)

            if not matches:
                return None  # fall through to RAG

            group = matches[0]

            # Year-based program (LAD)
            if group.get("duration_type") == "yearly":
                if year:
                    return self._format_year_fee(group, year)
                return self._format_all_years(group)

            # Semester-based program
            if wants_total:
                return self._format_total_fee(group)
            if wants_all_semesters:
                return self._format_all_semesters(group)
            if semester:
                return self._format_semester_fee(group, semester)

            # Default: show full breakdown
            return self._format_all_semesters(group)

        # ── Case 3: Only semester, no program ──────────────────────
        if semester and not program:
            return self._format_semester_across_programs(semester, shift)

        return None

    # ──────────────────────────────────────────────────────────────
    # Detection helpers
    # ──────────────────────────────────────────────────────────────

    _FEE_KEYWORDS = [
        "fee", "fees", "fee structure", "tuition", "charges", "cost",
        "kitni", "kitna", "kharcha", "kharche", "paisay", "paisa",
        "feesan", "semester fee", "admission fee", "total fee",
        "how much", "price", "payment", "pay"
    ]

    def _is_fee_query(self, lower: str) -> bool:
        return any(kw in lower for kw in self._FEE_KEYWORDS)

    _SEMESTER_PATTERN = re.compile(
        r'(?:(\d)\s*(?:st|nd|rd|th)?\s*sem(?:ester)?)|(?:sem(?:ester)?\s*(\d))'
    )

    def _extract_semester(self, lower: str) -> Optional[str]:
        m = self._SEMESTER_PATTERN.search(lower)
        if m:
            return m.group(1) or m.group(2)
        # Natural language ordinals
        ordinals = {
            "first": "1", "second": "2", "third": "3", "fourth": "4",
            "fifth": "5", "sixth": "6", "seventh": "7", "eighth": "8",
            "pehla": "1", "doosra": "2", "teesra": "3", "chautha": "4",
        }
        for word, num in ordinals.items():
            if word in lower and ("sem" in lower or "semester" in lower):
                return num
        return None

    _YEAR_PATTERN = re.compile(
        r'(?:(\d)\s*(?:st|nd|rd|th)?\s*year)|(?:year\s*(\d))'
    )

    def _extract_year(self, lower: str) -> Optional[str]:
        m = self._YEAR_PATTERN.search(lower)
        if m:
            return m.group(1) or m.group(2)
        return None

    def _extract_shift(self, lower: str) -> Optional[str]:
        if "morning" in lower or "subah" in lower:
            return "morning"
        if "afternoon" in lower or "dopahar" in lower or "evening" in lower:
            return "afternoon"
        return None

    _DEPT_MAPPINGS = {
        "computing": "bs computer science",
        "computer science": "bs computer science",
        "cs": "bs computer science",
        "information technology": "bs information technology",
        "it": "bs information technology",
        "artificial intelligence": "bs artificial intelligence",
        "ai": "bs artificial intelligence",
        "data science": "bs data science",
        "business": "bba",
        "management": "bba",
        "bba": "bba",
        "chemistry": "bs chemistry",
        "physics": "bs physics",
        "math": "bs mathematics",
        "maths": "bs mathematics",
        "mathematics": "bs mathematics",
        "botany": "bs botany",
        "zoology": "bs zoology",
        "microbiology": "bs microbiology",
        "poultry": "bs poultry science",
        "environmental": "bs environmental sciences",
        "agriculture": "b.sc. (hons) agriculture",
        "agri": "b.sc. (hons) agriculture",
        "food science": "bs food science & technology",
        "biotech": "bs biotechnology",
        "biotechnology": "bs biotechnology",
        "public admin": "bs public administration",
        "public administration": "bs public administration",
        "english": "bs english",
        "economics": "bs economics",
        "psychology": "bs psychology",
        "sociology": "bs sociology",
        "education": "bs education",
        "sports": "bs sports science",
        "islamic": "bs islamic studies",
        "ir": "bs international relations",
        "international relations": "bs international relations",
        "urdu": "bs urdu",
        "livestock": "livestock assistant diploma (lad)",
        "lad": "livestock assistant diploma (lad)"
    }

    def _extract_program(self, lower: str) -> Optional[str]:
        """
        Return the best-matching alias string from our fee groups.
        Supports matching both program names and department names.
        """
        # 1. Check if the query mentions "department", "dept", "shoba", "shobah", "faculty"
        # and see if we can map the department name.
        is_dept_query = any(w in lower for w in ["department", "dept", "shoba", "shobah", "faculty"])
        if is_dept_query:
            # Sort keys by length descending to match longest first (e.g. "public administration" before "public")
            sorted_depts = sorted(self._DEPT_MAPPINGS.keys(), key=len, reverse=True)
            for dept_key in sorted_depts:
                pattern_dept = rf"\b{dept_key}\b"
                if re.search(pattern_dept, lower):
                    return self._DEPT_MAPPINGS[dept_key]

        # 2. Default: Match aliases list from the fee groups
        all_aliases = set()
        for g in self.fee_groups:
            for a in g.get("aliases", []):
                all_aliases.add(a.lower())
            for p in g.get("programs", []):
                all_aliases.add(p.lower())

        # Sort by length descending so "bs computer science" matches before "bs"
        sorted_aliases = sorted(all_aliases, key=len, reverse=True)
        for alias in sorted_aliases:
            if alias in lower:
                return alias
        
        # 3. Direct check of the department mapping keys as a fallback even if "department" is not explicitly in the query
        sorted_depts = sorted(self._DEPT_MAPPINGS.keys(), key=len, reverse=True)
        for dept_key in sorted_depts:
            if dept_key in lower:
                return self._DEPT_MAPPINGS[dept_key]

        return None

    def _wants_total(self, lower: str) -> bool:
        return any(w in lower for w in [
            "total fee", "total cost", "total charges", "complete fee",
            "poori fee", "kul fee", "overall fee", "4 year fee",
            "four year fee", "8 semester fee", "all semester fee"
        ])

    def _wants_all_semesters(self, lower: str) -> bool:
        return any(w in lower for w in [
            "all semester", "semester wise", "semesterwise", "each semester",
            "har semester", "breakdown", "detail", "complete breakdown",
            "fee structure"
        ])

    # ──────────────────────────────────────────────────────────────
    # Matching
    # ──────────────────────────────────────────────────────────────

    def _find_groups_for_program(self, alias: str) -> list:
        results = []
        alias_lower = alias.lower()
        for g in self.fee_groups:
            all_names = [a.lower() for a in g.get("aliases", [])] + \
                        [p.lower() for p in g.get("programs", [])]
            if alias_lower in all_names:
                results.append(g)
        return results

    # ──────────────────────────────────────────────────────────────
    # Formatters
    # ──────────────────────────────────────────────────────────────

    def _program_label(self, group: dict) -> str:
        return " / ".join(group["programs"])

    def _format_semester_fee(self, group: dict, semester: str) -> str:
        semesters = group.get("semesters", {})
        fee = semesters.get(semester)
        if fee is None:
            return (
                f"Semester {semester} does not exist for **{self._program_label(group)}** "
                f"({group['shift']} shift). Valid semesters are 1–{len(semesters)}."
            )
        label = self._program_label(group)
        note = self.fee_data["metadata"]["note"]
        return (
            f"### 📋 Fee for {label} — Semester {semester} ({group['shift']} Program)\n\n"
            f"| Detail | Amount |\n"
            f"|--------|--------|\n"
            f"| **Semester {semester} Fee** | **Rs. {fee:,}** |\n"
            f"| **Total (All Semesters)** | Rs. {group['total']:,} |\n\n"
            f"📅 **Session:** {self.fee_data['metadata']['session']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )

    def _format_all_semesters(self, group: dict) -> str:
        label = self._program_label(group)
        note = self.fee_data["metadata"]["note"]

        if group.get("duration_type") == "yearly":
            return self._format_all_years(group)

        semesters = group.get("semesters", {})
        rows = ""
        for sem in sorted(semesters.keys(), key=int):
            rows += f"| Semester {sem} | Rs. {semesters[sem]:,} |\n"
        rows += f"| **Total** | **Rs. {group['total']:,}** |\n"

        return (
            f"### 📋 Complete Fee Structure — {label} ({group['shift']} Program)\n\n"
            f"| Semester | Fee (PKR) |\n"
            f"|----------|-----------|\n"
            f"{rows}\n"
            f"📅 **Session:** {self.fee_data['metadata']['session']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )

    def _format_total_fee(self, group: dict) -> str:
        label = self._program_label(group)
        note = self.fee_data["metadata"]["note"]
        return (
            f"### 💰 Total Fee — {label} ({group['shift']} Program)\n\n"
            f"The total fee for all semesters is **Rs. {group['total']:,}**.\n\n"
            f"📅 **Session:** {self.fee_data['metadata']['session']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )

    def _format_year_fee(self, group: dict, year: str) -> str:
        years = group.get("years", {})
        fee = years.get(year)
        if fee is None:
            return f"Year {year} does not exist for **{self._program_label(group)}**."
        label = self._program_label(group)
        note = self.fee_data["metadata"]["note"]
        return (
            f"### 📋 Fee for {label} — Year {year} ({group['shift']} Program)\n\n"
            f"| Detail | Amount |\n"
            f"|--------|--------|\n"
            f"| **Year {year} Fee** | **Rs. {fee:,}** |\n"
            f"| **Total (All Years)** | Rs. {group['total']:,} |\n\n"
            f"📅 **Session:** {self.fee_data['metadata']['session']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )

    def _format_all_years(self, group: dict) -> str:
        label = self._program_label(group)
        note = self.fee_data["metadata"]["note"]
        years = group.get("years", {})
        rows = ""
        for yr in sorted(years.keys(), key=int):
            rows += f"| Year {yr} | Rs. {years[yr]:,} |\n"
        rows += f"| **Total** | **Rs. {group['total']:,}** |\n"
        return (
            f"### 📋 Complete Fee Structure — {label} ({group['shift']} Program)\n\n"
            f"| Year | Fee (PKR) |\n"
            f"|------|-----------|\n"
            f"{rows}\n"
            f"📅 **Session:** {self.fee_data['metadata']['session']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )

    def _format_overview(self) -> str:
        """Return a summary of all fee groups."""
        note = self.fee_data["metadata"]["note"]
        morning = [g for g in self.fee_groups if g["shift"] == "Morning"]
        afternoon = [g for g in self.fee_groups if g["shift"] == "Afternoon"]

        def _section(groups):
            rows = ""
            for g in groups:
                label = self._program_label(g)
                rows += f"| {label} | Rs. {g['total']:,} |\n"
            return rows

        return (
            f"### 🏫 University of Layyah — Fee Structure Overview (Session {self.fee_data['metadata']['session']})\n\n"
            f"#### ☀️ Morning Programs\n\n"
            f"| Program(s) | Total Fee (PKR) |\n"
            f"|------------|----------------|\n"
            f"{_section(morning)}\n"
            f"#### 🌤️ Afternoon Programs\n\n"
            f"| Program(s) | Total Fee (PKR) |\n"
            f"|------------|----------------|\n"
            f"{_section(afternoon)}\n"
            f"> ℹ️ *{note}*\n\n"
            f"💡 **Tip:** Ask me about a specific program to see the semester-wise breakdown! "
            f"For example: *\"What is the BSCS 6th semester fee?\"*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )

    def _ask_shift_clarification(self, matches, program, semester, year, wants_total) -> str:
        """
        When a program exists in both Morning and Afternoon shifts,
        ask the user which one they mean.
        """
        shifts_available = [m["shift"] for m in matches]
        totals = {m["shift"]: m["total"] for m in matches}

        program_label = self._program_label(matches[0])

        lines = (
            f"### ❓ Which shift do you mean?\n\n"
            f"**{program_label}** is offered in both shifts at University of Layyah:\n\n"
            f"| Shift | Total Fee |\n"
            f"|-------|-----------|\n"
        )
        for shift in shifts_available:
            lines += f"| {shift} | Rs. {totals[shift]:,} |\n"

        lines += (
            f"\nPlease specify **Morning** or **Afternoon** so I can give you the exact fee details.\n\n"
            f"*Example: \"BSCS 6th semester fee morning\"*"
        )
        return lines

    def _format_semester_across_programs(self, semester: str, shift: Optional[str]) -> str:
        """Show fees for a specific semester across all programs."""
        note = self.fee_data["metadata"]["note"]
        groups = self.fee_groups
        if shift:
            groups = [g for g in groups if g["shift"].lower() == shift]

        shift_label = f" ({shift.title()} Programs)" if shift else ""

        rows = ""
        for g in groups:
            if g.get("duration_type") == "yearly":
                continue  # skip yearly programs
            semesters = g.get("semesters", {})
            fee = semesters.get(semester)
            if fee is not None:
                label = self._program_label(g)
                rows += f"| {label} ({g['shift']}) | Rs. {fee:,} |\n"

        if not rows:
            return None

        return (
            f"### 📋 Semester {semester} Fees — All Programs{shift_label}\n\n"
            f"| Program(s) | Semester {semester} Fee (PKR) |\n"
            f"|------------|---------------------------|\n"
            f"{rows}\n"
            f"📅 **Session:** {self.fee_data['metadata']['session']}\n\n"
            f"> ℹ️ *{note}*\n\n"
            f"*Source: Official University of Layyah Fee Structure (ul.edu.pk)*"
        )


# Singleton
fee_lookup = FeeStructureLookup()
