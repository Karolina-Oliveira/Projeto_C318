# Comparação de métricas

| Modelo | Conjunto | Acurácia | Precisão | Recall | F1 | ROC-AUC |
| --- | --- | --- | --- | --- | --- | --- |
| Dummy | Treino | 0.964 | 0.0 | 0.0 | 0.0 | 0.5 |
| Dummy | Teste | 0.961 | 0.0 | 0.0 | 0.0 | 0.5 |
| Regressão logística | Treino | 0.824 | 0.152 | 0.853 | 0.258 | 0.913 |
| Regressão logística | Teste | 0.824 | 0.161 | 0.842 | 0.27 | 0.91 |
| Árvore de decisão | Treino | 0.823 | 0.16 | 0.927 | 0.273 | 0.938 |
| Árvore de decisão | Teste | 0.819 | 0.156 | 0.832 | 0.262 | 0.863 |
| KNN | Treino | 0.97 | 0.721 | 0.264 | 0.386 | 0.973 |
| KNN | Teste | 0.961 | 0.505 | 0.182 | 0.267 | 0.768 |

# Seleção no treino

| Modelo | F1 médio na validação | Parâmetros |
| --- | --- | --- |
| Dummy | 0.0 | {} |
| Regressão logística | 0.257 | {'clf__C': 10} |
| Árvore de decisão | 0.247 | {'clf__max_depth': 8, 'clf__min_samples_leaf': 20} |
| KNN | 0.235 | {'clf__n_neighbors': 5} |
