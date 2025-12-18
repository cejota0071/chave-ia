"""
Detecção simples de língua para Português
"""
import re
from typing import Optional


def detect_portuguese(text: str, threshold: float = 0.3) -> bool:
    """
    Detecta se o texto está em Português baseado em palavras comuns.
    
    Args:
        text: Texto para analisar
        threshold: Limiar de confiança (0-1)
    
    Returns:
        True se provavelmente em Português
    """
    if not text or not isinstance(text, str):
        return False
    
    # Palavras comuns em Português
    portuguese_words = {
        'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas',
        'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na',
        'nos', 'nas', 'por', 'pelo', 'pela', 'pelos', 'pelas',
        'com', 'que', 'é', 'se', 'não', 'para', 'como',
        'está', 'muito', 'mais', 'mas', 'bem', 'sim', 'não',
        'dia', 'noite', 'tempo', 'dinheiro', 'gasto', 'compra',
        'mercado', 'supermercado', 'restaurante', 'alimentação',
        'transporte', 'gasolina', 'uber', 'ônibus', 'conta',
        'luz', 'água', 'internet', 'aluguel', 'salário'
    }
    
    # Limpar e tokenizar
    text_lower = text.lower()
    words = re.findall(r'\b[a-záéíóúãõâêîôûàèìòùç]+\b', text_lower)
    
    if not words:
        return False
    
    # Contar palavras em português
    pt_words_count = sum(1 for word in words if word in portuguese_words)
    
    # Calcular proporção
    proportion = pt_words_count / len(words)
    
    return proportion >= threshold


def detect_language_simple(text: str) -> Optional[str]:
    """
    Detecção simples de língua (focado em PT-BR vs EN).
    
    Returns:
        'pt' para português, 'en' para inglês, None se indeterminado
    """
    # Caracteres específicos do português
    pt_chars = set('áéíóúãõâêîôûàèìòùçÁÉÍÓÚÃÕÂÊÎÔÛÀÈÌÒÙÇ')
    
    # Palavras comuns em inglês
    english_words = {'the', 'and', 'for', 'with', 'this', 'that', 'have', 'has', 'was'}
    
    text_lower = text.lower()
    
    # Verificar caracteres portugueses
    has_pt_chars = any(char in text for char in pt_chars)
    
    # Verificar palavras inglesas
    words = re.findall(r'\b[a-z]+\b', text_lower)
    en_words_count = sum(1 for word in words if word in english_words)
    
    if has_pt_chars:
        return 'pt'
    elif en_words_count > 2:
        return 'en'
    
    return None
