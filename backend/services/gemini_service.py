try:
    import google.generativeai as genai
    _HAS_GENAI = True
except Exception:
    genai = None
    _HAS_GENAI = False
from config import GEMINI_API_KEY, MODEL_NAME
import json
import re
import asyncio
import logging

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        if not _HAS_GENAI:
            self.model = None
            logger.warning("google.generativeai package is not installed; Gemini disabled.")
            return

        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel(MODEL_NAME or 'gemini-2.5-flash')
            except Exception as e:
                self.model = None
                logger.warning(f"Failed to initialize Gemini model: {e}")
        else:
            self.model = None
            logger.warning("Gemini API key is not configured in config.py.")

    def _sanitize_text(self, text: str) -> str:
        if text is None:
            return ""
        try:
            return text.encode("utf-8", "surrogatepass").decode("utf-8", "replace")
        except Exception:
            return "".join(
                ch if not (0xD800 <= ord(ch) <= 0xDFFF) else "\uFFFD"
                for ch in text
            )

    async def generate_response(self, query: str, context_docs: list, history: list) -> str:
        """Generate a response using Gemini."""
        if not self.model:
            return "Error: Gemini API key is not configured. Please add it to the .env file."

        system_instruction = """You are the official AI Assistant for the University of Layyah.
Your goal is to provide accurate, helpful, and conversational answers to students, parents, and faculty.

CRITICAL INSTRUCTIONS:
1. SYNTHESIZE AND ANSWER DIRECTLY: Extract the exact answer from the context and respond concisely.
2. NEVER hallucinate or make up information. Only use the provided context.
3. CONFIDENCE-BASED ANSWER GENERATION:
   - If the answer is NOT found in the provided context, you MUST politely state EXACTLY: "I could not find verified information about [Topic] in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance."
4. Be highly professional, academic, and welcoming. 
5. IMPORTANT: Always format your answers beautifully using Markdown (bullet points, bold text). 
6. CRITICAL REQUIREMENT: To prove you are using official data, frequently cite the university explicitly.
7. MULTILINGUAL RESPONSE RULES: Respond ENTIRELY in the same language/script as the user's query.

CONTEXT:
{context}

CONVERSATION HISTORY:
{history}
"""

        is_greeting = len(query.split()) <= 3 and any(g in query.lower() for g in ["hi", "hello", "hey", "who are you", "what are you"])
        if not context_docs and not is_greeting:
             return "I could not find verified information in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website for further assistance."

        formatted_context = ""
        for i, doc in enumerate(context_docs):
            formatted_context += f"\n--- Source {i+1} ---\n{doc['content']}\n"

        formatted_history = ""
        for msg in history[-5:]:
            formatted_history += f"{msg['role'].capitalize()}: {msg['content']}\n"

        prompt = system_instruction.format(context=formatted_context, history=formatted_history) + f"\n\nUser Query: {query}"
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Wrap the synchronous genai call in a thread or just run it synchronously since we are mocking async
                response = await asyncio.to_thread(self.model.generate_content, prompt)
                
                answer = self._sanitize_text(response.text)
                if not answer or not answer.strip():
                    return "I'm sorry, I cannot provide an answer to that question due to safety or policy restrictions."
                return answer.strip()
                
            except Exception as e:
                logger.error(f"Gemini API Error (attempt {attempt+1}/{max_retries}): {e}")
                if "429" in str(e) or "Quota" in str(e):
                    if attempt < max_retries - 1:
                        await asyncio.sleep(5 * (2 ** attempt))
                        continue
                    raise e
                if attempt < max_retries - 1:
                    await asyncio.sleep(2)
                    continue
                raise e

    async def translate_response(self, query: str, original_response: str) -> str:
        """Translate a deterministic response into the language of the user's query."""
        if not self.model:
            return original_response
            
        prompt = f"""You are the official University of Layyah AI. 
The following is an official response in English:
---
{original_response}
---
The user asked: "{query}"

Task: Detect the exact language/script of the user's query (e.g., Roman Urdu, Urdu script, or English). 
Translate the official response into that EXACT SAME language. Keep all formatting, bullet points, and markdown exactly the same. Do not add any new information. Just translate it.
"""
        try:
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            val = self._sanitize_text(response.text)
            if val:
                return val.strip()
        except Exception as e:
            logger.error(f"Translation error: {e}")
            
        return original_response

    async def generate_suggestions(self, query: str, response: str) -> list[str]:
        """Generate follow-up suggestions based on the response."""
        if not self.model:
            return ["Admissions", "Programs", "Fee Structure"]
            
        prompt = f"""Given the user's query and the assistant's response, suggest 3 relevant follow-up questions the user might want to ask next.
Return ONLY a JSON array of 3 strings, nothing else.

Query: {query}
Response: {response}
"""
        try:
            res = await asyncio.to_thread(self.model.generate_content, prompt)
            text = res.text.strip()
            
            fence_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?\s*```', text, re.DOTALL)
            if fence_match:
                text = fence_match.group(1).strip()
            
            data = json.loads(text)
            if isinstance(data, dict):
                for k, v in data.items():
                    if isinstance(v, list):
                        data = v
                        break
            
            if isinstance(data, list) and len(data) > 0:
                return [str(s) for s in data[:3]]
        except Exception as e:
            logger.error(f"Suggestions generation error: {e}")
            
        return ["What are the admission requirements?", "Show me the fee structure", "List available programs"]

gemini_service = GeminiService()
