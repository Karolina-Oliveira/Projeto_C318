# Assessoria e acompanhamento

Registro da etapa "Assessoria e acompanhamento" do escopo da C318 (issue #17): como as dúvidas do projeto foram resolvidas e quais decisões mudaram o projeto ao longo do caminho.

## Por que não houve sessões de mentoria

O grupo **não participou das sessões de mentoria** com o professor. Registramos isso aqui de forma transparente, junto com o motivo e com o que fizemos no lugar delas.

A base usada no projeto é a mesma do trabalho de conclusão de curso (TCC) da Karolina, desenvolvido com orientação própria. Boa parte das dúvidas que levaríamos às mentorias, sobre a definição de saída, o tratamento dos dados, a unidade de análise, a divisão entre treino e teste e a escolha de métricas, já tinha sido discutida e resolvida durante o TCC. Por isso, nos guiamos pelo que foi feito nele e, em cada etapa, adaptamos as escolhas ao escopo da disciplina: modelos vistos em aula, versões mais simples das comparações e foco nos fundamentos de machine learning.

Reconhecemos que esse caminho tem um custo: as decisões abaixo **não foram validadas pelo professor** durante o projeto. Para compensar, cada uma está registrada com o motivo e com a issue em que foi implementada, e as que simplificam o que foi feito no TCC aparecem também como limitação no README.

## Como as dúvidas da pauta foram resolvidas

A pauta é a da seção 5.2 do guia do projeto. A coluna "Onde está" indica a issue e o material em que a decisão foi aplicada.

### Escopo e enquadramento

| Dúvida | Como decidimos | Onde está |
|---|---|---|
| O foco em análise exploratória, com modelagem como etapa final, atende ao escopo? | As duas partes fazem parte da entrega: a análise exploratória responde P1 a P5 e a classificação supervisionada responde P6. | README, Enquadramento (#4) |
| "Análise exploratória + classificação supervisionada" é um enquadramento adequado? | Mantivemos os dois, justificando a classificação com os três elementos vistos em aula: existe um padrão, ele não é descrito por uma fórmula exata e há dados. | README, Enquadramento (#4) |
| O vídeo tem duração máxima ou estrutura obrigatória? A documentação pode ser o README? | A documentação é o README do repositório. Duração, estrutura e data do vídeo **ainda não foram confirmadas** e seguem como pendência na #15. | #15 |

### Dados e definições

| Dúvida | Como decidimos | Onde está |
|---|---|---|
| Usar "evento de saída" em vez de "evasão"? | Sim. Parte dos alunos com saída volta a cursar depois (9,7%), então a saída registrada não é evasão definitiva. O TCC usou uma definição mais restrita (saída sem retorno em até quatro semestres); aqui ficamos com a definição mais simples e registramos a diferença como limitação. | README, Definições usadas nas análises e P2 (#6) |
| Usar o semestre anterior à primeira saída e comparar dentro do mesmo semestre e curso? | Sim, em versão simplificada: a comparação não pondera pelo período curricular, como o TCC fazia. A simplificação está registrada como limitação. | `notebooks/06_semestre_anterior_saida.ipynb` (#9) |
| Indicadores vazios nos semestres não cursados: usar só linhas acadêmicas ou criar um indicador? | Os exemplos da modelagem são só semestres cursados. Os não cursados entram como histórico (semestre anterior não cursado e trancamentos anteriores), e a variável `SEM_NOTAS` marca semestres cursados sem CRE ou frequência. | `notebooks/09_preparacao_modelagem.ipynb` (#12) |
| Como tratar a composição dos primeiros anos (2009–2013)? | Mantivemos os anos e registramos a composição como limitação. | README, Dados e Limitações (#5) |
| Excluir o aluno especial? | Sim: ele está fora da graduação regular. | README, Definições usadas nas análises (#6) |

### Ausência de dados financeiros e socioeconômicos

| Dúvida | Como decidimos | Onde está |
|---|---|---|
| Como apresentar essa ausência sem enfraquecer o trabalho? | Como limitação, sem buscar nem cruzar esses dados de outras fontes. | README, Limitações (#4) |
| Posicionar o estudo como de fatores acadêmicos e da trajetória? | Sim. O estudo não trata de "todos os fatores" da saída. | README, Escopo dos fatores (#4) |
| Contar por aluno ou por aluno-semestre? | Os dois, com nomes fixos: visão por aluno para "quantos saem" e para os grupos (P2 e P3), visão aluno-semestre para indicadores e modelagem. | README, Definições usadas nas análises (#6) |

### Análise estatística

| Dúvida | Como decidimos | Onde está |
|---|---|---|
| Qui-quadrado e Mann-Whitney como apoio exploratório? | Usados só como apoio às comparações (qui-quadrado entre grupos, Mann-Whitney no semestre anterior à saída), sem leitura causal. | `notebooks/05_saida_por_grupo.ipynb` (#8) e `notebooks/06_semestre_anterior_saida.ipynb` (#9) |
| Spearman para a correlação? | Sim, porque muitas variáveis são assimétricas ou têm muitos zeros. | `notebooks/08_correlacao.ipynb` (#11) |

### Modelagem

| Dúvida | Como decidimos | Onde está |
|---|---|---|
| O rótulo "primeira saída no semestre seguinte" está bem definido? | Sim, para semestres cursados antes da primeira saída. Os rótulos que ainda dependem de semestres futuros ficam fora. | `notebooks/09_preparacao_modelagem.ipynb` (#12) |
| Dividir por aluno ou por tempo? | Por aluno, como no TCC. A divisão por tempo deixaria o teste com os semestres mais recentes, que ainda têm pouca saída registrada. | `notebooks/09_preparacao_modelagem.ipynb` (#12) |
| `class_weight="balanced"` basta para o desbalanceamento? | Sim, sem reamostragem, para manter os modelos próximos do que foi visto em aula. Os pesos balanceados valem para a regressão logística e a árvore de decisão; o KNN não aceita pesos de classe e ficou sem esse ajuste. | `notebooks/10_comparacao_modelos.ipynb` (#13) |
| Qual métrica priorizar? | F1 da classe positiva na validação cruzada do treino, com recall e precisão reportados separadamente e a ROC-AUC como apoio. O TCC usou métricas próprias para classes raras; aqui ficamos com as métricas vistas em aula. | README, Métricas técnicas e de negócio (#4 e #13) |
| Quantos modelos comparar? | Regressão logística, árvore de decisão e KNN, contra uma linha de base que sempre responde "não sai". | `notebooks/10_comparacao_modelos.ipynb` (#13) |

### Comunicação

| Dúvida | Como decidimos | Onde está |
|---|---|---|
| Como apresentar os modelos sem sugerir previsão para alunos reais? | Os modelos são usados para entender os padrões da base, e o texto diz isso explicitamente. Nenhuma frase causal. | README, Objetivos e P6 (#4 e #13) |
| Que nível de detalhe técnico o vídeo deve ter? | Resultados de negócio primeiro e métricas traduzidas em linguagem simples. | #15 |

## Registro de decisões

Decisões que mudaram o projeto, na ordem em que foram fechadas. A data é a do fechamento da issue.

| Data | Decisão | Motivo | Issue |
|---|---|---|---|
| 25/11/2026 | O projeto combina análise exploratória (P1 a P5) e classificação supervisionada (P6). | O escopo pede análise e modelagem; a análise exploratória é o foco e a modelagem fecha o trabalho. | #4 |
| 25/11/2026 | Métrica de escolha do modelo: F1 da classe positiva. | A base é desbalanceada, deixar de identificar saídas é o erro mais custoso, e um modelo que aponta quase tudo também não ajuda. | #4 |
| 26/11/2026 | Evento de saída = desistência, abandono, cancelamento ou desligamento. A saída registrada junto com uma troca de curso ou de currículo não conta quando o aluno continua estudando em algum semestre posterior (no último semestre da base, em que a continuidade ainda não pode ser observada, basta a troca); sem continuidade, conta como saída. | O registro de saída que acompanha uma troca não representa saída quando o aluno continua estudando. | #6 |
| 26/11/2026 | Aluno especial fora de todas as análises. | Não faz parte da graduação regular. | #6 |
| 29/11/2026 | Comparação do semestre anterior à saída dentro do mesmo semestre e curso, sem ponderar pelo período curricular. | Manter a análise simples; registrado como limitação. | #9 |
| 30/11/2026 | Exemplos da modelagem: semestres cursados antes da primeira saída; divisão por aluno; rótulos provisórios fora. | Evitar vazamento de informação do futuro e do mesmo aluno entre treino e teste. | #12 |
| 01/12/2026 | Correlação de Spearman como triagem de variáveis redundantes, sem exclusão automática. | Pares fortes indicam informação parecida, e a escolha final depende do modelo. | #11 |

## Registro das sessões

Nenhuma sessão de mentoria foi realizada (ver a primeira seção).
