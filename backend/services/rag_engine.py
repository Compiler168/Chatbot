from services.vector_store import vector_store
from services.gemini_service import gemini_service
from models.schemas import ChatResponse, Source
from sqlalchemy.orm import Session
from models.db_models import Message
import json
import re

class RAGEngine:
    def _needs_translation(self, query: str) -> bool:
        lower_q = query.lower()
        urdu_keywords = {'hai', 'kya', 'kitni', 'kitna', 'kaise', 'kab', 'kon', 'haan', 'nahi', 'mein', 'mera', 'meri', 'kahan', 'kiya', 'kis', 'kitne'}
        if set(lower_q.split()).intersection(urdu_keywords):
            return True
        for char in query:
            if '\u0600' <= char <= '\u06FF':
                return True
        return False

    async def process_query(self, query: str, session_id: str, db: Session) -> ChatResponse:
        # 1. Get history and context from DB
        db_messages = db.query(Message).filter(Message.conversation_id == session_id).order_by(Message.created_at.asc()).all()
        history = [{"role": m.role, "content": m.content} for m in db_messages[:-1]]
        
        needs_trans = self._needs_translation(query)

        # 2. Layer 0: Fee Structure Lookup
        from services.fee_lookup import fee_lookup
        fee_answer = fee_lookup.lookup(query)
        if fee_answer:
            if needs_trans:
                fee_answer = await gemini_service.translate_response(query, fee_answer)
            return ChatResponse(
                response=fee_answer,
                sources=[Source(title="University of Layyah", url="https://ul.edu.pk", category="fee_structure")],
                suggestions=["Show me the complete fee structure", "What is the BSCS fee for morning?", "What is the total fee for BBA?"],
                session_id=session_id
            )

        # 3. Layer 0.5: Program & Eligibility Lookup
        from services.program_lookup import program_lookup
        program_answer = program_lookup.lookup(query)
        if program_answer:
            if needs_trans:
                program_answer = await gemini_service.translate_response(query, program_answer)
            return ChatResponse(
                response=program_answer,
                sources=[Source(title="University of Layyah", url="https://ul.edu.pk", category="program_eligibility")],
                suggestions=["What is the fee for this program?", "How do I apply?", "What programs are offered?"],
                session_id=session_id
            )

        # 4. Layer 0.6: Faculty Lookup
        from services.faculty_lookup import faculty_lookup
        faculty_answer = faculty_lookup.lookup(query)
        if faculty_answer:
            if needs_trans:
                faculty_answer = await gemini_service.translate_response(query, faculty_answer)
            return ChatResponse(
                response=faculty_answer,
                sources=[Source(title="University of Layyah", url="https://ul.edu.pk", category="faculty_directory")],
                suggestions=["What programs does this department offer?", "Contact the department", "List all programs"],
                session_id=session_id
            )

        # 5. Layer 0.7: Scholarship Lookup
        from services.scholarship_lookup import scholarship_lookup
        scholarship_answer = scholarship_lookup.lookup(query)
        if scholarship_answer:
            if needs_trans:
                scholarship_answer = await gemini_service.translate_response(query, scholarship_answer)
            return ChatResponse(
                response=scholarship_answer,
                sources=[Source(title="University of Layyah", url="https://ul.edu.pk", category="scholarships_financial_aid")],
                suggestions=["How to apply for scholarships?", "Contact scholarship office", "List available scholarships"],
                session_id=session_id
            )

        # 6. Layer 1: Quick-Answer Matching (Intent)
        from services.intent_matcher import intent_matcher
        intent_match = intent_matcher.match_intent(query)
        if intent_match:
            response_text = intent_match['expected_answer']
            if needs_trans:
                response_text = await gemini_service.translate_response(query, response_text)
            return ChatResponse(
                response=response_text,
                sources=[Source(title="University of Layyah", url="https://ul.edu.pk", category="university_info")],
                suggestions=["Tell me more", "How do I apply?", "Contact information"],
                session_id=session_id
            )

        # 7. Layer 2: Semantic RAG + LLM (handles all other queries)
        #    Knowledge base content is embedded in the vector store and gets
        #    retrieved + synthesized naturally by the OpenAI LLM.
        expanded_query = query
        lower_query = query.lower()
        if len(query.split()) <= 3 or any(w in lower_query for w in ['it', 'its', 'they', 'them', 'that', 'this']):
            if history:
                last_topic = history[-1]['content']
                expanded_query = f"{query} (Context: {last_topic})"
                
        # Retrieve relevant documents
        try:
            docs = vector_store.search(expanded_query, n_results=6)
        except Exception as e:
            print(f"Error searching vector store: {e}")
            docs = []
        
        # Generate response via LLM
        try:
            response_text = await gemini_service.generate_response(query, docs, history)
        except Exception as e:
            print(f"Gemini API failed. Activating local fallback search. Error: {e}")
            response_text = await self._generate_local_fallback(query, docs, needs_trans)
        
        # Extract sources — use neutral titles, never expose internal labels
        sources = []
        seen_urls = set()
        for doc in docs:
            url = doc.get('url', 'https://ul.edu.pk')
            if url not in seen_urls:
                sources.append(Source(
                    title="University of Layyah",
                    url=url,
                    category=doc.get('category', 'university_info')
                ))
                seen_urls.add(url)
                
        # Generate suggestions (use static fallback if LLM fails)
        try:
            suggestions = await gemini_service.generate_suggestions(query, response_text)
        except Exception:
            suggestions = ["What programs are offered?", "Show me the fee structure", "How do I apply?"]
        
        return ChatResponse(
            response=response_text,
            sources=sources,
            suggestions=suggestions,
            session_id=session_id
        )

    async def _generate_local_fallback(self, query: str, docs: list, needs_trans: bool) -> str:
        """Generates a meaningful local answer using retrieved context when LLM fails."""
        # 1. Check if we have retrieved documents
        if docs:
            best_doc = docs[0]
            title = best_doc.get("title", "University Records")
            content = best_doc.get("content", "")
            
            fallback_answer = (
                f"### 📋 Information: {title}\n\n"
                f"{content}\n\n"
                f"*Note: Retrieved directly from University of Layyah official records.*"
            )
            
            if needs_trans:
                try:
                    fallback_answer = await gemini_service.translate_response(query, fallback_answer)
                except Exception:
                    pass
            return fallback_answer
            
        # 2. Check FAQ matching as fallback
        from services.intent_matcher import intent_matcher
        best_match = self._fallback_knowledge_search(query, intent_matcher.knowledge)
        if best_match:
            faq_answer = best_match['expected_answer']
            if needs_trans:
                try:
                    faq_answer = await gemini_service.translate_response(query, faq_answer)
                except Exception:
                    pass
            return faq_answer
            
        # 3. Last resort general message (helpful, contains references, never generic "try again later")
        last_resort = (
            "I could not find verified information in the official University of Layyah knowledge base. "
            "Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance."
        )
        if needs_trans:
            try:
                last_resort = await gemini_service.translate_response(query, last_resort)
            except Exception:
                pass
        return last_resort
    
    def _fallback_knowledge_search(self, query: str, knowledge: list) -> dict | None:
        """Last-resort search through knowledge base when LLM is unavailable."""
        if not knowledge:
            return None
        import re
        import difflib
        
        normalized = re.sub(r'[^\w\s]', ' ', query.lower()).strip()
        normalized = re.sub(r'\s+', ' ', normalized)
        
        # Try fuzzy match against knowledge entries
        kb_queries = [re.sub(r'[^\w\s]', ' ', item['user_query'].lower()).strip() for item in knowledge]
        matches = difflib.get_close_matches(normalized, kb_queries, n=1, cutoff=0.70)
        
        if matches:
            for item in knowledge:
                if re.sub(r'[^\w\s]', ' ', item['user_query'].lower()).strip() == matches[0]:
                    return item
        
        # Try keyword overlap
        query_words = set(normalized.split())
        query_words = {w for w in query_words if len(w) > 2}
        best_score = 0
        best_item = None
        for item in knowledge:
            item_words = set(re.sub(r'[^\w\s]', ' ', item['user_query'].lower()).split())
            item_words = {w for w in item_words if len(w) > 2}
            overlap = len(query_words & item_words)
            union = len(query_words | item_words)
            if union > 0:
                score = overlap / union
                if score > best_score and score >= 0.5:
                    best_score = score
                    best_item = item
        
        return best_item

rag_engine = RAGEngine()
