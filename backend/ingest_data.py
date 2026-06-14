import json
import os
import sys
import hashlib
import logging

# Ensure backend folder is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.vector_store import vector_store

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ingest_data")

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def get_hash_id(prefix: str, key: str) -> str:
    return hashlib.md5(f"{prefix}_{key}".encode("utf-8")).hexdigest()[:16]

def load_json_file(filename: str):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        logger.warning(f"File not found: {path}")
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def process_faqs() -> list[dict]:
    """Convert FAQs from university_knowledge.json to RAG chunks."""
    logger.info("Processing FAQs...")
    raw_faqs = load_json_file("university_knowledge.json") or []
    chunks = []
    
    for idx, faq in enumerate(raw_faqs):
        q = faq.get("question", "").strip()
        a = faq.get("answer", "").strip()
        cat = faq.get("category", "General").strip()
        
        if not q or not a:
            continue
            
        content = f"Category: {cat}\nQuestion: {q}\nAnswer: {a}"
        chunks.append({
            "id": f"faq_{get_hash_id('faq', q)}",
            "content": content,
            "title": "FAQ: " + q[:60],
            "category": cat,
            "url": "https://ul.edu.pk/faq",
            "summary": q,
            "source_type": "faq",
            "chunk_index": 0
        })
    logger.info(f"Processed {len(chunks)} FAQ chunks.")
    return chunks

def process_fee_structure() -> list[dict]:
    """Convert fee structure data to searchable text chunks."""
    logger.info("Processing Fee Structure...")
    data = load_json_file("fee_structure.json")
    if not data:
        return []
        
    metadata = data.get("metadata", {})
    session = metadata.get("session", "2025")
    note = metadata.get("note", "")
    
    chunks = []
    
    # 1. Individual fee group chunks
    for group in data.get("fee_groups", []):
        group_id = group.get("group_id", "")
        shift = group.get("shift", "Morning")
        programs = group.get("programs", [])
        total = group.get("total", 0)
        duration_type = group.get("duration_type", "semester")
        
        programs_str = ", ".join(programs)
        
        # Format semesters or years
        details_str = ""
        if duration_type == "yearly":
            years = group.get("years", {})
            for y, val in sorted(years.items(), key=lambda x: int(x[0])):
                details_str += f"- Year {y}: Rs. {val:,}\n"
        else:
            semesters = group.get("semesters", {})
            for s, val in sorted(semesters.items(), key=lambda x: int(x[0])):
                details_str += f"- Semester {s}: Rs. {val:,}\n"
                
        # Overall group text
        group_text = (
            f"Official University of Layyah Fee Structure (Session {session})\n"
            f"Programs: {programs_str}\n"
            f"Shift: {shift}\n"
            f"Duration Type: {duration_type.title()}\n"
            f"Fee Details:\n{details_str}"
            f"Total Fee (all duration): Rs. {total:,}\n"
            f"Note: {note}"
        )
        
        chunks.append({
            "id": f"fee_group_{group_id}",
            "content": group_text,
            "title": f"Fee Structure: {programs[0]} ({shift})",
            "category": "Fees",
            "url": "https://ul.edu.pk/fee-structure",
            "summary": f"Fee details for {programs_str} ({shift})",
            "source_type": "fee_structure",
            "chunk_index": 0
        })
        
        # 2. Individual semester/year helper chunks for precision matching
        if duration_type == "yearly":
            years = group.get("years", {})
            for y, val in years.items():
                for prog in programs:
                    sem_text = (
                        f"Department / Program: {prog}\n"
                        f"Shift: {shift}\n"
                        f"Year: {y}\n"
                        f"Fee: Rs. {val:,}\n"
                        f"Total Program Fee: Rs. {total:,}\n"
                        f"Note: {note} (Session {session})"
                    )
                    chunks.append({
                        "id": f"fee_item_{get_hash_id('fee', prog + '_' + shift + '_yr_' + y)}",
                        "content": sem_text,
                        "title": f"Year {y} Fee: {prog} ({shift})",
                        "category": "Fees",
                        "url": "https://ul.edu.pk/fee-structure",
                        "summary": f"Year {y} Fee for {prog} ({shift})",
                        "source_type": "fee_structure",
                        "chunk_index": int(y)
                    })
        else:
            semesters = group.get("semesters", {})
            for s, val in semesters.items():
                for prog in programs:
                    sem_text = (
                        f"Department / Program: {prog}\n"
                        f"Shift: {shift}\n"
                        f"Semester: {s}\n"
                        f"Fee: Rs. {val:,}\n"
                        f"Total Program Fee: Rs. {total:,}\n"
                        f"Note: {note} (Session {session})"
                    )
                    chunks.append({
                        "id": f"fee_item_{get_hash_id('fee', prog + '_' + shift + '_sem_' + s)}",
                        "content": sem_text,
                        "title": f"Semester {s} Fee: {prog} ({shift})",
                        "category": "Fees",
                        "url": "https://ul.edu.pk/fee-structure",
                        "summary": f"Semester {s} Fee for {prog} ({shift})",
                        "source_type": "fee_structure",
                        "chunk_index": int(s)
                    })
                    
    logger.info(f"Processed {len(chunks)} Fee Structure chunks.")
    return chunks

def process_scholarships() -> list[dict]:
    """Convert scholarships data to text chunks."""
    logger.info("Processing Scholarships...")
    data = load_json_file("scholarships_data.json")
    if not data:
        return []
        
    chunks = []
    
    # 1. Available Scholarships
    avail = data.get("available_scholarships", [])
    avail_text = "University of Layyah Available Scholarships & Financial Aid:\n"
    for s in avail:
        avail_text += f"- {s}\n"
    chunks.append({
        "id": "scholarships_list",
        "content": avail_text,
        "title": "Available Scholarships list",
        "category": "Scholarships",
        "url": "https://ul.edu.pk/scholarships",
        "summary": "List of scholarships at University of Layyah",
        "source_type": "scholarship",
        "chunk_index": 0
    })
    
    # 2. How to Apply
    steps = data.get("how_to_apply", [])
    apply_text = "Instructions on How to Apply for Scholarships at University of Layyah:\n"
    for step in steps:
        apply_text += f"- {step}\n"
    chunks.append({
        "id": "scholarships_apply",
        "content": apply_text,
        "title": "How to Apply for Scholarships",
        "category": "Scholarships",
        "url": "https://ul.edu.pk/scholarships",
        "summary": "Scholarships application process",
        "source_type": "scholarship",
        "chunk_index": 1
    })
    
    # 3. Contact Info
    contact = data.get("contact", {})
    contact_text = (
        f"University of Layyah Scholarships & Financial Aid Office Contact Info:\n"
        f"- Email: {contact.get('email', '')}\n"
        f"- Phone: {contact.get('phone', '')}\n"
        f"- Office Hours: {contact.get('office_hours', '')}"
    )
    chunks.append({
        "id": "scholarships_contact",
        "content": contact_text,
        "title": "Scholarship Office Contact Information",
        "category": "Scholarships",
        "url": "https://ul.edu.pk/scholarships",
        "summary": "Scholarships contact details",
        "source_type": "scholarship",
        "chunk_index": 2
    })
    
    logger.info(f"Processed {len(chunks)} Scholarship chunks.")
    return chunks

def process_programs_eligibility() -> list[dict]:
    """Convert programs data to text chunks."""
    logger.info("Processing Program Eligibilities...")
    data = load_json_file("programs_data.json")
    if not data:
        return []
        
    metadata = data.get("metadata", {})
    note = metadata.get("note", "")
    
    chunks = []
    
    for group in data.get("program_groups", []):
        group_id = group.get("group_id", "")
        category = group.get("category", "")
        programs = group.get("programs", [])
        eligibility = group.get("eligibility", "")
        
        programs_str = "\n".join([f"- {p}" for p in programs])
        
        text = (
            f"Program Category: {category}\n"
            f"Eligibility Criteria: {eligibility}\n"
            f"Programs Offered:\n{programs_str}\n"
            f"Note: {note}"
        )
        
        chunks.append({
            "id": f"program_group_{group_id}",
            "content": text,
            "title": f"Eligibility & Offered Programs: {category}",
            "category": "Admissions",
            "url": "https://ul.edu.pk/admissions",
            "summary": f"Eligibility criteria for {category}",
            "source_type": "admissions",
            "chunk_index": 0
        })
        
        # Add individual program eligibility helper chunks
        for prog in programs:
            individual_text = (
                f"Program: {prog}\n"
                f"Category: {category}\n"
                f"Eligibility Criteria:\n{eligibility}\n"
                f"Note: {note}"
            )
            chunks.append({
                "id": f"program_item_{get_hash_id('program', prog)}",
                "content": individual_text,
                "title": f"Eligibility for {prog}",
                "category": "Admissions",
                "url": "https://ul.edu.pk/admissions",
                "summary": f"Eligibility requirements for {prog}",
                "source_type": "admissions",
                "chunk_index": 0
            })
            
    logger.info(f"Processed {len(chunks)} Program Eligibility chunks.")
    return chunks

def process_faculty() -> list[dict]:
    """Convert faculty directories to text chunks."""
    logger.info("Processing Faculty Directory...")
    data = load_json_file("faculty_data.json")
    if not data:
        return []
        
    chunks = []
    
    for dept in data.get("departments", []):
        dept_id = dept.get("department_id", "")
        dept_name = dept.get("department_name", "")
        
        faculty_list = dept.get("faculty", [])
        
        # Individual faculty member chunks
        for f in faculty_list:
            name = f.get("name", "")
            designation = f.get("designation", "")
            qual = f.get("qualification", "")
            role = f.get("role", "")
            url = f.get("url", "")
            
            f_text = (
                f"Department: {dept_name}\n"
                f"Faculty Member: {name}\n"
                f"Designation: {designation}\n"
                f"Qualification: {qual}\n"
                f"Role: {role}\n"
                f"Profile URL: {url}"
            )
            
            chunks.append({
                "id": f"faculty_{get_hash_id('fac', dept_name + '_' + name)}",
                "content": f_text,
                "title": f"Faculty profile: {name} ({dept_name})",
                "category": "Faculty",
                "url": url or "https://ul.edu.pk",
                "summary": f"{name} - {designation} in {dept_name}",
                "source_type": "faculty",
                "chunk_index": 0
            })
            
    logger.info(f"Processed {len(chunks)} Faculty chunks.")
    return chunks

def load_crawled_content() -> list[dict]:
    """Load crawled website chunks from rag_chunks.json."""
    logger.info("Loading Crawled Website Content...")
    raw_chunks = load_json_file("rag_chunks.json")
    if not raw_chunks:
        # Fallback to root path if not found in data/
        root_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rag_chunks.json")
        if os.path.exists(root_path):
            with open(root_path, "r", encoding="utf-8") as f:
                raw_chunks = json.load(f)
                
    if not raw_chunks:
        logger.warning("No crawled website content (rag_chunks.json) found.")
        return []
        
    chunks = []
    for c in raw_chunks:
        # standardise keys
        chunks.append({
            "id": c.get("id") or get_hash_id("crawl", c.get("url", "") + c.get("content", "")[:30]),
            "content": c.get("content", "").strip(),
            "title": c.get("title", "University of Layyah Page"),
            "category": c.get("category", "General"),
            "url": c.get("url", "https://ul.edu.pk"),
            "summary": c.get("summary", c.get("content", "")[:150]),
            "source_type": "crawled_web",
            "chunk_index": c.get("chunk_index", 0)
        })
        
    logger.info(f"Loaded {len(chunks)} crawled chunks.")
    return chunks

def main():
    logger.info("Initializing vector database re-indexing with OpenAI Embeddings...")
    
    # 1. Clear database
    vector_store.clear_collection()
    logger.info("ChromaDB collection cleared.")
    
    # 2. Gather all chunks
    all_chunks = []
    all_chunks.extend(process_faqs())
    all_chunks.extend(process_fee_structure())
    all_chunks.extend(process_scholarships())
    all_chunks.extend(process_programs_eligibility())
    all_chunks.extend(process_faculty())
    all_chunks.extend(load_crawled_content())
    
    logger.info(f"Total chunks gathered: {len(all_chunks)}. Starting batch indexing...")
    
    # 3. Index in batches
    indexed = vector_store.add_documents_batch(all_chunks, batch_size=40)
    logger.info(f"Successfully indexed {indexed} chunks in ChromaDB!")

if __name__ == "__main__":
    main()
