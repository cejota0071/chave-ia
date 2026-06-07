// Configurações da aplicação Gasta Fácil
const CONFIG = {
    // Backend API URL
    API_BASE_URL: 'http://localhost:8000',


    // Endpoints
    ENDPOINTS: {
        PREDICT: '/api/v1/ml/predict',
        HEALTH: '/health',
        BUDGETS: '/api/v1/budgets'
    },

    // Configurações de UI
    DEFAULT_CURRENCY: 'R$',
    DEFAULT_LOCALE: 'pt-BR',

    // LocalStorage keys
    STORAGE_KEYS: {
        USER_DATA: 'gastafacil_user',
        BUDGETS: 'gastafacil_budgets',
        EXPENSES: 'gastafacil_expenses',
        SETTINGS: 'gastafacil_settings'
    },

    // Categorias padrão (fallback se API não responder)
    DEFAULT_CATEGORIES: [
        { id: 1, name: 'Alimentação', color: '#4CAF50', icon: '🍔' },
        { id: 2, name: 'Transporte', color: '#2196F3', icon: '🚗' },
        { id: 3, name: 'Moradia', color: '#FF9800', icon: '🏠' },
        { id: 4, name: 'Lazer', color: '#9C27B0', icon: '🎮' },
        { id: 5, name: 'Saúde', color: '#F44336', icon: '🏥' },
        { id: 6, name: 'Educação', color: '#3F51B5', icon: '📚' },
        { id: 7, name: 'Vestuário', color: '#E91E63', icon: '👕' },
        { id: 8, name: 'Outros', color: '#607D8B', icon: '📦' }
    ]
};

// Função para testar conexão com backend
async function testBackendConnection() {
    try {
        const response = await fetch(`${CONFIG.API_BASE_URL}${CONFIG.ENDPOINTS.HEALTH}`);
        if (response.ok) {
            const data = await response.json();
            console.log('✅ Backend conectado:', data);
            return { connected: true, data };
        }
    } catch (error) {
        console.warn('⚠️  Backend offline, usando modo local');
        return { connected: false, error: error.message };
    }
}

// Função para predição de categoria via API
async function predictCategoryAPI(description, amount) {
    try {
        const response = await fetch(`${CONFIG.API_BASE_URL}${CONFIG.ENDPOINTS.PREDICT}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                description: description,
                amount: amount,
prediction_date: new Date().toISOString().split('T')[0]
            })
        });

        if (response.ok) {
            return await response.json();
        }
    } catch (error) {
        console.warn('Erro na predição API:', error);
    }

    // Fallback: predição local baseada em palavras-chave
    return predictCategoryLocal(description, amount);
}

// Fallback local
function predictCategoryLocal(description, amount) {
    const descLower = description.toLowerCase();

    const rules = [
        { keywords: ['mercado', 'supermercado', 'padaria', 'feira', 'açougue'], category: 'Alimentação', confidence: 0.85 },
        { keywords: ['uber', 'taxi', 'ônibus', 'metro', 'gasolina', 'posto'], category: 'Transporte', confidence: 0.80 },
        { keywords: ['aluguel', 'condomínio', 'luz', 'água', 'internet', 'net'], category: 'Moradia', confidence: 0.90 },
        { keywords: ['cinema', 'netflix', 'spotify', 'show', 'parque', 'jogo'], category: 'Lazer', confidence: 0.70 },
        { keywords: ['médico', 'hospital', 'farmácia', 'plano'], category: 'Saúde', confidence: 0.85 },
        { keywords: ['livro', 'curso', 'faculdade', 'escola', 'universidade'], category: 'Educação', confidence: 0.75 },
        { keywords: ['roupa', 'calçado', 'loja', 'shopping', 'moda'], category: 'Vestuário', confidence: 0.65 }
    ];

    for (const rule of rules) {
        if (rule.keywords.some(keyword => descLower.includes(keyword))) {
            return {
                category: rule.category,
                confidence: rule.confidence,
                model_version: 'local-fallback-1.0',
                suggested_categories: [rule.category]
            };
        }
    }

    return {
        category: 'Outros',
        confidence: 0.5,
        model_version: 'local-fallback-1.0',
        suggested_categories: ['Outros']
    };
}

// Exportar para uso global
window.GastaFacilConfig = CONFIG;
window.testBackendConnection = testBackendConnection;
window.predictCategoryAPI = predictCategoryAPI;
