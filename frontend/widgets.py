import tkinter as tk
from tkinter import ttk, scrolledtext
from config import FONT_FAMILY, FONT_SIZE

class SmartTextArea(scrolledtext.ScrolledText):
    
    def __init__(self, master, on_text_change=None, on_key_press=None, **kwargs):
        font = kwargs.pop('font', (FONT_FAMILY, FONT_SIZE))
        super().__init__(master, font=font, wrap=tk.WORD, **kwargs)
        
        self.on_text_change = on_text_change
        self.on_key_press = on_key_press
        
        self.bind('<KeyRelease>', self._on_key_release)
        self.bind('<KeyPress>', self._on_key_press)
    
    def _on_key_release(self, event):
        if self.on_text_change:
            self.on_text_change(event)
    
    def _on_key_press(self, event):
        if self.on_key_press:
            self.on_key_press(event)
    
    def get_cursor_position(self):
        cursor_pos = self.index(tk.INSERT)
        line, char = map(int, cursor_pos.split('.'))
        return {'line': line, 'char': char}

class SuggestionBar(ttk.Frame):
    
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.suggestions = []
        self.current_index = 0
        
        self.label = ttk.Label(
            self, 
            text="Подсказки: (Tab - выбрать, стрелки - переключение)",
            font=(FONT_FAMILY, FONT_SIZE - 1)
        )
        self.label.pack(fill=tk.X, padx=5, pady=2)
        
        self.suggestion_frame = ttk.Frame(self)
        self.suggestion_frame.pack(fill=tk.X, padx=5, pady=2)
        
        self.suggestion_labels = []
    
    def update_suggestions(self, suggestions):
        for label in self.suggestion_labels:
            label.destroy()
        self.suggestion_labels = []
        
        self.suggestions = suggestions
        self.current_index = 0
        
        if suggestions:
            for i, suggestion in enumerate(suggestions):
                label = ttk.Label(
                    self.suggestion_frame,
                    text=f"{i+1}. {suggestion}",
                    relief=tk.RAISED,
                    padding=(5, 2)
                )
                label.pack(side=tk.LEFT, padx=2)
                self.suggestion_labels.append(label)
            
            self.highlight_suggestion(0)
    
    def highlight_suggestion(self, index):
        for i, label in enumerate(self.suggestion_labels):
            if i == index:
                label.configure(background='lightblue')
            else:
                label.configure(background='SystemButtonFace')
    
    def get_current_suggestion(self):
        if self.suggestions and 0 <= self.current_index < len(self.suggestions):
            return self.suggestions[self.current_index]
        return None
    
    def next_suggestion(self):
        if self.suggestions:
            self.current_index = (self.current_index + 1) % len(self.suggestions)
            self.highlight_suggestion(self.current_index)
    
    def prev_suggestion(self):
        if self.suggestions:
            self.current_index = (self.current_index - 1) % len(self.suggestions)
            self.highlight_suggestion(self.current_index)
    
    def clear(self):
        for label in self.suggestion_labels:
            label.destroy()
        self.suggestion_labels = []
        self.suggestions = []
        self.current_index = 0