import re
from collections import Counter
from config import MIN_WORD_LENGTH

class TextProcessor:
    
    @staticmethod
    def extract_words(text):
        if not text:
            return []
        
        words = re.findall(r'\b[a-zA-Zа-яА-ЯёЁ]+\b', text.lower())
        return [word for word in words if len(word) >= MIN_WORD_LENGTH]
    
    @staticmethod
    def get_word_frequency(text):
        words = TextProcessor.extract_words(text)
        return Counter(words)
    
    @staticmethod
    def get_current_word(text, cursor_position):
        try:
            if not text:
                return ""
            
            lines = text.split('\n')
            line_index = cursor_position['line'] - 1
            char_index = cursor_position['char'] - 1
            
            if line_index < 0 or line_index >= len(lines):
                return ""
            
            current_line = lines[line_index]
            
            if char_index < 0:
                char_index = 0
            elif char_index > len(current_line):
                char_index = len(current_line)
            
            if char_index == len(current_line) or not current_line[char_index].isalnum():
                return ""
            
            start = char_index
            while start > 0 and current_line[start-1].isalnum():
                start -= 1
            
            end = char_index
            while end < len(current_line) and current_line[end].isalnum():
                end += 1
            
            current_word = current_line[start:end]
            return current_word.lower()
            
        except Exception as e:
            print(f"Ошибка получения текущего слова: {e}")
            return ""
    
    @staticmethod
    def get_text_stats(text):
        if not text:
            return {
                'characters': 0,
                'words': 0,
                'most_common': []
            }
        
        words = TextProcessor.extract_words(text)
        char_count = len(text)
        word_count = len(words)
        
        if words:
            freq = Counter(words)
            most_common = freq.most_common(3)
        else:
            most_common = []
        
        return {
            'characters': char_count,
            'words': word_count,
            'most_common': most_common
        }