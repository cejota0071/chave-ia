"""
Normalização de texto para processamento NLP
"""
import re
import unicodedata
from typing import Optional


def normalize_text(text: str, remove_stopwords: bool = False) -> str:
    """
    Normaliza texto para processamento.
    
    Args:
        text: Texto para normalizar
        remove_stopwords: Se True, remove stopwords comuns
    
    Returns:
        Texto normalizado
    """
    if not text:
        return ""
    
    # 1. Converter para minúsculas
    text = text.lower()
    
    # 2. Remover acentos (normalização Unicode NFKD)
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    
    # 3. Remover caracteres especiais, manter letras, números e espaços
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    
    # 4. Remover espaços múltiplos
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 5. Opcional: remover stopwords
    if remove_stopwords:
        stopwords = {
            'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas',
            'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na',
            'nos', 'nas', 'por', 'para', 'com', 'sem', 'sob',
            'sobre', 'entre', 'que', 'e', 'ou', 'mas', 'se',
            'como', 'porque', 'pois', 'então', 'assim', 'logo'
        }
        words = text.split()
        words = [w for w in words if w not in stopwords]
        text = ' '.join(words)
    
    return text


def extract_entities(text: str) -> dict:
    """
    Extrai entidades simples do texto (para fins de demonstração).
    
    Returns:
        Dicionário com entidades extraídas
    """
    entities = {
        'establishments': [],
        'locations': [],
        'products': []
    }
    
    # Padrões simples (para demonstração)
    patterns = {
        'establishments': [
            r'(mercado|supermercado)\s+(\w+)',
            r'(restaurante|lanchonete)\s+(\w+)',
            r'(\w+)\s+(store|shop|mercado)',
        ],
        'locations': [
            r'(rua|avenida|av\.)\s+([\w\s]+)',
            r'(centro|bairro|zona)\s+(\w+)',
        ]
    }
    
    for entity_type, pattern_list in patterns.items():
        for pattern in pattern_list:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities[entity_type].append(match.group(0))
    
    return entities


def clean_description(description: str) -> str:
    """
    Limpa descrição de transação.
    
    Remove números de cartão, CPF, etc.
    """
    if not description:
        return ""
    
    # Remover números de cartão (simples)
    description = re.sub(r'\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b', '[CARTAO]', description)
    
    # Remover CPF/CNPJ
    description = re.sub(r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b', '[CPF]', description)
    description = re.sub(r'\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b', '[CNPJ]', description)
    
    # Remover emails
    description = re.sub(r'\b[\w\.-]+@[\w\.-]+\.\w+\b', '[EMAIL]', description)
    
    return description.strip()
