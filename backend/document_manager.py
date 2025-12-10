from datetime import datetime
from backend.database import DatabaseManager

class DocumentManager:
    def __init__(self, db_manager=None):
        self.db_manager = db_manager or DatabaseManager()
        self.current_document = {
            'title': '',
            'content': '',
            'modified': False
        }
    
    def create_new(self, title=None):
        if not title:
            title = f"Документ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        self.current_document = {
            'title': title,
            'content': '',
            'modified': False
        }
        return self.current_document
    
    def save(self, title=None, content=None):
        if title:
            self.current_document['title'] = title
        if content is not None:
            self.current_document['content'] = content
        
        success = self.db_manager.save_document(
            self.current_document['title'],
            self.current_document['content']
        )
        
        if success:
            self.current_document['modified'] = False
        
        return success
    
    def load(self, title):
        content = self.db_manager.load_document(title)
        if content is not None:
            self.current_document = {
                'title': title,
                'content': content,
                'modified': False
            }
        return self.current_document
    
    def list_documents(self):
        return self.db_manager.get_all_documents()
    
    def get_current(self):
        return self.current_document
    
    def set_content(self, content):
        self.current_document['content'] = content
        self.current_document['modified'] = True
    
    def get_content(self):
        return self.current_document['content']
    
    def get_title(self):
        return self.current_document['title']
    
    def set_title(self, title):
        self.current_document['title'] = title
        self.current_document['modified'] = True
    
    def is_modified(self):
        return self.current_document['modified']