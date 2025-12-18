# Chave I.A. - API de Categorização de Transações

API FastAPI para categorização automática de transações financeiras usando Machine Learning.

## Funcionalidades

- ✅ Autenticação JWT
- ✅ Gerenciamento de orçamentos
- ✅ Categorização automática de transações
- ✅ Detecção de idioma (Português/English)
- ✅ Rate limiting
- ✅ CORS habilitado

## Estrutura do Projeto

```
chave-ia/
├── app/
│   ├── api/v1/endpoints/     # Endpoints da API
│   ├── core/                 # Configurações e utilitários
│   ├── models/               # Modelos SQLAlchemy
│   ├── services/             # Serviços de negócio
│   └── db/                   # Configuração do banco
├── tests/                    # Testes
├── .env                      # Variáveis de ambiente
└── requirements.txt          # Dependências
```

## Instalação

1. Clone o repositório
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure as variáveis de ambiente:
   ```bash
   cp .env.example .env
   # Edite .env com suas configurações
   ```
4. Execute a aplicação:
   ```bash
   uvicorn app.main:app --reload
   ```

## Uso da API

### Autenticação
```bash
# Registrar usuário
POST /api/v1/auth/register
{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "User Name"
}

# Login
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "password123"
}
```

### Predição de Categoria
```bash
POST /api/v1/ml/predict
Authorization: Bearer <token>
{
  "description": "Compra no supermercado Extra",
  "amount": 150.50,
  "date": "2024-01-15"
}
```

## Desenvolvimento

### Executar testes
```bash
pytest tests/
```

### Formatação de código
```bash
black app/
isort app/
```

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

Este projeto está sob a licença MIT.
