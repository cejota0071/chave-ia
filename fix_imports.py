#!/usr/bin/env python3
"""
Script para corrigir todos os imports do projeto
"""
import os
import re
from pathlib import Path

def update_python_imports(file_path):
    """Atualiza imports em um arquivo Python"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Mapeamento de imports antigos para novos
    replacements = {
        r'from app\.': 'from backend.engine.app.',
        r'import app\.': 'import backend.engine.app.',
        r'from core\.': 'from backend.engine.core.',
        r'from services\.': 'from backend.engine.services.',
        r'from tests\.': 'from tests.backend.backend.backend.backend.backend.backend.backend.backend.',
    }

    for old, new in replacements.items():
        content = re.sub(old, new, content)

    # Escreve de volta
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✓ Atualizado: {file_path}")

def main():
    project_root = Path.cwd()

    # Atualizar todos os arquivos Python
    for py_file in project_root.rglob("*.py"):
        if '__pycache__' not in str(py_file) and '.venv' not in str(py_file):
            update_python_imports(py_file)

    # Atualizar requirements.txt se necessário
    req_file = project_root / "requirements.txt"
    if req_file.exists():
        with open(req_file, 'a', encoding='utf-8') as f:
            f.write("\n# Dependências reorganizadas\n")
            f.write("# Execute: pip install -r requirements.txt\n")

    print("\n✅ Imports corrigidos!")
    print("Execute: python -m pytest tests/ --import-mode=append")

if __name__ == "__main__":
    main()
