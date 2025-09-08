import re

class PhoneChecker:
    
    def __init__(self):
        # Préfixes valides pour le Cameroun (+237)
        self.valid_prefixes = [
            '+237',
            '237',
        ]
        
        # Pattern pour format téléphone camerounais
        self.phone_pattern = re.compile(r'^\+?237[2-9]\d{8}$')
    
    def is_valid_format(self, phone):
        """Vérifie le format du numéro"""
        if not phone:
            return False
        
        # Nettoyer le numéro
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        
        return bool(self.phone_pattern.match(cleaned))
    
    def is_valid_prefix(self, phone):
        """Vérifie si le préfixe est valide"""
        if not phone:
            return False
            
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        
        for prefix in self.valid_prefixes:
            if cleaned.startswith(prefix):
                return True
        return False