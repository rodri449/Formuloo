import re

class EmailChecker:
    
    def __init__(self):
        # Liste des domaines d'emails jetables
        self.disposable_domains = [
            '10minutemail.com',
            'guerrillamail.com',
            'mailinator.com',
            'tempmail.org',
            'yopmail.com',
        ]
    
    def is_disposable(self, email):
        """Vérifie si l'email est jetable"""
        if not email or '@' not in email:
            return False
            
        domain = email.split('@')[1].lower()
        return domain in self.disposable_domains