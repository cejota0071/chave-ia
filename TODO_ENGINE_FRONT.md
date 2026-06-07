# TODO_ENGINE_FRONT (chaves-ia)

## Objetivo
Fazer o front receber do backend o “engine token” e fazer inference chamando o engine diretamente (B2).

## Passos
1. [ ] Atualizar `engine/app/main.py` para aceitar autenticação **JWT Bearer** além de `X-API-Key`.
   - Implementar dependência única `get_engine_auth()` que aceita ambos.
2. [ ] Criar contratos em `app/core/contracts.py` para o endpoint de token do engine.
3. [ ] Criar endpoint `POST /api/v1/ml/engine_token` em `app/api/v1/endpoints/ml.py`.
   - Validar usuário via JWT do backend (depende de `app/api/v1/endpoints/auth.py`).
   - Emitir token JWT “para engine” (mesmo JWT com claim `aud=engine` ou similar).
   - Retornar `engine_base_url`, `predict_path`, `token`, `token_type`, `expires_in`.
4. [ ] Atualizar `frontend/app/config.js`:
   - Em `predictCategoryAPI()`, ler JWT do usuário de `sessionStorage.getItem('access_token')`.
   - Chamar `/api/v1/ml/engine_token` com `Authorization: Bearer <user_jwt>`.
   - Chamar o engine `/ml/predict_category` com `Authorization: Bearer <engine_jwt>`.
   - Manter fallback local se engine falhar.
5. [ ] (Opcional) Atualizar `app/services/ml_service.py` para não fazer chamada ao engine (ou deixar como fallback backend->engine).
6. [ ] Rodar `pytest` e testes manuais do front.

