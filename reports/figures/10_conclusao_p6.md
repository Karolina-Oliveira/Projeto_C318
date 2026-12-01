### P6 — Comparação de modelos

A seleção pelo F1 positivo médio na validação cruzada agrupada por aluno no treino escolheu **Regressão logística** (F1 médio 0.257). No teste, seu F1 foi 0.270 e superou o Dummy (0.000). O F1 no treino foi 0.258, diferença de -0.012 em relação ao teste. O F1 não mostra uma diferença grande favorável ao treino; isso não exclui outras formas de sobreajuste.

De cada 100 semestres de teste que antecedem uma saída, o modelo identificou aproximadamente 84; de cada 100 semestres apontados, aproximadamente 16 realmente antecederam uma saída. Ele também deixa passar eventos e pode apontar semestres que não os antecedem. Associação com maior escore de saída: ausência de CRE ou frequência, curso TGT, curso TRC. Associação com menor escore de saída: disciplinas aprovadas, curso GEE. São associações, não causas. O modelo descreve esta base e não constitui sistema de previsão para alunos reais.

O KNN apresentou F1 de 0.386 no treino e 0.267 no teste, e ROC-AUC de 0.973 e 0.768, respectivamente, sugerindo sobreajuste.

Os hiperparâmetros selecionados ficaram nos limites da grade: C = 10 e profundidade 8 nos limites superiores, e k = 5 no limite inferior. Uma grade mais ampla poderia trazer resultados diferentes. Há limitações por dados faltantes e desbalanceamento, ausência de dados financeiros e socioeconômicos e base de uma única instituição. O evento de saída não equivale necessariamente à evasão definitiva. Revisão pela Karolina pendente.

Fonte: notebook de comparação e arquivos com prefixo 10_ em reports/figures/.
