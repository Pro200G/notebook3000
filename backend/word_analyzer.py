import re
from collections import defaultdict, Counter
from datetime import datetime
from typing import List, Dict, Tuple
import json
from config import MIN_WORD_LENGTH

class WordAnalyzer:

    def __init__(self, db_manager=None):
        self.db_manager = db_manager
        self.context_window = 3
        self.word_pairs = defaultdict(int)
        self.user_patterns = {}
    
    def analyze_text_complexity(self, text: str) -> Dict:

        if not text:
            return {
                'readability_score': 0,
                'vocabulary_diversity': 0,
                'avg_word_length': 0,
                'sentence_count': 0
            }
        
        words = self._extract_words(text)
        sentences = self._split_sentences(text)
        
        unique_words = set(words)
        
        word_count = len(words)
        sentence_count = len(sentences)
        avg_word_length = sum(len(w) for w in words) / max(word_count, 1)
        
        readability_score = 0
        if sentence_count > 0 and word_count > 0:

            avg_words_per_sentence = word_count / sentence_count
            readability_score = max(0, 100 - avg_words_per_sentence * 2)
        
        vocabulary_diversity = len(unique_words) / max(word_count, 1)
        
        return {
            'readability_score': round(readability_score, 2),
            'vocabulary_diversity': round(vocabulary_diversity, 3),
            'avg_word_length': round(avg_word_length, 2),
            'sentence_count': sentence_count,
            'unique_words': len(unique_words),
            'total_words': word_count
        }
    
    def analyze_writing_patterns(self, text: str, user_id: str = "default") -> Dict:

        words = self._extract_words(text)
        
        if not words:
            return {}
        
        sequences = self._find_frequent_sequences(words, min_length=2, max_length=4)
        
        sentence_starts, sentence_ends = self._analyze_sentence_boundaries(text)
        
        if user_id not in self.user_patterns:
            self.user_patterns[user_id] = {
                'frequent_sequences': Counter(),
                'sentence_starts': Counter(),
                'sentence_ends': Counter(),
                'word_frequency': Counter(),
                'last_analyzed': datetime.now()
            }
        
        user_data = self.user_patterns[user_id]
        for seq in sequences:
            user_data['frequent_sequences'][seq] += 1
        
        for word in sentence_starts:
            user_data['sentence_starts'][word] += 1
        
        for word in sentence_ends:
            user_data['sentence_ends'][word] += 1
        
        for word in words:
            user_data['word_frequency'][word] += 1
        
        user_data['last_analyzed'] = datetime.now()
        
        return {
            'frequent_sequences': dict(sequences.most_common(5)),
            'sentence_starts': dict(sentence_starts.most_common(3)),
            'sentence_ends': dict(sentence_ends.most_common(3)),
            'total_patterns': len(sequences)
        }
    
    def analyze_word_context(self, word: str, text: str) -> List[Tuple[str, int]]:

        words = self._extract_words(text)
        word = word.lower()
        
        context_words = Counter()
        
        for i, w in enumerate(words):
            if w.lower() == word:

                for j in range(max(0, i - self.context_window), i):
                    context_words[words[j]] += 1

                for j in range(i + 1, min(len(words), i + self.context_window + 1)):
                    context_words[words[j]] += 1
        
        return context_words.most_common(10)
    
    def get_personalized_suggestions(self, user_id: str, current_word: str) -> List[str]:

        if user_id not in self.user_patterns:
            return []
        
        user_data = self.user_patterns[user_id]
        suggestions = []
        
        for seq, freq in user_data['frequent_sequences'].items():
            if current_word in seq:
                for word in seq:
                    if word != current_word and word.startswith(current_word):
                        suggestions.append((word, freq * 2))
        
        for word, freq in user_data['word_frequency'].items():
            if word.startswith(current_word) and word != current_word:
                suggestions.append((word, freq))
        
        if len(current_word) <= 2:
            for word, freq in user_data['sentence_starts'].items():
                if word.startswith(current_word):
                    suggestions.append((word, freq))
        
        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [word for word, weight in suggestions[:10]]
    
    def get_writing_insights(self, user_id: str = "default") -> Dict:

        if user_id not in self.user_patterns:
            return {}
        
        user_data = self.user_patterns[user_id]
        
        top_words = user_data['word_frequency'].most_common(10)
        
        top_phrases = user_data['frequent_sequences'].most_common(5)
        
        favorite_starts = user_data['sentence_starts'].most_common(3)
        
        days_since_analysis = (datetime.now() - user_data['last_analyzed']).days
        
        return {
            'top_words': [word for word, freq in top_words],
            'top_phrases': [' '.join(seq) for seq, freq in top_phrases],
            'favorite_sentence_starts': [word for word, freq in favorite_starts],
            'total_unique_words': len(user_data['word_frequency']),
            'days_since_last_analysis': days_since_analysis,
            'writing_style': self._classify_writing_style(user_data)
        }
    
    def save_user_patterns(self, filepath: str = "user_patterns.json"):
        try:
            serializable = {}
            for user_id, data in self.user_patterns.items():
                serializable[user_id] = {
                    'frequent_sequences': dict(data['frequent_sequences']),
                    'sentence_starts': dict(data['sentence_starts']),
                    'sentence_ends': dict(data['sentence_ends']),
                    'word_frequency': dict(data['word_frequency']),
                    'last_analyzed': data['last_analyzed'].isoformat()
                }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(serializable, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения паттернов: {e}")
            return False
    
    def load_user_patterns(self, filepath: str = "user_patterns.json"):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for user_id, user_data in data.items():
                self.user_patterns[user_id] = {
                    'frequent_sequences': Counter(user_data['frequent_sequences']),
                    'sentence_starts': Counter(user_data['sentence_starts']),
                    'sentence_ends': Counter(user_data['sentence_ends']),
                    'word_frequency': Counter(user_data['word_frequency']),
                    'last_analyzed': datetime.fromisoformat(user_data['last_analyzed'])
                }
            return True
        except FileNotFoundError:
            print(f"Файл {filepath} не найден, начнем с чистого листа")
            return False
        except Exception as e:
            print(f"Ошибка загрузки паттернов: {e}")
            return False
    
    def _extract_words(self, text: str) -> List[str]:
        words = re.findall(r'\b[a-zA-Zа-яА-ЯёЁ]+\b', text.lower())
        return [word for word in words if len(word) >= MIN_WORD_LENGTH]
    
    def _split_sentences(self, text: str) -> List[str]:
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _find_frequent_sequences(self, words: List[str], min_length: int = 2, max_length: int = 4) -> Counter:
        sequences = Counter()
        
        for i in range(len(words) - min_length + 1):
            for length in range(min_length, min(max_length + 1, len(words) - i + 1)):
                seq = tuple(words[i:i+length])
                sequences[seq] += 1
        
        return Counter({seq: count for seq, count in sequences.items() if count > 1})
    
    def _analyze_sentence_boundaries(self, text: str) -> Tuple[Counter, Counter]:
        sentences = self._split_sentences(text)
        starts = Counter()
        ends = Counter()
        
        for sentence in sentences:
            words = self._extract_words(sentence)
            if words:
                starts[words[0]] += 1
                ends[words[-1]] += 1
        
        return starts, ends
    
    def _classify_writing_style(self, user_data: Dict) -> str:
        word_freq = user_data['word_frequency']
        
        if not word_freq:
            return "Неизвестно"

        diversity = len(word_freq) / sum(word_freq.values())
        
        avg_len = sum(len(word) for word in word_freq.keys()) / len(word_freq)
        
        if diversity > 0.5 and avg_len > 5:
            return "Богатый, развернутый"
        elif diversity > 0.3:
            return "Сбалансированный"
        else:
            return "Прямой, лаконичный"