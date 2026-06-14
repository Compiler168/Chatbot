import asyncio
import os
import sys
import traceback
from unittest.mock import patch

# Ensure backend folder is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine
from models import db_models
from services.rag_engine import rag_engine
from services.gemini_service import gemini_service
from services.vector_store import vector_store
from services.intent_matcher import intent_matcher
from services.fee_lookup import fee_lookup
from services.program_lookup import program_lookup
from services.faculty_lookup import faculty_lookup
from services.scholarship_lookup import scholarship_lookup

# Initialize DB tables
db_models.Base.metadata.create_all(bind=engine)

# Load data systems
intent_matcher.load_data()
fee_lookup.load_data()
program_lookup.load_data()
faculty_lookup.load_data()
scholarship_lookup.load_data()

results = []

def record_test(name, category, success, error_msg=""):
    results.append({
        "name": name,
        "category": category,
        "status": "✅ PASS" if success else "❌ FAIL",
        "error": error_msg
    })
    print(f"{'PASS' if success else 'FAIL'}: [{category}] {name}")

async def run_single_test(query, name, category, expected_keywords, not_expected_keywords=[]):
    try:
        db = SessionLocal()
        response = await rag_engine.process_query(query, f"test_session_{name.replace(' ', '_')}", db)
        db.close()
        
        response_lower = response.response.lower()
        
        for kw in expected_keywords:
            assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
            
        for nkw in not_expected_keywords:
            assert nkw.lower() not in response_lower, f"Found unexpected keyword: '{nkw}'. Response: {response.response}"
            
        record_test(name, category, True)
    except Exception as e:
        err_str = f"{str(e)}\n{traceback.format_exc()}"
        err_str = err_str.encode('utf-8', 'replace').decode('utf-8')
        record_test(name, category, False, err_str)

async def run_tests_async():
    print("\n" + "="*50)
    print("STARTING 50+ COMPREHENSIVE VERIFICATION TESTS")
    print("="*50)

    tests = [
        # 1. General Info & VC
        ("What is the full name of UL?", "General", "Full Name", ["University of Layyah"]),
        ("Where is the university located?", "General", "Location", ["Layyah", "Punjab", "Pakistan"]),
        ("Who is the Vice Chancellor?", "General", "VC Name", ["Zubair", "Bakar", "Vice Chancellor"]),
        ("What is the official website?", "General", "Website", ["ul.edu.pk"]),
        ("What is the university's tagline?", "General", "Tagline", ["Innovation", "Growth", "Excellence"]),
        
        # 2. Faculties & Departments
        ("How many faculties does UL have?", "Faculties", "Faculty Count", ["5"]),
        ("Name the faculties available.", "Faculties", "Faculty List", ["Computing", "Veterinary", "Agricultural", "Management"]),
        ("How many departments are there?", "Faculties", "Department Count", ["21"]),
        ("Who is the dean of computing and engineering?", "Faculties", "Dean Computing", ["Amjad"]),
        ("Tell me about the Faculty of Veterinary and Animal Sciences.", "Faculties", "Veterinary Faculty", ["Veterinary", "Animal", "Science"]),
        
        # 3. Programs & Admission
        ("How many programs does UL offer?", "Programs", "Program Count", ["54"]),
        ("What is the eligibility for BSCS?", "Programs", "BSCS Eligibility", ["50%", "Matric", "Intermediate"]),
        ("Can I apply for BBA?", "Programs", "BBA Info", ["BBA"]),
        ("What is the eligibility for Livestock Assistant Diploma?", "Programs", "LAD Eligibility", ["matric", "science"]),
        ("Are there any evening programs?", "Programs", "Evening Programs", ["afternoon", "evening", "program"]),
        
        # 4. Fee Structure (Specific details)
        ("What is the fee for the computer science department in the 3rd semester morning?", "Fees", "CS Morning 3rd", ["42,090"]),
        ("What is the fee for the computer science department in the 3rd semester afternoon?", "Fees", "CS Afternoon 3rd", ["51,770"]),
        ("What is the total fee for English?", "Fees", "English Total Fee", ["279,083"]),
        ("What is the first semester fee for BBA?", "Fees", "BBA 1st Sem", ["fee", "BBA"]),
        ("Show me the fee structure for Botany.", "Fees", "Botany Fee", ["Botany", "fee"]),
        ("What is the fee for BS Zoology afternoon 5th semester?", "Fees", "Zoology Afternoon 5th", ["fee", "Zoology", "afternoon"]),
        ("How much is the admission fee for mathematics?", "Fees", "Math Admission Fee", ["fee", "math"]),
        ("What is the fee for DVM?", "Fees", "DVM Fee", ["fee", "DVM"]),
        ("What is the fee for Information Technology 2nd semester?", "Fees", "IT 2nd Sem", ["fee", "information technology"]),
        ("Are there any hidden charges in the fee?", "Fees", "Fee Details", ["fee"]),
        
        # 5. Scholarships & Financial Aid
        ("Do you offer scholarships?", "Scholarships", "Scholarships Available", ["scholarship"]),
        ("How can I apply for a scholarship?", "Scholarships", "Scholarship Application", ["apply", "portal", "office"]),
        ("What is the HEC Need Based Scholarship?", "Scholarships", "HEC Need Based", ["HEC"]),
        ("Is there any merit scholarship?", "Scholarships", "Merit Scholarship", ["merit", "scholarship"]),
        ("Who is eligible for PEEF scholarship?", "Scholarships", "PEEF Eligibility", ["PEEF"]),
        
        # 6. Contact & Personnel
        ("Who is the Registrar of UL?", "Contact", "Registrar", ["Azhar"]),
        ("What is the email address of UL?", "Contact", "Email", ["info@ul.edu.pk"]),
        ("What is the phone number of the university?", "Contact", "Phone Number", ["920606920247"]),
        ("Who is the Treasurer?", "Contact", "Treasurer", ["Shoaib"]),
        ("Who is the Director ORIC?", "Contact", "Director ORIC", ["Zeshan", "Khokhar"]),
        
        # 7. Campus, Facilities, & General
        ("Is UL a public or private university?", "General", "Public/Private", ["public"]),
        ("How many students are enrolled?", "General", "Student Count", ["5462", "students"]),
        ("Does the university have a hostel?", "Facilities", "Hostel", ["hostel"]),
        ("Is there transport available for students?", "Facilities", "Transport", ["transport", "bus"]),
        ("Where is the library?", "Facilities", "Library", ["library"]),
        ("How do I access the LMS portal?", "Facilities", "LMS Access", ["LMS", "portal"]),
        ("When do exams start?", "General", "Exams", ["exam", "academic calendar"]),
        ("When will the merit list be displayed?", "General", "Merit List", ["merit list", "display"]),
        ("How to check my result?", "General", "Result", ["result", "portal", "examination"]),
        ("What are the timings of the university?", "General", "Timings", ["timing", "morning", "afternoon"]),
        
        # 8. Multilingual (Roman Urdu)
        ("University ki location kya hai?", "Multilingual", "Roman Location", ["Layyah", "Punjab"]),
        ("BSCS ki total fee kitni hai?", "Multilingual", "Roman BSCS Fee", ["fee"]),
        ("Kya yahan hostel ki facility hai?", "Multilingual", "Roman Hostel", ["hostel", "facility"]),
        ("Admission kab open honge?", "Multilingual", "Roman Admission", ["admission"]),
        ("VC ka naam kya hai?", "Multilingual", "Roman VC Name", ["Zubair", "Bakar", "Vice Chancellor"]),
        
        # 9. Multilingual (Urdu Script)
        ("یونیورسٹی آف لیہ کے وائس چانسلر کون ہیں؟", "Multilingual", "Urdu VC", ["زبیر", "Zubair", "Bakar"]),
        ("کمپیوٹر سائنس کی فیس کتنی ہے؟", "Multilingual", "Urdu CS Fee", ["fee", "42090", "42,090"]),
        ("کیا یونیورسٹی میں سکالرشپ ملتی ہے؟", "Multilingual", "Urdu Scholarship", ["scholarship"]),
        ("یونیورسٹی میں کتنے ڈیپارٹمنٹ ہیں؟", "Multilingual", "Urdu Departments", ["21", "departments"]),
        ("یونیورسٹی کا فون نمبر کیا ہے؟", "Multilingual", "Urdu Phone", ["920606920247", "نمبر"])
    ]

    for q, cat, name, expected in tests:
        await run_single_test(q, name, cat, expected)
        await asyncio.sleep(5)  # Respect Gemini free-tier rate limits (15 RPM)

    # 10. Test API Failure Fallback
    print("Testing API Fallback...")
    try:
        async def mock_fail(*args, **kwargs):
            raise Exception("Gemini API Quota Exceeded (Mocked)")
            
        with patch.object(gemini_service, 'generate_response', side_effect=mock_fail):
            db = SessionLocal()
            query = "What is the eligibility for Livestock Assistant Diploma?"
            response = await rag_engine.process_query(query, "test_session_fallback", db)
            db.close()
            
            assert response is not None, "Response was None"
            assert "unable to connect" not in response.response.lower(), "Returned generic connection error"
            assert any(w in response.response.lower() for w in ["matric", "diploma", "livestock", "eligibility", "science"]), f"Expected fallback text containing LAD details. Response was: {response.response}"
            record_test("API Failure Fallback Engine", "System", True)
    except Exception as e:
        err_str = f"{str(e)}\n{traceback.format_exc()}"
        err_str = err_str.encode('utf-8', 'replace').decode('utf-8')
        record_test("API Failure Fallback Engine", "System", False, err_str)

    # Compile the Markdown report
    status_overall = "SUCCESS" if all(t["status"] == "✅ PASS" for t in results) else "FAILURE"
    
    report_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "test_report.md")
    print(f"\nGenerating verification test report at {report_path}...")
    
    report_content = f"""# Comprehensive 50+ Test Verification Report - University of Layyah AI Chatbot

## Test Execution Summary

- **Status**: {status_overall}
- **Tests Run**: {len(results)}
- **Passed**: {sum(1 for t in results if t["status"] == "✅ PASS")}
- **Failed**: {sum(1 for t in results if t["status"] == "❌ FAIL")}

## Individual Test Case Results

"""
    for test in results:
        report_content += f"### {test['status']} - [{test['category']}] {test['name']}\n"
        if test['error']:
            report_content += f"**Error Details:**\n```python\n{test['error']}\n```\n"
        report_content += "\n---\n"
        
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"Report generated successfully. Status: {status_overall}")
    
    # Return exit code
    sys.exit(0 if status_overall == "SUCCESS" else 1)

if __name__ == "__main__":
    asyncio.run(run_tests_async())
