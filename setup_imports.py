# setup_imports.py
import subprocess
import sys

def check_and_install():
    """Verifica e instala dependências faltantes"""
    required_packages = [
        "passlib",
        "python-jose",
        "slowapi",
        "scikit-learn",
        "pandas",
        "numpy",
        "nltk"
    ]
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package} já instalado")
        except ImportError:
            print(f"📦 Instalando {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} instalado com sucesso")

if __name__ == "__main__":
    check_and_install()
    print("\n🎉 Todas as dependências estão instaladas!")
