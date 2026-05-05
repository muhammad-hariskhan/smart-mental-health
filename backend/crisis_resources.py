import json
import os

class CrisisResources:
    def __init__(self, data_path='data/crisis_resources.json'):
        self.data_path = data_path
        self.resources = self.load_resources()
    
    def load_resources(self):
        try:
            with open(self.data_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                "immediate_crisis": [
                    {
                        "name": "988 Suicide & Crisis Lifeline",
                        "phone": "988",
                        "description": "24/7 free and confidential support"
                    }
                ],
                "resources": []
            }
    
    def check_crisis_keywords(self, text):
        crisis_keywords = [
            'suicide', 'kill myself', 'end my life', 'want to die', 
            'hurt myself', 'self harm', 'can\'t go on', 'no reason to live',
            'emergency', 'crisis', 'immediate help'
        ]
        
        text_lower = text.lower()
        detected = [keyword for keyword in crisis_keywords if keyword in text_lower]
        
        return len(detected) > 0, detected
    
    def get_immediate_resources(self):
        return self.resources.get('immediate_crisis', [])
    
    def get_general_resources(self):
        return self.resources.get('resources', [])
    
    def get_international_resources(self, country=None):
        if country:
            for res in self.resources.get('international', []):
                if res.get('country', '').lower() == country.lower():
                    return [res]
        return self.resources.get('international', [])
    
    def get_all_resources(self):
        all_resources = []
        all_resources.extend(self.get_immediate_resources())
        all_resources.extend(self.get_general_resources())
        all_resources.extend(self.get_international_resources())
        return all_resources
