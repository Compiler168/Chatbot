# 🎓 University of Layyah AI Assistant

<div align="center">

### 🤖 Intelligent Campus Companion

**A production-grade, AI-powered university assistant built on a Hybrid 5-Layer RAG architecture. It delivers accurate, contextual, and multilingual answers about admissions, programs, fee structures, faculty, scholarships, and student services — powered by Google Gemini AI and ChromaDB vector embeddings.**

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)
[![Gemini](https://img.shields.io/badge/Google_Gemini-AI_Powered-purple.svg)](https://ai.google.dev)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Search-orange.svg)](https://www.trychroma.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## ✨ Key Features

### 🧠 Hybrid 5-Layer RAG Architecture
The engine intelligently routes every query through **five deterministic + semantic layers**, ensuring both speed and accuracy:

| Layer | Module | Purpose |
|-------|--------|---------|
| **0** | `fee_lookup` | Instant, structured fee structure responses |
| **0.5** | `program_lookup` | Deterministic program & eligibility answers |
| **0.6** | `faculty_lookup` | Department-wise faculty directory responses |
| **0.7** | `scholarship_lookup` | Structured scholarship & financial aid info |
| **1** | `intent_matcher` | Fast factual Q&A via fuzzy intent matching |
| **2** | `rag_engine + gemini` | Deep semantic search + Gemini LLM generation |

- **Deep Web & PDF Crawler** — Scrapes 100+ university pages and parses PDFs to build a rich knowledge base.
- **Local AI Vectorization** — Uses ChromaDB with `all-MiniLM-L6-v2` embeddings for lightning-fast semantic search without consuming API quotas.
- **Source Citations** — Every response includes verifiable source links from the official university website.
- **Smart Fallback System** — If the Gemini API is temporarily unavailable, the chatbot gracefully falls back to local keyword matching and never shows error messages to users.

### 🌍 Multilingual Support
| Language | Example |
|----------|---------|
| 🇬🇧 **English** | "What is the fee for BSCS?" |
| 🇵🇰 **Roman Urdu** | "BSCS ki fee kitni hai?" |
| 🇵🇰 **Urdu Script** | "بی ایس سی ایس کی فیس کتنی ہے؟" |

The AI automatically detects the user's language and responds entirely in the same language — no mixing unless the user mixes.

### 🎙️ Voice Interaction
- **Speech-to-Text** — Ask questions by speaking
- **Text-to-Speech** — Hear answers read aloud
- **Multi-language Voice** — English and Urdu voice support

### 🎨 Premium UI/UX
- **Glassmorphism Design** — Modern, premium visual style
- **Dark/Light Mode** — Full theme support with smooth transitions
- **Mobile Responsive** — Perfect experience on any device
- **Micro-animations** — Smooth, polished interactions
- **Quick Action Cards** — One-click access to common queries
- **Smart Suggestions** — AI-generated follow-up questions after every response

### 🔐 Enterprise-Grade Authentication
- **Secure Credentials** — JWT-based authentication with PBKDF2 password hashing
- **Split Pane Auth UI** — Premium, mathematically-centered authentication flow
- **Unified Auth Views** — Seamless Login, Sign Up, and Forgot Password switching
- **Interactive Security** — Live password strength meters and rich validation alerts

---

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────────────────────┐
│   Frontend  │───▶│   FastAPI    │───▶│        5-Layer Engine           │
│ HTML/CSS/JS │◀───│   Backend    │◀───│ Fee ➔ Prog ➔ Fac ➔ Schol ➔     │
└─────────────┘    └──────────────┘    │      Intent ➔ RAG + Gemini     │
                                       └───────────────┬─────────────────┘
                                                       │
                               ┌───────────────────────┼───────────────────────┐
                               ▼                       ▼                       ▼
                        ┌────────────┐          ┌────────────┐          ┌────────────┐
                        │  ChromaDB  │          │  Structured│          │   Gemini   │
                        │   Vector   │          │  Knowledge │          │   Cloud    │
                        │   Store    │          │  Base (JSON)│         │ Generation │
                        └────────────┘          └────────────┘          └────────────┘
```

**Query Flow:**
1. User sends a message via the frontend chat interface.
2. FastAPI routes it to the `rag_engine.process_query()` method.
3. The engine checks deterministic layers first (Fee → Program → Faculty → Scholarship).
4. If no match, it tries fuzzy intent matching for common questions.
5. As a final fallback, it performs semantic vector search + Gemini LLM generation.
6. The response is returned with source citations and follow-up suggestions.

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+**
- A **Google Gemini API key** → [Get one free](https://aistudio.google.com/apikey)

### Installation

```bash
# 1. Clone & enter the project
git clone <repository-url>
cd chatbot

# 2. Configure environment
copy .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 3. Create virtual environment
cd backend
python -m venv venv

# 4. Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 5. Install dependencies
pip install -r requirements.txt

# 6. Start the server
python main.py

# 7. Open in browser
# Backend API: http://localhost:8000
# Frontend:    Open frontend/index.html in your browser
```

That's it! The AI Assistant is ready to use. 🎉

---

## 📁 Project Structure

```
chatbot/
├── README.md                           # Project documentation
├── .env                                # Environment variables (not committed)
├── .env.example                        # Environment template
│
├── frontend/                           # Premium UI
│   ├── index.html                      # Main chat application
│   ├── login.html                      # Authentication flow (Login/Signup)
│   ├── shared.html                     # Shared UI components
│   ├── Logo.png                        # University logo
│   ├── css/
│   │   └── styles.css                  # Complete design system
│   └── js/
│       ├── app.js                      # Application core & API handling
│       ├── chat.js                     # Chat interface logic
│       ├── voice.js                    # Speech-to-Text / Text-to-Speech
│       ├── theme.js                    # Dark/Light theme management
│       ├── auth.js                     # Authentication client logic
│       └── suggestions.js             # Smart follow-up suggestions
│
└── backend/                            # FastAPI server
    ├── main.py                         # Application entry point & lifespan
    ├── config.py                       # Configuration & environment loading
    ├── database.py                     # SQLAlchemy database setup
    ├── requirements.txt                # Python dependencies
    ├── run_crawler.py                  # Deep web scraper trigger
    ├── convert_faq_to_rag.py           # Knowledge base → vector store injector
    ├── test_bot.py                     # 50+ comprehensive test suite
    │
    ├── routers/                        # API route handlers
    │   ├── auth.py                     # Authentication endpoints
    │   ├── chat.py                     # Chat API endpoint
    │   ├── admin.py                    # Admin API
    │   ├── search.py                   # Search API
    │   ├── conversations.py            # Conversation history API
    │   └── share.py                    # Shared conversation API
    │
    ├── services/                       # Core business logic
    │   ├── rag_engine.py               # 5-Layer hybrid RAG pipeline
    │   ├── vector_store.py             # ChromaDB vector store management
    │   ├── gemini_service.py           # Google Gemini API integration
    │   ├── intent_matcher.py           # Fuzzy intent recognition
    │   ├── fee_lookup.py               # Deterministic fee structure lookup
    │   ├── program_lookup.py           # Deterministic program & eligibility lookup
    │   ├── faculty_lookup.py           # Deterministic faculty directory lookup
    │   ├── scholarship_lookup.py       # Deterministic scholarships lookup
    │   ├── auth_service.py             # JWT & PBKDF2 authentication
    │   ├── context_manager.py          # Conversation memory management
    │   ├── crawler.py                  # Deep web crawler engine
    │   ├── chunker.py                  # Document chunking logic
    │   └── pdf_parser.py              # PDF text extraction
    │
    ├── data/                           # Structured knowledge bases
    │   ├── rag_chunks.json             # Scraped & chunked web content
    │   ├── university_knowledge.json   # University knowledge base (Q&A pairs)
    │   ├── intent_dataset.json         # Intent recognition training data
    │   ├── fee_structure.json          # Fee structure by department/semester
    │   ├── programs_data.json          # Programs & eligibility criteria
    │   ├── faculty_data.json           # Faculty directory by department
    │   ├── scholarships_data.json      # Scholarships & financial aid info
    │   └── knowledge_base.json         # Raw crawled knowledge base
    │
    └── models/                         # Data models
        ├── schemas.py                  # Pydantic response schemas
        └── db_models.py               # SQLAlchemy ORM models
```

---

## 🔧 Configuration

All configuration is managed via the `.env` file in the project root.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `GEMINI_API_KEY` | Google Gemini API key ([Get one free](https://aistudio.google.com/apikey)) | — | ✅ Yes |
| `GEMINI_MODEL_NAME` | Gemini model to use for generation | `gemini-flash-latest` | No |
| `CHROMA_DB_PATH` | ChromaDB storage path | `./chroma_db` | No |
| `HOST` | Server host | `0.0.0.0` | No |
| `PORT` | Server port | `8000` | No |
| `CHUNK_SIZE` | Target tokens per document chunk | `600` | No |
| `CHUNK_OVERLAP` | Overlap tokens between chunks | `100` | No |
| `SEARCH_RESULTS_COUNT` | Number of vector search results to retrieve | `8` | No |
| `RELEVANCE_THRESHOLD` | ChromaDB L2 distance threshold | `1.5` | No |

### Example `.env` file:
```env
GEMINI_API_KEY=AIzaSy...your-key-here
GEMINI_MODEL_NAME=gemini-flash-latest
CHROMA_DB_PATH=./chroma_db
HOST=0.0.0.0
PORT=8000
```

---

## 🤝 API Reference

### Chat
```http
POST /api/chat
Content-Type: application/json
Authorization: Bearer <jwt_token>

{
  "message": "What programs does UL offer?",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "response": "The University of Layyah offers 54 programs across 5 faculties...",
  "sources": [
    {"title": "University of Layyah", "url": "https://ul.edu.pk", "category": "programs"}
  ],
  "suggestions": [
    "What is the eligibility for BSCS?",
    "Show me the fee structure",
    "List available scholarships"
  ]
}
```

### Authentication
```http
POST /api/auth/register     # Create a new account
POST /api/auth/login        # Login and receive JWT token
```

### Search
```http
GET /api/search?q=computer+science
```

### Health Check
```http
GET /api/health
```

---

## 🏫 Data Coverage

The knowledge base covers all major aspects of the University of Layyah:

| Category | Coverage |
|----------|----------|
| 🎓 **Admissions** | Process, eligibility, documents, timeline |
| 📚 **Programs** | All 54 BS, MSc, Diploma programs with eligibility criteria |
| 💰 **Fee Structure** | Semester-wise fees by department, shift (Morning/Afternoon), and type |
| 👨‍🏫 **Faculty** | Department-wise faculty directory with profiles |
| 🏢 **Departments** | All 21 departments under 5 faculties |
| 🎯 **Scholarships** | Merit, Need-based, HEC, PEEF, Ehsaas, and more |
| 🏥 **Facilities** | Library, Medical, Transport, Hostel, LMS Portal |
| 📅 **Events** | University events and announcements |
| 📞 **Contact** | All office contacts, emails, and phone numbers |
| 🧑‍💼 **Leadership** | Vice Chancellor, Registrar, Treasurer, Director ORIC |

---

## 🧪 Testing

The project includes a comprehensive 50+ question test suite covering all categories:

```bash
cd backend
python test_bot.py
```

This generates a detailed `test_report.md` with pass/fail status for each question across:
- General university information
- Faculties & departments
- Programs & admissions
- Fee structure (specific semester/department lookups)
- Scholarships & financial aid
- Contact information
- Campus facilities
- Multilingual queries (English, Roman Urdu, Urdu Script)
- API failure fallback handling

---

## 🔒 Security

- ✅ API keys stored in environment variables (never in code)
- ✅ `.env` file excluded from version control via `.gitignore`
- ✅ CORS configured for production deployment
- ✅ Input sanitization on all API endpoints
- ✅ Rate limiting on API calls with automatic retry logic
- ✅ No direct database exposure
- ✅ PBKDF2 password hashing with JWT token authentication
- ✅ Graceful API failure handling (no error messages exposed to users)

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.10+, FastAPI, Uvicorn |
| **AI/LLM** | Google Gemini (gemini-flash-latest) |
| **Vector DB** | ChromaDB with all-MiniLM-L6-v2 embeddings |
| **Database** | SQLite via SQLAlchemy ORM |
| **Frontend** | HTML5, CSS3 (Glassmorphism), Vanilla JavaScript |
| **Auth** | JWT + PBKDF2 password hashing |
| **Crawler** | BeautifulSoup4 + aiohttp |

---

## 📝 License

This project is built for the **University of Layyah**.

---

<div align="center">

**Built with ❤️ for the University of Layyah**

*Powered by Google Gemini AI, ChromaDB, and FastAPI*

</div>
