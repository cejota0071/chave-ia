# tests/conftest.py
import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao PYTHONPATH
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="module")
def test_client():
    """Fixture para cliente de testes"""
    with TestClient(app) as client:
        yield client


@pytest.fixture
def auth_headers(test_client):
    """Fixture para headers de autenticação"""
    # Registrar usuário de teste
    user_data = {
        "email": "test@example.com",
        "password": "TestPassword123",
        "full_name": "Test User"
    }
    
    test_client.post("/api/v1/auth/register", json=user_data)
    
    # Fazer login
    login_data = {
        "email": "test@example.com",
        "password": "TestPassword123"
    }
    
    response = test_client.post("/api/v1/auth/login", json=login_data)
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}
