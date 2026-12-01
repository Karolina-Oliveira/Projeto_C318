# Fatores acadêmicos associados aos eventos de saída na graduação

Projeto da disciplina C318 – Fundamentos de Machine Learning (Inatel).

## Contexto

A evasão no ensino superior é estudada há décadas. Tinto (1975), em uma síntese das pesquisas da época retomada em Tinto (1993), trata a saída do estudante como um **processo longitudinal**: o que o estudante traz ao ingressar interage, ao longo do curso, com as experiências acadêmicas e sociais que vive na instituição, e essas experiências reforçam ou enfraquecem a permanência. Por isso, este projeto olha para a **trajetória acadêmica**: como rendimento, frequência e progresso no curso se comportam nos semestres que antecedem uma saída registrada.

Tinto (1975) também mostra que as diferentes formas de saída (abandono voluntário, desligamento por desempenho, transferência) não são necessariamente o mesmo fenômeno. Por isso o projeto fala em **evento de saída**, definido de forma explícita a partir dos registros, e não em evasão definitiva.

Técnicas de aprendizado de máquina vêm sendo aplicadas a dados de estudantes para estimar o risco de evasão e identificar as variáveis associadas a ela (BARBOSA et al., 2023; CHAGAS; GOMIDE; SANTANA, 2025; VILLAR; ANDRADE, 2024). Chagas, Gomide e Santana (2025) e Villar e Andrade (2024) organizam os dados com um registro por estudante. Aqui, cada exemplo é um aluno **em um semestre**, para acompanhar a trajetória. Assim como este projeto, Chagas, Gomide e Santana (2025) usaram apenas dados acadêmicos, porque o acesso a informações socioeconômicas era restrito.

## Problema de negócio

Identificar, a partir dos dados acadêmicos, padrões e características associados à saída de estudantes de graduação, para entender quais aspectos da trajetória acadêmica estão relacionados a essa saída.

## Objetivos

**De negócio:** ajudar a instituição a compreender quais padrões acadêmicos aparecem antes das saídas registradas.

**De ciência de dados:**

1. caracterizar a base e avaliar a qualidade dos dados;
2. comparar alunos com e sem evento de saída, por grupo e ao longo da trajetória;
3. comparar modelos de classificação vistos em aula e identificar quais variáveis eles mais associam à saída.

**Fora do escopo:** sistema de alerta, previsão individual de alunos e painel de monitoramento. Os modelos servem para entender os dados, não para serem usados sobre alunos reais.

## Escopo dos fatores

O estudo trata de fatores **acadêmicos e da trajetória**: rendimento, frequência, disciplinas, atividades complementares, vínculo com o curso, sexo e ocorrências (saídas, trancamentos, retornos, diplomação). Ele **não** trata de "todos os fatores" da saída.

Dados **financeiros** (mensalidade, bolsa, financiamento estudantil) e **socioeconômicos** (renda, família, patrimônio) não fazem parte da base nem do estudo, porque o uso deles não foi autorizado. Isso é uma **limitação**: a literatura costuma apontar esses fatores como relevantes para a evasão. Os resultados não permitem dizer que eles não importam, só que não foram observados aqui.

Os resultados descrevem padrões **desta base** e não devem ser lidos como características da instituição.

## Perguntas de negócio

| # | Pergunta | Issues |
|---|---|---|
| P1 | Como a base está distribuída (cursos, semestres, perfil dos alunos) e qual a qualidade dos dados? | #3, #5, #7 |
| P2 | Quantos alunos têm evento de saída, de que tipo, e quantos voltam depois? | #6 |
| P3 | A proporção de alunos com evento de saída difere entre cursos, turnos, sexo e período de ingresso? | #8 |
| P4 | CRE, frequência e reprovações no semestre anterior à primeira saída diferem dos de alunos sem saída? | #9 |
| P5 | Como esses indicadores evoluem nos semestres que antecedem a saída? | #10 |
| P6 | Quais modelos de classificação vistos em aula se ajustam melhor aos dados preparados, e quais variáveis aparecem como mais associadas à saída? | #11, #12, #13 |

**Evento de saída** é o semestre com registro de desistência, abandono, cancelamento ou desligamento. Ele **não** é o mesmo que evasão definitiva, porque o aluno pode voltar depois. A definição completa é feita na issue #6.

## Enquadramento do problema

O projeto combina duas opções do escopo da disciplina, e as duas fazem parte da entrega:

- **Análise Exploratória de Dados**, que responde P1 a P5 e indica quais variáveis são mais relevantes para os modelos;
- **Aprendizagem Supervisionada – Classificação**, que responde P6. O rótulo é **"a primeira saída do aluno acontece no semestre seguinte"** (sim/não), e cada exemplo é um aluno em um semestre.

**Por que classificação, e não regressão:** a resposta que o modelo prevê é qualitativa (sai ou não sai no semestre seguinte), e problemas com resposta qualitativa são de classificação.

**Os três elementos para aplicar machine learning**, como visto em aula:

1. **Existe um padrão a ser observado?** É o que a análise exploratória verifica (P3 a P5).
2. **O padrão pode ser descrito por uma fórmula exata?** Não: a saída depende de muitos fatores ao mesmo tempo.
3. **Existem dados?** Sim: a trajetória semestral registrada no sistema acadêmico.

## Métricas técnicas e de negócio

A base é **desbalanceada**: a maior parte dos semestres não antecede uma saída. Um modelo que sempre responde "não sai" teria acurácia alta e não serviria para nada. Por isso, a escolha das métricas parte da pergunta de negócio.

**Pergunta de negócio:** para a instituição, o que é pior?

- **falso negativo:** deixar de apontar um semestre que antecede uma saída. O padrão que precede aquela saída passa despercebido;
- **falso positivo:** apontar um semestre que não antecede uma saída. A atenção se dilui em casos que não precisavam dela.

Como o objetivo é **compreender os padrões que antecedem as saídas**, deixar de identificá-los (falso negativo) é o erro mais custoso. Mas um modelo que aponta quase todos os semestres também não ensina nada (precisão muito baixa). Por isso o projeto busca **equilíbrio**, com atenção especial ao recall.

| Métrica | O que responde no projeto |
|---|---|
| Recall | Dos semestres que antecedem uma saída, quantos o modelo identifica |
| Precisão | Dos semestres que o modelo aponta, quantos realmente antecedem uma saída |
| F1 | Equilíbrio entre recall e precisão |
| ROC-AUC | Se o modelo ordena bem os casos com e sem saída, sem depender de um limiar |
| Acurácia | Quantas classificações acertou no geral. **Enganosa** aqui, por causa do desbalanceamento |

**Métrica de escolha do modelo (issue #13):** **F1 da classe positiva**, na validação cruzada do treino. Recall e precisão são reportados separadamente na leitura de negócio, e a ROC-AUC compara os modelos sem depender do limiar. Todo modelo é comparado com uma **linha de base** que sempre responde "não sai". *Decisão do grupo, registrada com o motivo em `docs/mentorias.md` (issue #17).*

## Dados

### A base

O projeto usa a **base acadêmica v7** (`Base_academica.csv`), uma extração do sistema acadêmico de uma instituição de ensino superior com a trajetória semestral dos alunos de 2009/1 a 2026/1. Cada linha é um aluno em um semestre e currículo. A base traz dados acadêmicos, de vínculo, sexo e ocorrências. Ela **não** contém matrícula, data de nascimento, dados financeiros nem dados socioeconômicos.

O significado de cada coluna está na `Legenda.md`, que acompanha a base.

### Coleta e avaliação dos dados

- **Fonte:** uma única fonte, a extração do sistema acadêmico feita para um trabalho de conclusão de curso (TCC), com acesso restrito. Nenhuma fonte externa foi ou será cruzada com a base. Para o foco da disciplina, que são os fundamentos de machine learning, uma fonte já tratada e documentada evita gastar o projeto em engenharia de dados.
- **Cobertura:** semestres de 2009/1 a 2026/1 e 12 códigos de curso (8 engenharias, 3 cursos superiores de tecnologia e 1 código de aluno especial, fora da graduação regular). A unidade de observação é aluno × semestre × currículo, e o mesmo aluno aparece em vários semestres.
- **Composição:** a base é formada por **turmas de ingresso** a partir de 2009/1, e não por todos os alunos de cada semestre. De 2009 a 2013 ela só tem alunos dos primeiros períodos, e o número de alunos por ano se estabiliza a partir de 2014.
- **Dois tipos de linha:** `ACADEMICA`, quando o aluno tem matrícula efetivada no semestre, e `OCORRENCIA`, quando não tem, mas há algum registro (uma saída, um trancamento, o currículo antigo de quem migrou). Frequência e disciplinas só existem nas linhas acadêmicas.
- **O que a base não tem, e por quê:** dados financeiros e socioeconômicos, porque o uso não foi autorizado, e identificadores pessoais (matrícula, data de nascimento), que não fazem parte da extração. As colunas `HANDLE*` são códigos internos, usados só para juntar os registros de um mesmo aluno.
- **Adequação às perguntas:** a base permite responder P1 a P6 com indicadores acadêmicos, de vínculo, sexo e ocorrências. Ela **não** permite avaliar o papel de fatores financeiros, socioeconômicos, familiares ou de saúde, nem o motivo declarado da saída.

### Definições usadas nas análises

Todas as análises usam as mesmas regras, implementadas em `src/eventos.py` e conferidas em `notebooks/03_evento_saida.ipynb` (issue #6).

- **Recorte:** só a graduação. O código de aluno especial (`GAE`), que fica fora da graduação regular, é excluído.
- **Evento de saída:** semestre em que o aluno tem registro de **desistência, abandono, cancelamento ou desligamento**. Não é o mesmo que evasão definitiva: parte dos alunos volta a estudar depois.
- **Não são evento de saída:** trancamento, transferência ou afastamento, afastamento sem ocorrência, prazo esgotado, rematrícula, falecimento, mudança de curso, migração de currículo, diplomação e reingresso.
- **Saída por troca:** quando o aluno muda de curso ou de currículo, o vínculo antigo pode receber um registro de saída no mesmo semestre em que ele continua estudando no vínculo novo. Esses registros **não** contam como evento de saída, desde que o aluno curse algum semestre depois. Se ele não cursa mais nenhum semestre, a troca não se concretizou e o registro conta como saída. No último semestre da base, em que não dá para ver o que vem depois, vale só o registro da troca.
- **Primeira saída:** o primeiro semestre do aluno com evento de saída.
- **Visão por aluno:** uma linha por aluno, com curso, turno e ingresso do **primeiro** semestre dele na base. Esses atributos mudam para quem troca de curso, por isso vale sempre o primeiro.
- **Visão aluno-semestre:** uma linha por aluno em cada semestre. Quando o aluno tem mais de uma linha no semestre (troca de curso ou de currículo), curso, turno e indicadores vêm da linha em que ele cursou o semestre.
- **Rótulo da modelagem:** "a primeira saída acontece no semestre seguinte" (sim/não), calculado para os semestres anteriores à primeira saída. O último semestre da base (2026/1) fica sem rótulo, porque o semestre seguinte não foi observado.
- **Premissa do rótulo:** dentro do período da base, não ter registro de saída no semestre seguinte é tratado como "não houve saída". Quase todos os alunos que não aparecem no semestre seguinte se diplomaram, voltam depois ou têm transferência/afastamento registrado, que não conta como saída (notebook 03, seção 8).
- **Rótulos provisórios:** no último semestre da base, a saída por troca é aceita sem que dê para ver se o aluno continuou. No semestre anterior, esses alunos têm rótulo 0, que seria 1 se a troca não tiver se concretizado. Essas 23 linhas ficam fora da modelagem (`notebooks/09_preparacao_modelagem.ipynb`, issue #12).

### Como obter

A base tem **acesso restrito** e **não vai para o GitHub**. Ela fica numa pasta compartilhada só com a equipe, por convite. Para ter acesso, peça à Karolina.

1. Baixe `Base_academica.csv` e `Legenda.md` para a pasta `data/` do repositório. O `.gitignore` impede que arquivos de `data/` e qualquer `.csv` sejam commitados.
2. Defina a variável de ambiente `BASE_CSV_PATH` com o caminho completo do CSV, como mostrado abaixo.

### Configurar `BASE_CSV_PATH`

**Windows (PowerShell)**

```powershell
# Só para a sessão atual do terminal:
$env:BASE_CSV_PATH = "C:\caminho\para\Projeto_C318\data\Base_academica.csv"

# Permanente para o seu usuário. Feche e abra o VS Code ou o Jupyter depois:
setx BASE_CSV_PATH "C:\caminho\para\Projeto_C318\data\Base_academica.csv"
```

**Linux / macOS**

```bash
# Só para a sessão atual do terminal:
export BASE_CSV_PATH="/caminho/para/Projeto_C318/data/Base_academica.csv"

# Permanente: acrescente a mesma linha ao ~/.bashrc ou ~/.zshrc e abra um novo terminal.
echo 'export BASE_CSV_PATH="/caminho/para/Projeto_C318/data/Base_academica.csv"' >> ~/.bashrc
```

### Carregar a base

Todos os notebooks leem a base pela mesma função:

```python
from src.dados import carregar_base

df = carregar_base()
```

A função lê o CSV no formato da v7 (separador `;`, UTF-8, vírgula decimal, datas `dd/mm/aa`) e converte as datas. Ela também cria `ANOSEMESTRE_ORD` e `INGRESSO_ORD`, que numeram os semestres de forma consecutiva (o semestre seguinte é sempre o valor + 1). Se a variável `BASE_CSV_PATH` não estiver definida, a função dá um erro explicando o que fazer.

Para conferir a instalação, rode `notebooks/00_carga_base.ipynb`: os totais devem bater com a ficha da `Legenda.md`.


## Metodologia

O projeto segue o fluxo de ciência de dados visto em aula:

```
Problema de negócio → Dados → Análise de dados → Preparação → Modelagem → Avaliação
```

A etapa de produção, que colocaria um modelo em uso, está fora do escopo.

| Etapa | O que é feito | Issues |
|---|---|---|
| Problema de negócio | Contexto, objetivos, perguntas, enquadramento e métricas (este README) | #4 |
| Dados | Carga única da base e conferência da legenda | #2, #3 |
| Análise de dados | Qualidade, definição do evento de saída, análise univariada, comparações entre grupos, trajetória e correlação | #5 a #11 |
| Preparação | Tabela aluno-semestre com rótulo, sem vazamento, e divisão treino/teste por aluno | #12 |
| Modelagem e avaliação | Comparação de modelos de classificação com validação cruzada e avaliação final no teste | #13 |
| Resultados e apresentação | Respostas às perguntas, conclusões, limitações e apresentação | #14, #15 |

O grupo não participou das sessões de mentoria. Em `docs/mentorias.md` (issue #17) estão o motivo, como cada dúvida da pauta do projeto foi resolvida e as decisões que mudaram o projeto, com data, motivo e issue.

### Ordem de execução dos notebooks

Com `BASE_CSV_PATH` configurado e as dependências do `requirements.txt` instaladas (as versões de pandas, numpy e scikit-learn são fixas para a divisão treino/teste sair igual), rode os notebooks nesta ordem, cada um do início ao fim. As figuras vão para `reports/figures/` e os conjuntos de treino e teste para `data/processed/` (fora do git).

| Ordem | Notebook | O que faz | Issue |
|---|---|---|---|
| 1 | `00_carga_base.ipynb` | Carrega a base e confere os totais com a legenda | #2 |
| 2 | `01_conferencia_legenda.ipynb` | Confere a legenda contra a base | #3 |
| 3 | `02_qualidade_dados.ipynb` | Nulos, tipos, domínios, coerência e cobertura (P1) | #5 |
| 4 | `03_evento_saida.ipynb` | Evento de saída, primeira saída, visões aluno e aluno-semestre, rótulo (P2) | #6 |
| 5 | `04_analise_univariada.ipynb` | Distribuição das variáveis (P1) | #7 |
| 6 | `05_saida_por_grupo.ipynb` | Saída por curso, turno, sexo e ingresso (P3) | #8 |
| 7 | `06_semestre_anterior_saida.ipynb` | Semestre anterior à primeira saída (P4) | #9 |
| 8 | `07_trajetoria.ipynb` | Trajetória antes da primeira saída (P5) | #10 |
| 9 | `08_correlacao.ipynb` | Correlação entre as variáveis numéricas | #11 |
| 10 | `09_preparacao_modelagem.ipynb` | Tabela de modelagem e divisão treino/teste por aluno | #12 |
| 11 | `10_comparacao_modelos.ipynb` | Comparação dos modelos de classificação (P6) | #13 |

Todos foram executados do início ao fim com a base v7 antes desta versão do README.

## Resultados

Uma subseção por pergunta de negócio. Todos os números saem das células executadas do notebook indicado em cada uma. Grupos com menos de 10 alunos não aparecem, nem por subtração.

### P1 – Distribuição da base e qualidade dos dados

Fontes: `notebooks/02_qualidade_dados.ipynb` (issue #5), `notebooks/03_evento_saida.ipynb` (issue #6) e `notebooks/04_analise_univariada.ipynb` (issue #7).

- **Tamanho:** sem o código de aluno especial, a graduação tem 59.032 linhas e 7.589 alunos, de 2009/1 a 2026/1, em 11 cursos. 75,2% das linhas são `ACADEMICA` e 24,8% são `OCORRENCIA`. Juntando as linhas de um mesmo aluno no mesmo semestre (trocas de curso e de currículo), são 48.173 aluno-semestres.
- **Perfil dos alunos** (primeiro semestre de cada um): GEC é o maior curso (24,6% dos alunos), seguido de GET (18,7%); 74,3% estudam em período integral e 25,7% à noite; 77,8% são do sexo masculino e 22,2% do feminino (que inclui um pequeno grupo sem sexo informado).
- **Composição no tempo:** na base completa, o número de alunos por semestre cresce até 2014 e depois oscila entre cerca de 1.200 e 2.100, porque a base é formada por turmas de ingresso a partir de 2009 e, até 2013, só tem alunos dos primeiros períodos.
- **Qualidade:** não há registro repetido, nenhuma perda na conversão de números e datas, e as flags de ocorrência batem com as datas. Os pontos de atenção são frequência vazia em 2.136 linhas acadêmicas (4,8%), CRE do semestre vazio em 1.965 (4,4%), status desconhecido em 19,2% das linhas e 21 linhas em que aprovadas, reprovadas e retiradas somam mais que as matriculadas. `APROVEIT` vazio vira zero, como diz a legenda, e frequência acima de 100% vira ausente.
- **Indicadores:** a mediana do CRE do semestre é 62,3; 47,4% das linhas acadêmicas com o dado têm pelo menos uma reprovação, e 87,2% não têm nenhuma disciplina com mais de 25% de faltas.

![Linhas e alunos por semestre na base completa](reports/figures/02_cobertura_semestre.png)

### P2 – Quantos alunos têm evento de saída, de que tipo, e quantos voltam

Fonte: `notebooks/03_evento_saida.ipynb` (issue #6).

- **Quantos:** 3.425 dos 7.589 alunos (45,1%) têm pelo menos um evento de saída na base. Os registros de saída feitos junto com uma troca de curso ou de currículo não contam (saída por troca, 110 aluno-semestres): em 79 o aluno continua estudando depois, e em 31, no último semestre da base, a continuidade é assumida porque ainda não dá para observá-la. Quando há troca e o aluno não cursa mais nenhum semestre, o registro conta como saída (123 aluno-semestres).
- **Tipo da primeira saída:** desistência 61,5%, cancelamento ou desligamento 20,7% e abandono 17,8%.
- **Quando:** 45,8% dos alunos com saída não têm, na base, o semestre imediatamente anterior à primeira saída; quase todos porque a primeira saída acontece já no primeiro semestre em que aparecem. Esses alunos não geram exemplo positivo na modelagem, que usa o semestre imediatamente anterior à saída. P4 e P5 têm critérios próprios, porque usam os últimos semestres *cursados* antes da saída, mesmo com uma lacuna no meio: P4 cobre 54,0% dos alunos com saída e P5, 25,6%.
- **Depois da saída:** 9,7% dos alunos com saída voltam a cursar algum semestre, 4,0% têm reingresso e 3,0% se diplomam depois. 176 alunos (2,3% dos alunos da base) têm mais de um semestre com saída. Por isso o projeto fala em **evento de saída**, e não em evasão definitiva.

![Alunos com a primeira saída registrada, por semestre](reports/figures/03_primeira_saida_por_semestre.png)

### P3 – Saída por curso, turno, sexo e período de ingresso

Fonte: `notebooks/05_saida_por_grupo.ipynb` (issue #8). Cada aluno conta uma vez, com curso, turno e ingresso do primeiro semestre.

- **Curso:** a proporção com evento de saída vai de 31,3% (GES) a 63,6% (TGT). Os três cursos superiores de tecnologia ficam acima de 60% (TAI 60,5%, TGT 63,6% e TRC 63,5%), e as engenharias, entre 31,3% e 51,7%.
- **Turno:** 52,2% no noturno, contra 42,7% no integral.
- **Sexo:** 46,4% no masculino, contra 40,8% no feminino (inclui não informado).
- **Ingresso:** 46,0% em 2009–2013, 51,0% em 2014–2018, 48,1% em 2019–2023 e 28,5% em 2024–2026. A última faixa está incompleta e teve menos tempo para registrar saídas, então o valor menor não indica melhora.
- **Tipo de saída:** a desistência é o tipo mais comum em quase todos os cursos com dados publicáveis; em GEL, cancelamento ou desligamento (42,0%) supera a desistência (39,1%).

O teste qui-quadrado deu p-valor abaixo de 0,001 nas quatro variáveis, mas é exploratório: as comparações não ajustam umas variáveis pelas outras (cursos têm tamanhos, turnos e anos de oferta diferentes).

![Proporção de alunos com evento de saída por curso](reports/figures/05_curso.png)

### P4 – Indicadores no semestre anterior à primeira saída

Fonte: `notebooks/06_semestre_anterior_saida.ipynb` (issue #9).

Comparamos o **último semestre cursado antes da primeira saída** com os semestres de **colegas do mesmo semestre e curso** que ainda não tinham tido saída naquele momento. A comparação vale para os 1.850 alunos com saída que cursaram pelo menos um semestre antes de sair e têm colegas no mesmo semestre e curso (54,0% dos alunos com saída). Dos demais, quase todos tiveram a primeira saída já no primeiro semestre em que aparecem na base; os outros não têm semestre cursado antes da saída ou não têm colegas no mesmo semestre e curso.

- **CRE do semestre:** mediana 21,3 antes da saída, contra 63,0 entre os colegas. Comparado com um colega, o aluno que depois sai tem 86% de chance de ter CRE estritamente menor (os empates são 0,4% das comparações).
- **CRE acumulado:** mediana 31,7 contra 60,8 (84% de chance de ser estritamente menor; empates abaixo de 0,1%).
- **Frequência:** mediana 85,0% contra 93,9% (76% de chance de ser estritamente menor; empates em 0,6%).
- **Disciplinas com mais de 25% de faltas:** pelo menos uma em 43,4% dos semestres antes da saída, contra 10,4% entre os colegas.
- **Reprovações:** pelo menos uma em 77,9% dos semestres antes da saída, contra 47,4%.
- **Retiradas de disciplina:** diferença pequena, 24,0% contra 17,0%.

O semestre que antecede a saída é marcado por **CRE baixo, frequência menor e mais reprovações** do que o dos colegas. Isso é associação, não causa: o semestre anterior pode já refletir o afastamento do aluno.

![Indicadores no semestre anterior à primeira saída](reports/figures/06_indicadores_semestre_anterior.png)

### P5 – Trajetória dos indicadores antes da primeira saída

Fonte: `notebooks/07_trajetoria.ipynb` (issue #10).

Acompanhamos os **três últimos semestres cursados antes da primeira saída** (t−3, t−2 e t−1) dos mesmos 876 alunos, que são os que cursaram pelo menos três semestres antes de sair (25,6% dos alunos com saída). Um semestre trancado ou sem matrícula no meio é pulado. A referência são semestres de alunos que nunca tiveram saída, **no mesmo período e curso** em que estava o grupo com saída em cada momento.

As medianas e os percentuais de reprovações e faltas usam só os semestres com CRE e frequência registrados: 862, 850 e 702 dos 876 alunos em t−3, t−2 e t−1. Os semestres sem esses registros aparecem como indicador próprio, no último item.

- **CRE do semestre (mediana):** 36,8 → 32,8 → 20,6. Na referência, fica entre 62,8 e 63,6.
- **CRE acumulado (mediana):** 41,9 → 41,8 → 38,3. Na referência, entre 61,0 e 61,5.
- **Frequência (mediana):** 88,3% → 85,5% → 81,7%. Na referência, entre 93,8% e 94,4%.
- **Reprovações (% dos semestres com notas que têm pelo menos uma):** 81,0% → 87,1% → 92,3%. Na referência, entre 46,9% e 48,2%.
- **Disciplinas com mais de 25% de faltas (% dos semestres com notas que têm pelo menos uma):** 28,5% → 39,8% → 54,6%. Na referência, entre 7,9% e 9,3%.
- **Semestre sem notas (pelo menos um destes campos ausente: CRE do semestre, CRE acumulado ou frequência):** 1,6% → 3,0% → 19,9%. Na referência, 1,0% nos três momentos. Em t−1, nenhum desses semestres tem frequência registrada e 94,3% não têm CRE do semestre. O aluno está matriculado, mas a mediana de disciplinas aprovadas é zero, e as reprovações aparecem como zero em todos eles (o campo vem preenchido com zero, então a base não mostra se houve reprovação).

A saída aparece como **processo**. Três semestres antes, quem vai sair já tem indicadores bem piores que os da referência, e eles continuam piorando até o último semestre, enquanto a referência fica estável. No CRE do semestre e nos semestres sem notas, a mudança mais forte acontece entre t−2 e t−1. Exigindo três semestres seguidos, sem trancamento no meio (588 alunos), o padrão se mantém: a mediana do CRE do semestre vai de 33,0 para 17,5. O mesmo acontece só com os 676 alunos que têm CRE e frequência registrados nos três momentos, isto é, o mesmo grupo em todos: o CRE do semestre vai de 34,9 para 20,6, e os semestres com disciplinas com mais de 25% de faltas, de 30,0% para 54,3%. Assim, o padrão de piora se mantém ao acompanhar o mesmo grupo de alunos nos três momentos. Isso é associação, não causa.

![Trajetória dos indicadores antes da primeira saída](reports/figures/07_trajetoria_indicadores.png)

### P6 – Modelos de classificação

Fontes: `notebooks/09_preparacao_modelagem.ipynb` (issue #12) e `notebooks/10_comparacao_modelos.ipynb` (issue #13).

**Preparação (#12):** a tabela de modelagem tem 39.886 aluno-semestres cursados de 5.693 alunos, dos quais 3,64% antecedem uma saída. São 34 variáveis sem informação do futuro (18 numéricas, 5 binárias e 11 de curso). A divisão é por aluno: treino com 31.908 exemplos e teste com 7.978, com 3,64% e 3,65% de positivos e nenhum aluno nos dois conjuntos.

**Comparação (#13):** quatro modelos, escolhidos pelo F1 da classe positiva na validação cruzada do treino, com cinco dobras por aluno. A imputação e a padronização ficam dentro do pipeline, e o teste só entra na avaliação final. A regressão logística e a árvore usam pesos de classe balanceados; o KNN não aceita pesos de classe.

| Modelo | Hiperparâmetros escolhidos | F1 na validação | F1 no treino | F1 no teste | Recall no teste | Precisão no teste | ROC-AUC no teste |
|---|---|---|---|---|---|---|---|
| Linha de base ("não sai") | — | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 | 0,500 |
| **Regressão logística** | C = 0,1 | **0,258** | 0,259 | **0,267** | 0,876 | 0,157 | **0,911** |
| Árvore de decisão | profundidade 3, mínimo de 100 por folha | 0,249 | 0,259 | 0,254 | 0,821 | 0,150 | 0,877 |
| KNN | k = 5 | 0,248 | 0,390 | 0,204 | 0,134 | 0,429 | 0,746 |

- **Modelo escolhido: regressão logística**, com o maior F1 na validação. No teste, de cada 100 semestres que antecedem uma saída, ela aponta cerca de 88; de cada 100 semestres que aponta, cerca de 16 antecedem uma saída de fato. A árvore fica perto dela.
- **Treino × teste:** na regressão logística e na árvore, o F1 do treino e o do teste são praticamente iguais. O KNN cai de 0,390 para 0,204 no F1 e de 0,973 para 0,746 na ROC-AUC, sinal de sobreajuste.
- **Grade de hiperparâmetros:** os valores escolhidos ficaram no limite da grade testada (C = 0,1, profundidade 3 com mínimo de 100 por folha, k = 5). Uma grade mais ampla poderia mudar um pouco os resultados.
- **Variáveis:** na regressão logística, os maiores coeficientes positivos (associados a maior escore de saída) são semestre sem notas, curso TGT, semestre anterior não cursado e disciplinas matriculadas; os maiores negativos são disciplinas aprovadas no semestre, curso GEE, período do curso e os cursos GET, GES e GEC. Na árvore, disciplinas aprovadas no semestre concentra 0,81 da importância, seguida da proporção de obrigatórias concluídas. O sinal positivo de disciplinas matriculadas deve ser lido junto com o de aprovadas: com o mesmo número de aprovadas, mais matrículas significam mais disciplinas sem aprovação. Indicadores correlacionados dividem o peso entre si (#11); por isso, o CRE do semestre fora dos maiores coeficientes não quer dizer que ele não se associe à saída (P4 e P5).

![Matrizes de confusão no teste](reports/figures/10_matrizes_confusao.png)

![Coeficientes da regressão logística e importância da árvore](reports/figures/10_importancia_variaveis.png)

São associações nesta base, não causas. O modelo não é um sistema de previsão para alunos reais: com precisão de 16%, a maior parte dos semestres apontados não antecede uma saída.

## Conclusões

### Para a instituição

1. **A saída é frequente e se concentra no começo.** 45,1% dos alunos da base têm pelo menos um evento de saída, e quase metade deles (45,8%) não tem na base o semestre imediatamente anterior à primeira saída, quase sempre porque sai já no primeiro semestre em que aparece. Para quase todo esse grupo, a base não tem histórico acadêmico antes da saída: o início do curso é o momento em que os registros menos ajudam a entender a saída.
2. **Para quem cursa antes de sair, a saída aparece como processo.** Três semestres antes, CRE, frequência e reprovações já são bem piores que os de colegas do mesmo período e curso, e pioram até o último semestre (P5). No semestre anterior à saída, a mediana do CRE do semestre é 21,3, contra 63,0 entre os colegas (P4). Esses sinais estão em dados que a instituição já registra.
3. **Matrícula sem notas é um sinal próprio.** No último semestre antes da saída, 19,9% dos alunos estão matriculados com pelo menos um destes campos ausente: CRE do semestre, CRE acumulado ou frequência, contra 1,0% na referência (P5).
4. **Há grupos com proporção maior de saída**, como os cursos superiores de tecnologia e o turno noturno (P3). As diferenças não são ajustadas umas pelas outras e não indicam causa.
5. **Evento de saída não é evasão definitiva:** cerca de 1 em cada 10 alunos com saída volta a cursar depois (P2).

### Técnicas

1. **As definições mudam os números.** Tratar como saída o registro feito junto com uma troca de curso contaria como evasão quem continuou estudando; por isso a saída por troca é separada, e as análises usam a visão aluno-semestre e a primeira saída.
2. **Dados desbalanceados:** só 3,64% dos aluno-semestres antecedem uma saída. A escolha do modelo usa F1 da classe positiva, recall e precisão, com uma linha de base que sempre responde "não sai", porque a acurácia seria enganosa.
3. **Sem vazamento:** a tabela de modelagem só usa informação disponível até o semestre, a divisão treino/teste é por aluno e a imputação dos ausentes é feita dentro do pipeline, só com o treino.
4. **Variáveis candidatas:** CRE do semestre, CRE acumulado, frequência, disciplinas com mais de 25% de faltas, reprovações e semestre sem notas são as que mais separam quem sai de quem não sai em P4 e P5. Na correlação de Spearman entre os indicadores (`notebooks/08_correlacao.ipynb`, issue #11), seis pares têm |ρ| ≥ 0,7. Os mais fortes são CRE acumulado × mediana acumulada das notas (0,961) e obrigatórias concluídas × período do curso (0,945), e CRE do semestre × disciplinas reprovadas no semestre chega a −0,837: são indicadores que carregam informação parecida e pedem cuidado ao interpretar os coeficientes dos modelos. Com a saída no semestre seguinte, nenhum indicador sozinho tem associação forte (a maior, em módulo, é de disciplinas aprovadas no semestre, −0,238).
5. **Modelos:** a regressão logística foi a escolhida (no teste, F1 de 0,267, recall de 0,876, precisão de 0,157 e ROC-AUC de 0,911) e supera com folga a linha de base. A precisão baixa mostra que os indicadores acadêmicos ajudam a separar os grupos, mas ainda apontam muitos semestres que não antecedem uma saída. A árvore fica próxima, e o KNN mostra sobreajuste (F1 de 0,390 no treino e 0,204 no teste). As variáveis que mais pesam (disciplinas aprovadas, semestre sem notas, semestre anterior não cursado e curso) são coerentes com o que P3 a P5 mostraram.

### Limitações

- **Evento de saída ≠ evasão definitiva:** parte dos alunos volta depois, e transferência ou afastamento não contam como saída, porque a base não diz se o aluno foi para outra instituição.
- **Sem dados financeiros e socioeconômicos:** o estudo só observa fatores acadêmicos, de vínculo, sexo e ocorrências. A literatura aponta esses fatores como relevantes; os resultados não permitem dizer que eles não importam.
- **Dados faltantes:** as linhas de ocorrência não têm frequência, disciplinas nem atividades; nas linhas acadêmicas, frequência e CRE do semestre estão vazios em cerca de 4 a 5% dos casos, sem motivo registrado.
- **Composição dos primeiros anos:** de 2009 a 2013 a base só tem alunos dos primeiros períodos.
- **Turmas recentes:** tiveram menos tempo de acompanhamento e, por isso, menos saídas registradas. As 23 linhas de rótulo provisório de 2025/2 ficam fora da modelagem.
- **Uma só instituição**, com cursos de tamanhos e idades diferentes; os resultados descrevem esta base.
- **Cobertura de P4, P5 e da modelagem:** 45,8% dos alunos com saída não têm na base o semestre imediatamente anterior à primeira saída (quase todos por sair no primeiro semestre em que aparecem) e não geram exemplo positivo na modelagem. P4 e P5 usam os últimos semestres cursados antes da saída e cobrem 54,0% (quem cursou pelo menos um semestre antes e tem colegas no mesmo semestre e curso) e 25,6% (quem cursou pelo menos três) dos alunos com saída.
- **Pontos sem confirmação da fonte:** o critério de reprovação em atividades complementares, o significado de `PERIODO = 0` fora do aluno especial e se estudos externos entram no `APROVEIT`.
- **Associação, não causa:** todas as comparações mostram o que aparece junto com a saída, não o que a provoca.


## Referências

BARBOSA, D.; CABRAL, L.; DWAN, F.; FEITAS, E.; MELLO, R. F. Previsão da evasão escolar através da análise de dados e aprendizagem de máquina: um estudo de caso. *In*: WORKSHOP DE APLICAÇÕES PRÁTICAS DE LEARNING ANALYTICS EM INSTITUIÇÕES DE ENSINO NO BRASIL (WAPLA), 2., 2023. **Anais** [...]. Porto Alegre: Sociedade Brasileira de Computação, 2023. p. 42-50. DOI: [10.5753/wapla.2023.236137](https://doi.org/10.5753/wapla.2023.236137).

CHAGAS, P. A.; GOMIDE, J. S.; SANTANA, L. E. A. S. Previsão do risco de evasão universitária utilizando aprendizado de máquina: características e dinâmica da evasão nos cursos de Engenharia da UFRJ-Macaé. **Revista Brasileira de Informática na Educação**, v. 33, p. 1226-1247, 2025. DOI: [10.5753/rbie.2025.5196](https://doi.org/10.5753/rbie.2025.5196).

TINTO, V. Dropout from higher education: a theoretical synthesis of recent research. **Review of Educational Research**, v. 45, n. 1, p. 89-125, 1975. DOI: [10.3102/00346543045001089](https://doi.org/10.3102/00346543045001089).

TINTO, V. **Leaving college**: rethinking the causes and cures of student attrition. 2. ed. Chicago: University of Chicago Press, 1993.

VILLAR, A.; ANDRADE, C. R. V. Supervised machine learning algorithms for predicting student dropout and academic success: a comparative study. **Discover Artificial Intelligence**, v. 4, n. 1, art. 2, 2024. DOI: [10.1007/s44163-023-00079-z](https://doi.org/10.1007/s44163-023-00079-z).

## Equipe

- Karolina Oliveira
- Sabrina Ramos Silveira
