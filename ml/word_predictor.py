from config import MAX_SUGGESTIONS, WORD_FREQUENCY_THRESHOLD, MIN_WORD_LENGTH
from ml.text_processor import TextProcessor

class WordPredictor:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.current_suggestions = []
        self.suggestion_index = 0
    
    def get_suggestions(self, current_word, context=""):
        if not current_word or len(current_word) < MIN_WORD_LENGTH:
            return []
        
        current_word = current_word.lower()
        
        word_stats = self.db_manager.get_word_stats()
        
        suggestions = []
        for word, frequency in word_stats:
            if (word.startswith(current_word) and 
                len(word) > len(current_word) and
                frequency >= WORD_FREQUENCY_THRESHOLD):
                suggestions.append((word, frequency))
        
        suggestions.sort(key=lambda x: x[1], reverse=True)
        
        self.current_suggestions = [word for word, freq in suggestions[:MAX_SUGGESTIONS]]
        self.suggestion_index = 0
        
        return self.current_suggestions
    
    def get_next_suggestion(self):
        if not self.current_suggestions:
            return None
        
        suggestion = self.current_suggestions[self.suggestion_index]
        self.suggestion_index = (self.suggestion_index + 1) % len(self.current_suggestions)
        return suggestion
    
    def get_current_suggestion(self):
        if not self.current_suggestions:
            return None
        return self.current_suggestions[self.suggestion_index]
    
    def reset_suggestions(self):
        self.current_suggestions = []
        self.suggestion_index = 0
    
    def learn_from_text(self, text):
        words = TextProcessor.extract_words(text)
        for word in words:
            self.db_manager.update_word_stats(word)
    
    def get_top_predictions(self, limit=5):
        return self.db_manager.get_top_words(limit)