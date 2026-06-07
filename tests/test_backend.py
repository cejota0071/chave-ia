import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import jwt
from tests.test_main_secure import app, get_settings

# Observação: este repositório contém dois apps FastAPI diferentes
# (o app “principal” em app/main.py e o app “test” em tests/test_main_secure.py).
# Os testes atuais montam o client a partir de tests/test_main_secure.py,
# então o /health verificado é o do app de testes.


client = TestClient(app)
settings = get_settings()

# ========================
# FIXTURES
# ========================

@pytest.fixture
def test_user():
    """Usuário de teste padrão"""
    return {
        "email": "teste@gastafacil.com",
        "password": "senhaSegura123",
        "name": "Usuario Teste"
    }

@pytest.fixture
def auth_headers(test_user):
    """Headers com token JWT válido"""
    # Registra usuário
    response = client.post("/api/v1/auth/register", json=test_user)
    assert response.status_code == 201

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def sample_budget():
    """Budget de teste"""
    return {
        "monthly_budget": 3000.0,
        "reserve_percentage": 10.0,
        "categories": [
            {"name": "Alimentação", "color": "#FF6B6B"},
            {"name": "Transporte", "color": "#4ECDC4"},
            {"name": "Lazer", "color": "#95E1D3"}
        ],
        "entries": [
            {
                "description": "Mercado",
                "amount": 150.50,
                "date": "2025-01-15",
                "category": "Alimentação",
                "fixed": False
            },
            {
                "description": "Uber",
                "amount": 25.00,
                "date": "2025-01-16",
                "category": "Transporte",
                "fixed": False
            }
        ]
    }

# ========================
# TESTES: HEALTH CHECK
# ========================

def test_health_check():
    """Verifica se API está respondendo"""
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "version" in data

# ========================
# TESTES: AUTENTICAÇÃO
# ========================

class TestAuthentication:
    """Suite de testes de autenticação"""

    def test_register_success(self, test_user):
        """Registro com dados válidos deve funcionar"""
        response = client.post("/api/v1/auth/register", json=test_user)

        assert response.status_code == 201
        data = response.json()

        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

        # Token deve ser JWT válido
        token = data["access_token"]
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        assert "sub" in decoded
        assert decoded["type"] == "access"

    def test_register_duplicate_email(self, test_user):
        """Não deve permitir email duplicado"""
        # Primeiro registro
        client.post("/api/v1/auth/register", json=test_user)

        # Segundo registro com mesmo email
        response = client.post("/api/v1/auth/register", json=test_user)
        assert response.status_code == 400
        assert "já cadastrado" in response.json()["detail"].lower()

    def test_register_invalid_email(self, test_user):
        """Deve rejeitar email inválido"""
        test_user["email"] = "email-invalido"
        response = client.post("/api/v1/auth/register", json=test_user)
        assert response.status_code == 422

    def test_register_weak_password(self, test_user):
        """Deve rejeitar senha fraca"""
        test_user["password"] = "123"
        response = client.post("/api/v1/auth/register", json=test_user)
        assert response.status_code == 422

    def test_login_success(self, test_user):
        """Login com credenciais corretas"""
        # Registra primeiro
        client.post("/api/v1/auth/register", json=test_user)

        # Faz login
        response = client.post("/api/v1/auth/login", json={
            "email": test_user["email"],
            "password": test_user["password"]
        })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_login_wrong_password(self, test_user):
        """Login com senha errada deve falhar"""
        client.post("/api/v1/auth/register", json=test_user)

        response = client.post("/api/v1/auth/login", json={
            "email": test_user["email"],
            "password": "senhaErrada123"
        })

        assert response.status_code == 401
        assert "incorretos" in response.json()["detail"].lower()

    def test_login_nonexistent_user(self):
        """Login com usuário inexistente deve falhar"""
        response = client.post("/api/v1/auth/login", json={
            "email": "naoexiste@test.com",
            "password": "qualquersenha"
        })

        assert response.status_code == 401

    def test_refresh_token(self, test_user):
        """Refresh token deve gerar novo access token"""
        # Registra e pega tokens
        register_response = client.post("/api/v1/auth/register", json=test_user)
        refresh_token = register_response.json()["refresh_token"]

        # Usa refresh token
        response = client.post(
            "/api/v1/auth/refresh",
            headers={"Authorization": f"Bearer {refresh_token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_refresh_with_access_token_fails(self, auth_headers):
        """Não deve permitir refresh com access token"""
        response = client.post("/api/v1/auth/refresh", headers=auth_headers)
        assert response.status_code == 401

    def test_expired_token(self, test_user):
        """Token expirado deve ser rejeitado"""
        # Cria token expirado manualmente
        expired_token = jwt.encode(
            {
                "sub": "user_123",
                "type": "access",
                "exp": datetime.utcnow() - timedelta(hours=1)
            },
            settings.SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )

        response = client.get(
            "/api/v1/user/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )

        assert response.status_code == 401
        assert "expirado" in response.json()["detail"].lower()

    def test_invalid_token(self):
        """Token inválido deve ser rejeitado"""
        response = client.get(
            "/api/v1/user/me",
            headers={"Authorization": "Bearer token-invalido-123"}
        )

        assert response.status_code == 401

# ========================
# TESTES: USER ENDPOINTS
# ========================

class TestUserEndpoints:
    """Testes dos endpoints de usuário"""

    def test_get_current_user(self, auth_headers, test_user):
        """Deve retornar dados do usuário autenticado"""
        response = client.get("/api/v1/user/me", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()

        assert data["email"] == test_user["email"]
        assert data["name"] == test_user["name"]
        assert "id" in data
        assert "created_at" in data
        assert "password" not in data  # Senha nunca deve ser retornada

    def test_get_user_without_auth(self):
        """Endpoint protegido sem auth deve falhar"""
        response = client.get("/api/v1/user/me")
        assert response.status_code == 403

# ========================
# TESTES: BUDGET ENDPOINTS
# ========================

class TestBudgetEndpoints:
    """Testes dos endpoints de orçamento"""

    def test_get_budget_empty(self, auth_headers):
        """Usuário novo deve ter budget vazio"""
        response = client.get("/api/v1/budget", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()

        assert data["monthly_budget"] == 0
        assert data["categories"] == []
        assert data["entries"] == []

    def test_save_budget(self, auth_headers, sample_budget):
        """Deve salvar budget completo"""
        response = client.put(
            "/api/v1/budget",
            headers=auth_headers,
            json=sample_budget
        )

        assert response.status_code == 200
        data = response.json()

        assert data["monthly_budget"] == sample_budget["monthly_budget"]
        assert len(data["categories"]) == len(sample_budget["categories"])
        assert len(data["entries"]) == len(sample_budget["entries"])

    def test_get_saved_budget(self, auth_headers, sample_budget):
        """Budget salvo deve ser recuperável"""
        # Salva
        client.put("/api/v1/budget", headers=auth_headers, json=sample_budget)

        # Recupera
        response = client.get("/api/v1/budget", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()

        assert data["monthly_budget"] == sample_budget["monthly_budget"]
        assert data["reserve_percentage"] == sample_budget["reserve_percentage"]

    def test_update_budget(self, auth_headers, sample_budget):
        """Deve permitir atualizar budget existente"""
        # Salva inicial
        client.put("/api/v1/budget", headers=auth_headers, json=sample_budget)

        # Atualiza
        updated = sample_budget.copy()
        updated["monthly_budget"] = 5000.0
        updated["entries"].append({
            "description": "Cinema",
            "amount": 50.0,
            "date": "2025-01-17",
            "category": "Lazer",
            "fixed": False
        })

        response = client.put("/api/v1/budget", headers=auth_headers, json=updated)

        assert response.status_code == 200
        data = response.json()

        assert data["monthly_budget"] == 5000.0
        assert len(data["entries"]) == 3

    def test_budget_without_auth(self, sample_budget):
        """Endpoints de budget sem auth devem falhar"""
        response = client.get("/api/v1/budget")
        assert response.status_code == 403

        response = client.put("/api/v1/budget", json=sample_budget)
        assert response.status_code == 403

    def test_invalid_budget_data(self, auth_headers):
        """Deve rejeitar dados inválidos"""
        invalid_budget = {
            "monthly_budget": -1000,  # Negativo
            "categories": []
        }

        response = client.put(
            "/api/v1/budget",
            headers=auth_headers,
            json=invalid_budget
        )

        assert response.status_code == 422

# ========================
# TESTES: PREDIÇÃO ML
# ========================

class TestPrediction:
    """Testes do endpoint de predição"""

    def test_predict_success(self, auth_headers):
        """Predição com dados válidos"""
        transaction = {
            "description": "Compras no mercado",
            "amount": 150.50,
            "date": "2025-01-15"
        }

        response = client.post(
            "/api/v1/predict",
            headers=auth_headers,
            json=transaction
        )

        assert response.status_code == 200
        data = response.json()

        assert "category" in data
        assert "confidence" in data
        assert "model_version" in data
        assert 0 <= data["confidence"] <= 1

    def test_predict_without_auth(self):
        """Predição sem auth deve falhar"""
        transaction = {
            "description": "Teste",
            "amount": 50.0,
            "date": "2025-01-15"
        }

        response = client.post("/api/v1/predict", json=transaction)
        assert response.status_code == 403

    def test_predict_invalid_date(self, auth_headers):
        """Deve rejeitar data inválida"""
        transaction = {
            "description": "Teste",
            "amount": 50.0,
            "date": "data-invalida"
        }

        response = client.post(
            "/api/v1/predict",
            headers=auth_headers,
            json=transaction
        )

        assert response.status_code == 422

    def test_predict_negative_amount(self, auth_headers):
        """Deve rejeitar valor negativo"""
        transaction = {
            "description": "Teste",
            "amount": -50.0,
            "date": "2025-01-15"
        }

        response = client.post(
            "/api/v1/predict",
            headers=auth_headers,
            json=transaction
        )

        assert response.status_code == 422

# ========================
# TESTES: RATE LIMITING
# ========================

class TestRateLimiting:
    """Testes de rate limiting"""

    def test_register_rate_limit(self, test_user):
        """Deve limitar tentativas de registro"""
        # Fazer 6+ registros seguidos (limite é 5/hora)
        for i in range(6):
            test_user["email"] = f"teste{i}@test.com"
            response = client.post("/api/v1/auth/register", json=test_user)

            if i < 5:
                assert response.status_code in [201, 400]  # Sucesso ou duplicado
            else:
                assert response.status_code == 429  # Rate limited

    def test_login_rate_limit(self, test_user):
        """Deve limitar tentativas de login (proteção brute force)"""
        # Registra usuário
        client.post("/api/v1/auth/register", json=test_user)

        # Tenta login 11+ vezes (limite é 10/hora)
        for i in range(11):
            response = client.post("/api/v1/auth/login", json={
                "email": test_user["email"],
                "password": "senhaErrada"
            })

            if i < 10:
                assert response.status_code == 401
            else:
                assert response.status_code == 429

# ========================
# TESTES: SEGURANÇA
# ========================

class TestSecurity:
    """Testes de segurança"""

    def test_password_not_returned(self, auth_headers):
        """Senha nunca deve ser retornada em nenhum endpoint"""
        response = client.get("/api/v1/user/me", headers=auth_headers)
        data = response.json()

        assert "password" not in data
        assert "hashed_password" not in data

    def test_sql_injection_attempt(self, auth_headers):
        """Deve prevenir SQL injection"""
        malicious = {
            "description": "'; DROP TABLE users; --",
            "amount": 50.0,
            "date": "2025-01-15"
        }

        # Não deve crashar ou executar SQL
        response = client.post(
            "/api/v1/predict",
            headers=auth_headers,
            json=malicious
        )

        assert response.status_code in [200, 400, 422]

    def test_xss_sanitization(self, auth_headers):
        """Deve sanitizar inputs XSS"""
        malicious = {
            "description": "<script>alert('XSS')</script>",
            "amount": 50.0,
            "date": "2025-01-15"
        }

        response = client.post(
            "/api/v1/predict",
            headers=auth_headers,
            json=malicious
        )

        assert response.status_code in [200, 422]

# ========================
# TESTES: ISOLAMENTO DE DADOS
# ========================

class TestDataIsolation:
    """Testes para garantir que usuários não vejam dados de outros"""

    def test_users_have_separate_budgets(self):
        """Cada usuário deve ter seu próprio budget"""
        # Cria usuário 1
        user1 = {
            "email": "user1@test.com",
            "password": "senha123456",
            "name": "User 1"
        }
        response1 = client.post("/api/v1/auth/register", json=user1)
        token1 = response1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}

        # Salva budget do usuário 1
        budget1 = {"monthly_budget": 1000.0, "categories": [], "entries": []}
        client.put("/api/v1/budget", headers=headers1, json=budget1)

        # Cria usuário 2
        user2 = {
            "email": "user2@test.com",
            "password": "senha123456",
            "name": "User 2"
        }
        response2 = client.post("/api/v1/auth/register", json=user2)
        token2 = response2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}

        # Salva budget diferente do usuário 2
        budget2 = {"monthly_budget": 5000.0, "categories": [], "entries": []}
        client.put("/api/v1/budget", headers=headers2, json=budget2)

        # Verifica que cada usuário vê apenas seu budget
        response1 = client.get("/api/v1/budget", headers=headers1)
        assert response1.json()["monthly_budget"] == 1000.0

        response2 = client.get("/api/v1/budget", headers=headers2)
        assert response2.json()["monthly_budget"] == 5000.0

# ========================
# RUNNER
# ========================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
