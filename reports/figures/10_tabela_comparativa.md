# Comparação de métricas

| Modelo | Conjunto | Acurácia | Precisão | Recall | F1 | ROC-AUC |
| --- | --- | --- | --- | --- | --- | --- |
| Dummy | Treino | 0.964 | 0.0 | 0.0 | 0.0 | 0.5 |
| Dummy | Teste | 0.964 | 0.0 | 0.0 | 0.0 | 0.5 |
| Regressão logística | Treino | 0.823 | 0.153 | 0.85 | 0.259 | 0.913 |
| Regressão logística | Teste | 0.824 | 0.157 | 0.876 | 0.267 | 0.911 |
| Árvore de decisão | Treino | 0.827 | 0.153 | 0.832 | 0.259 | 0.888 |
| Árvore de decisão | Teste | 0.824 | 0.15 | 0.821 | 0.254 | 0.877 |
| KNN | Treino | 0.97 | 0.723 | 0.267 | 0.39 | 0.973 |
| KNN | Teste | 0.962 | 0.429 | 0.134 | 0.204 | 0.746 |

# Seleção no treino

| Modelo | F1 médio na validação | Parâmetros |
| --- | --- | --- |
| Dummy | 0.0 | {} |
| Regressão logística | 0.258 | {'clf__C': 0.1} |
| Árvore de decisão | 0.249 | {'clf__max_depth': 3, 'clf__min_samples_leaf': 100} |
| KNN | 0.248 | {'clf__n_neighbors': 5} |
