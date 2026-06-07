# TODO - Conectar front ao engine (Opção A)

- [ ] Atualizar `chave-ia/app/core/config.py` com settings de ENGINE_BASE_URL, ENGINE_API_KEY e flag USE_ENGINE_HTTP.
- [ ] Atualizar `chave-ia/app/services/ml_service.py` para: se USE_ENGINE_HTTP=true, chamar a engine via HTTP (predict/feedback) e devolver `MLPredictionResponse`.
- [ ] Garantir que `ml_service` não dependa do modelo local quando proxy estiver ativo (mas manter fallback se a engine falhar).
- [ ] Rodar `pytest` para validar que endpoints atuais continuam funcionando.
- [ ] Testar manualmente: com frontend chamando backend, a engine deve receber as requisições.


