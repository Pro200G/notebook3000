import tkinter as tk
from tkinter import ttk, messagebox
from frontend.widgets import SmartTextArea, SuggestionBar
from backend.document_manager import DocumentManager
from ml.word_predictor import WordPredictor
from ml.text_processor import TextProcessor
from config import WINDOW_TITLE, WINDOW_SIZE, FONT_FAMILY, FONT_SIZE
from datetime import datetime

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        
        self.document_manager = DocumentManager()
        self.word_predictor = WordPredictor(self.document_manager.db_manager)
        self.text_processor = TextProcessor()
        
        self.create_widgets()
        
        self.load_last_document()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):

        self.create_toolbar()
        
        self.create_suggestion_bar()
        
        self.create_text_area()
        
        self.create_stats_bar()
    
    def create_toolbar(self):

        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Новый", command=self.new_document).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Сохранить", command=self.save_document).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Загрузить", command=self.load_document_dialog).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(toolbar, text="Название:").pack(side=tk.LEFT, padx=(20, 2))
        self.title_entry = ttk.Entry(toolbar, width=30)
        self.title_entry.pack(side=tk.LEFT, padx=2)
        self.title_entry.bind('<Return>', lambda e: self.save_document())
    
    def create_suggestion_bar(self):
        self.suggestion_bar = SuggestionBar(self.root)
        self.suggestion_bar.pack(fill=tk.X, padx=5, pady=2)
    
    def create_text_area(self):
        text_frame = ttk.Frame(self.root)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.text_area = SmartTextArea(
            text_frame,
            on_text_change=self.on_text_change,
            on_key_press=self.on_key_press
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)
    
    def create_stats_bar(self):
        stats_frame = ttk.LabelFrame(self.root, text="Статистика")
        stats_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.stats_label = ttk.Label(stats_frame, text="Слов: 0 | Частые: ")
        self.stats_label.pack(pady=2)
        
        ttk.Button(
            stats_frame, 
            text="Очистить статистику слов", 
            command=self.clear_word_stats
        ).pack(pady=2)
    
    def on_text_change(self, event):
        if event.keysym in ['Shift_L', 'Shift_R', 'Control_L', 'Control_R', 
                           'Alt_L', 'Alt_R', 'Tab', 'Return', 'Up', 'Down', 
                           'Left', 'Right', 'Escape']:
            return
        
        text = self.text_area.get("1.0", "end-1c")
        
        self.update_stats(text)
        
        cursor_pos = self.text_area.get_cursor_position()
        current_word = self.text_processor.get_current_word(text, cursor_pos)
        
        if current_word and len(current_word) >= 2:
            suggestions = self.word_predictor.get_suggestions(current_word)
            self.suggestion_bar.update_suggestions(suggestions)
        else:
            self.suggestion_bar.clear()
        
        if self.document_manager.get_content() != text:
            self.document_manager.set_content(text)
    
    def on_key_press(self, event):
        if event.keysym == 'Tab':
            suggestion = self.suggestion_bar.get_current_suggestion()
            if suggestion:
                self.apply_suggestion(suggestion)
                return "break"
        elif event.keysym == 'Right':
            self.suggestion_bar.next_suggestion()
        elif event.keysym == 'Left':
            self.suggestion_bar.prev_suggestion()
        elif event.keysym == 'space':
            text = self.text_area.get("1.0", "end-1c")
            cursor_pos = self.text_area.get_cursor_position()
            current_word = self.text_processor.get_current_word(text, cursor_pos)
            
            if current_word and len(current_word) >= 2:
                self.document_manager.db_manager.update_word_stats(current_word)
    
    def apply_suggestion(self, suggestion):
        text = self.text_area.get("1.0", "end-1c")
        cursor_pos = self.text_area.get_cursor_position()
        
        current_word = self.text_processor.get_current_word(text, cursor_pos)
        
        if current_word:
            lines = text.split('\n')
            line_index = cursor_pos['line'] - 1
            char_index = cursor_pos['char'] - 1
            
            if 0 <= line_index < len(lines):
                current_line = lines[line_index]
                
                start = char_index
                while start > 0 and current_line[start-1].isalnum():
                    start -= 1
                
                pos_in_text = 0
                for i in range(line_index):
                    pos_in_text += len(lines[i]) + 1
                pos_in_text += start
                
                self.text_area.delete(
                    f"1.0+{pos_in_text}c", 
                    f"1.0+{pos_in_text+len(current_word)}c"
                )
                self.text_area.insert(f"1.0+{pos_in_text}c", suggestion)
                
                self.document_manager.db_manager.update_word_stats(suggestion)
                
                self.suggestion_bar.clear()
    
    def update_stats(self, text=None):
        if text is None:
            text = self.text_area.get("1.0", "end-1c")
        
        stats = self.text_processor.get_text_stats(text)
        
        top_words = self.word_predictor.get_top_predictions(5)
        top_words_str = ", ".join([f"{word}({freq})" for word, freq in top_words])
        
        common_in_text = ", ".join([f"{word}({count})" for word, count in stats['most_common']])
        
        self.stats_label.config(
            text=f"Символов: {stats['characters']} | Слов: {stats['words']} | "
                 f"Частые в тексте: {common_in_text} | Общие частые: {top_words_str}"
        )
    
    def new_document(self):
        if self.document_manager.is_modified():
            if not messagebox.askyesno(
                "Новый документ", 
                "Документ изменен. Сохранить перед созданием нового?"
            ):
                return
        
        title = f"Документ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        self.document_manager.create_new(title)
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title)
        self.text_area.delete("1.0", tk.END)
        self.update_stats("")
        self.suggestion_bar.clear()
    
    def save_document(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Внимание", "Введите название документа")
            return
        
        content = self.text_area.get("1.0", "end-1c")
        success = self.document_manager.save(title, content)
        
        if success:
            messagebox.showinfo("Успех", f"Документ '{title}' сохранен!")
            self.word_predictor.learn_from_text(content)
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить документ")
    
    def load_document_dialog(self):
        documents = self.document_manager.list_documents()
        
        if not documents:
            messagebox.showinfo("Информация", "Нет сохраненных документов")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Выберите документ")
        dialog.geometry("400x300")
        
        listbox = tk.Listbox(dialog, font=(FONT_FAMILY, FONT_SIZE))
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for title, updated_at in documents:
            listbox.insert(tk.END, f"{title} ({updated_at[:10]})")
        
        def on_select():
            selection = listbox.curselection()
            if selection:
                selected = listbox.get(selection[0])
                title = selected.split(' (')[0]
                self.load_document(title)
                dialog.destroy()
        
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(btn_frame, text="Загрузить", command=on_select).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def load_document(self, title):
        document = self.document_manager.load(title)
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, document['title'])
        self.text_area.delete("1.0", tk.END)
        self.text_area.insert("1.0", document['content'])
        self.update_stats(document['content'])
        self.suggestion_bar.clear()
    
    def load_last_document(self):
        documents = self.document_manager.list_documents()
        if documents:
            title = documents[0][0]  # Первый документ - последний измененный
            self.load_document(title)
    
    def clear_word_stats(self):
        if messagebox.askyesno(
            "Подтверждение", 
            "Очистить всю статистику слов? Это действие нельзя отменить."
        ):
            success = self.document_manager.db_manager.clear_word_stats()
            if success:
                messagebox.showinfo("Успех", "Статистика слов очищена")
                self.word_predictor = WordPredictor(self.document_manager.db_manager)
                self.update_stats()
            else:
                messagebox.showerror("Ошибка", "Не удалось очистить статистику")
    
    def on_closing(self):
        if self.document_manager.is_modified():
            if messagebox.askyesno(
                "Сохранение", 
                "Документ изменен. Сохранить перед выходом?"
            ):
                self.save_document()
        
        self.document_manager.db_manager.close()
        
        self.root.destroy()