import json
import os
import difflib
import re

class IntentMatcher:
    def __init__(self):
        self.intents = []        # From intent_dataset.json
        self.knowledge = []      # From university_knowledge.json (the Q&A knowledge base)
        self._all_entries = []   # Combined list for matching
        self._keyword_index = {}
        
    def load_data(self):
        """Load both intent dataset and university knowledge base."""
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        
        # Load intent dataset
        intent_path = os.path.join(data_dir, 'intent_dataset.json')
        if os.path.exists(intent_path):
            with open(intent_path, 'r', encoding='utf-8') as f:
                self.intents = json.load(f)
        
        # Load university knowledge base (Q&A pairs)
        kb_path = os.path.join(data_dir, 'university_knowledge.json')
        if os.path.exists(kb_path):
            with open(kb_path, 'r', encoding='utf-8') as f:
                raw = json.load(f)
                # Convert Q&A format to intent format
                for item in raw:
                    self.knowledge.append({
                        'user_query': item.get('question', ''),
                        'expected_answer': item.get('answer', ''),
                        'intent': item.get('category', 'general'),
                        'source': 'knowledge_base'
                    })
        
        # Combine both sources into a single search list
        # Intent dataset entries take priority (listed first)
        self._all_entries = list(self.intents) + list(self.knowledge)
        
        # Build keyword index
        self._build_keyword_index()
        print(f"IntentMatcher: {len(self.intents)} intents + {len(self.knowledge)} knowledge entries = {len(self._all_entries)} total")
                
    def _build_keyword_index(self):
        """Build a reverse index from important keywords to entry indices."""
        self._keyword_index = {}
        for idx, item in enumerate(self._all_entries):
            query_text = item.get('user_query', '')
            words = set(re.findall(r'[a-zA-Z\u0600-\u06FF]+', query_text.lower()))
            for word in words:
                if len(word) > 2:
                    if word not in self._keyword_index:
                        self._keyword_index[word] = []
                    self._keyword_index[word].append(idx)
    
    def _normalize(self, text: str) -> str:
        """Normalize query for better matching."""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s\u0600-\u06FF]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def match_intent(self, query: str) -> dict | None:
        """Multi-strategy matching against all entries."""
        if not self._all_entries:
            return None
            
        normalized_query = self._normalize(query)
        
        # 1. Exact match (normalized)
        for item in self._all_entries:
            if normalized_query == self._normalize(item['user_query']):
                return item
        
        # 2. Containment match — if user query contains an intent or vice versa
        best_containment = None
        best_containment_len = 0
        for item in self._all_entries:
            norm_intent = self._normalize(item['user_query'])
            if len(norm_intent) < 5:
                continue
            if norm_intent in normalized_query or normalized_query in norm_intent:
                if len(norm_intent) > best_containment_len:
                    best_containment = item
                    best_containment_len = len(norm_intent)
        if best_containment and best_containment_len >= 5:
            return best_containment
                
        # 3. Keyword overlap scoring (Jaccard similarity)
        query_words = set(re.findall(r'[a-zA-Z\u0600-\u06FF]+', normalized_query))
        query_words = {w for w in query_words if len(w) > 2}
        
        if query_words:
            candidate_scores = {}
            for word in query_words:
                for idx in self._keyword_index.get(word, []):
                    candidate_scores[idx] = candidate_scores.get(idx, 0) + 1
            
            if candidate_scores:
                scored = []
                for idx, overlap_count in candidate_scores.items():
                    intent_text = self._normalize(self._all_entries[idx]['user_query'])
                    intent_words = set(re.findall(r'[a-zA-Z\u0600-\u06FF]+', intent_text))
                    intent_words = {w for w in intent_words if len(w) > 2}
                    union = len(query_words | intent_words)
                    if union > 0:
                        jaccard = overlap_count / union
                        scored.append((jaccard, idx))
                
                scored.sort(reverse=True)
                if scored and scored[0][0] >= 0.55:
                    return self._all_entries[scored[0][1]]
        
        # 4. Fuzzy match with lower cutoff for better recall
        all_queries = [self._normalize(item['user_query']) for item in self._all_entries]
        matches = difflib.get_close_matches(normalized_query, all_queries, n=1, cutoff=0.75)
        
        if matches:
            matched_query = matches[0]
            for item in self._all_entries:
                if self._normalize(item['user_query']) == matched_query:
                    return item
                    
        return None

intent_matcher = IntentMatcher()
