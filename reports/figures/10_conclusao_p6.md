### P6 — Comparação de modelos

A seleção pelo F1 positivo médio na validação cruzada agrupada por aluno no treino escolheu **Regressão logística** (F1 médio 0.258). No teste, seu F1 foi 0.267 e superou o Dummy (0.000). O F1 no treino foi 0.259, diferença de -0.008 em relação ao teste. O F1 não mostra uma diferença grande favorável ao treino; isso não exclui outras formas de sobreajuste.

De cada 100 semestres de teste que antecedem uma saída, o modelo identificou aproximadamente 88; de cada 100 semestres apontados, aproximadamente 16 realmente antecederam uma saída. Ele também deixa passar eventos e pode apontar semestres que não os antecedem. Associação com maior escore de saída: semestre sem CRE do semestre, CRE acumulado ou frequência, curso TGT, semestre anterior não cursado. Associação com menor escore de saída: disciplinas aprovadas, curso GEE. São associações, não causas. O modelo descreve esta base e não constitui sistema de previsão para alunos reais.

O KNN apresentou F1 de 0.390 no treino e 0.204 no teste, e ROC-AUC de 0.973 e 0.746, respectivamente, sugerindo sobreajuste.

Hiperparâmetros escolhidos no limite da grade: C = 0.1 (Regressão logística, menor valor testado); profundidade = 3 (Árvore de decisão, menor valor testado); mínimo de exemplos por folha = 100 (Árvore de decisão, maior valor testado); k = 5 (KNN, menor valor testado). Uma grade mais ampla poderia trazer resultados diferentes. Há limitações por dados faltantes e desbalanceamento, ausência de dados financeiros e socioeconômicos e base de uma única instituição. O evento de saída não equivale necessariamente à evasão definitiva.

Fonte: notebook de comparação e arquivos com prefixo 10_ em reports/figures/.
