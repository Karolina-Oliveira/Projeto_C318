"""Preparação da base para a modelagem (issue #12, P6).

Uso na issue #13:

    from src.preparacao import preparar_conjuntos, preprocessador
    c = preparar_conjuntos()
    modelo = Pipeline([("prep", preprocessador()), ("clf", LogisticRegression(...))])
    GroupKFold(...).split(c.X_treino, c.y_treino, groups=c.grupos_treino)

Unidade
-------
Aluno-semestre **cursado** (TEM_ACADEMICA = 1) da graduação, anterior à primeira
saída e com o semestre seguinte observado (o último semestre da base fica fora,
porque não tem rótulo). Semestres sem linha ACADEMICA não viram exemplos: não há
indicador acadêmico neles. Eles entram como histórico do aluno
(SEMESTRE_ANTERIOR_NAO_CURSADO, N_TRANCAMENTOS_ANTERIORES).

Rótulo
------
SAIDA_SEMESTRE_SEGUINTE (src/eventos.py): 1 se a primeira saída do aluno
acontece no semestre seguinte, 0 se não.

Rótulos provisórios: no último semestre da base a continuidade de uma saída por
troca é assumida (ver src/eventos.py). O semestre anterior desses alunos tem
rótulo 0, mas seria 1 se a troca não se concretizou. Essas linhas ficam fora da
modelagem (ROTULO_PROVISORIO).

Sem vazamento
-------------
As variáveis usam só o que se sabe ao fim do semestre atual: os indicadores do
próprio semestre e o histórico dos semestres **anteriores**. Ficam fora as flags
e datas de ocorrência do semestre, as datas de saída, o status do aluno, a
contagem de ocorrências, identificadores, ANOSEMESTRE, INGRESSO e as colunas sem
variação apontadas na issue #5.

Nulos
-----
Seguem as decisões da issue #5 (frequência acima de 100 vira ausente; APROVEIT
vazio vira 0). Os demais ficam ausentes na tabela e são imputados pela mediana
**dentro do pipeline** (preprocessador), com a mediana calculada só no treino.
SEM_NOTAS marca os semestres sem CRE ou frequência, para o modelo não perder
essa informação na imputação.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.comparacao import preparar_indicadores
from src.dados import carregar_base
from src.eventos import (
    FLAGS_TROCA, consolidar_aluno_semestre, filtrar_graduacao, marcar_evento_saida, marcar_saida_semestre_seguinte,
)


ROTULO = "SAIDA_SEMESTRE_SEGUINTE"
GRUPO = "HANDLEALUNO"
RANDOM_STATE = 42
PASTA_SAIDA = Path(__file__).resolve().parent.parent / "data" / "processed"

# Variável: (descrição, tratamento). Ordem = ordem das colunas de X.
NUMERICAS = {
    "CRENOSEMESTRE": ("CRE do semestre (0 a 100)", "ausente → mediana do treino"),
    "CREATESEMESTRE": ("CRE acumulado até o semestre", "ausente → mediana do treino"),
    "MEDIANAATESEMESTRE": ("Mediana das notas até o semestre", "ausente → mediana do treino"),
    "IA04_01": ("Frequência no semestre (%)", "acima de 100 ou ausente → mediana do treino"),
    "IA04_02": ("Disciplinas com mais de 25% de faltas", "ausente → mediana do treino"),
    "IA75_04": ("Disciplinas matriculadas no semestre", "sem ausentes"),
    "IA75_03": ("Disciplinas aprovadas no semestre", "sem ausentes"),
    "IA34_03": ("Disciplinas reprovadas no semestre", "sem ausentes"),
    "IA65_03": ("Disciplinas retiradas no semestre", "sem ausentes"),
    "PROPORCAO_CONCLUIDA": ("Obrigatórias concluídas / obrigatórias da grade (IA75_02 / IA75_01)",
                            "grade zero ou ausente → mediana do treino"),
    "IA75_05": ("Obrigatórias previstas na grade para o período", "sem ausentes"),
    "ATIVCOMPL_MATRICULADAS": ("Atividades complementares matriculadas", "sem ausentes"),
    "ATIVCOMPL_APROVADAS": ("Atividades complementares aprovadas", "sem ausentes"),
    "ATIVCOMPL_REPROVADAS": ("Atividades complementares reprovadas", "sem ausentes"),
    "PERIODO": ("Período do curso", "ausente → mediana do treino"),
    "APROVEIT": ("Semestres aproveitados", "vazio → 0 (issue #5)"),
    "N_SEMESTRES_CURSADOS_ANTES": ("Semestres cursados antes do atual", "calculado; sem ausentes"),
    "N_TRANCAMENTOS_ANTERIORES": ("Semestres anteriores com trancamento", "calculado; sem ausentes"),
}
BINARIAS = {
    "SEM_NOTAS": ("1 se o semestre não tem CRE do semestre, CRE acumulado ou frequência", "calculado"),
    "SEMESTRE_ANTERIOR_NAO_CURSADO": ("1 se o aluno já tinha cursado antes e não cursou o semestre anterior",
                                      "calculado"),
    "TROCA_ANTERIOR": ("1 se houve mudança de curso ou migração de currículo em semestre anterior", "calculado"),
    "TURNO_NOTURNO": ("1 se o turno do semestre é noturno", "calculado"),
    "SEXO_M": ("1 se o sexo é M; 0 para F e para não informado", "não informado junto com F (grupo pequeno)"),
}
PREFIXO_CURSO = "CURSO_"

# Colunas da base que não podem entrar em X (conferido em conferir_sem_vazamento).
PROIBIDAS_EXATAS = {
    "STATUSALUNO", "CODIGOSTATUSALUNO", "QUANTIDADEOCORRENCIAS", "QTDOCORRENCIASSEMDATA", "MATRICULAEFETIVADA",
    "ANOSEMESTRE", "ANOSEMESTRE_ORD", "INGRESSO", "INGRESSO_ORD", "ORIGEMREGISTRO", "TIPO_SAIDA",
    "EVENTO_SAIDA", "EVENTO_SAIDA_BRUTO", "SAIDA_POR_TROCA", "TROCA_NO_SEMESTRE", "PRIMEIRA_SAIDA_ORD",
    "ANTES_PRIMEIRA_SAIDA", "N_LINHAS", ROTULO,
}
PREFIXOS_PROIBIDOS = ("HANDLE", "TEVE", "DATA")


@dataclass
class Conjuntos:
    """Conjuntos de treino e teste. grupos_* identificam o aluno (uso interno, nunca exibir)."""
    X_treino: pd.DataFrame
    X_teste: pd.DataFrame
    y_treino: pd.Series
    y_teste: pd.Series
    grupos_treino: pd.Series
    grupos_teste: pd.Series


def colunas_x(cursos) -> list[str]:
    return [*NUMERICAS, *BINARIAS, *[PREFIXO_CURSO + c for c in sorted(cursos)]]


def visao_aluno_semestre(base: pd.DataFrame | None = None) -> pd.DataFrame:
    """Visão aluno-semestre da graduação com rótulo e tratamento da issue #5."""
    base = carregar_base() if base is None else base
    return preparar_indicadores(
        marcar_saida_semestre_seguinte(consolidar_aluno_semestre(marcar_evento_saida(filtrar_graduacao(base))))
    )


def marcar_rotulos_provisorios(aluno_semestre: pd.DataFrame) -> pd.Series:
    """True no semestre anterior ao último da base, para alunos com saída por troca no último
    semestre (continuidade assumida, não observada)."""
    ultimo = aluno_semestre["ANOSEMESTRE_ORD"].max()
    troca_no_ultimo = aluno_semestre.loc[
        (aluno_semestre["ANOSEMESTRE_ORD"] == ultimo) & (aluno_semestre["SAIDA_POR_TROCA"] == 1), GRUPO
    ]
    return (
        (aluno_semestre["ANOSEMESTRE_ORD"] == ultimo - 1)
        & aluno_semestre[GRUPO].isin(troca_no_ultimo)
        & aluno_semestre[ROTULO].notna()
    )


def historico_anterior(aluno_semestre: pd.DataFrame) -> pd.DataFrame:
    """Variáveis de histórico calculadas só com semestres anteriores ao atual."""
    d = aluno_semestre.sort_values([GRUPO, "ANOSEMESTRE_ORD"])
    cursado = d["TEM_ACADEMICA"].eq(1).astype(int)
    trancamento = d["TEVETRANCAMENTO"].eq(1).astype(int)
    troca = d[list(FLAGS_TROCA)].eq(1).any(axis=1).astype(int)
    # Soma acumulada até o semestre anterior: acumulado até o atual menos o próprio semestre.
    n_cursados_antes = cursado.groupby(d[GRUPO]).cumsum() - cursado
    n_trancamentos = trancamento.groupby(d[GRUPO]).cumsum() - trancamento
    troca_antes = (troca.groupby(d[GRUPO]).cumsum() - troca).gt(0).astype(int)
    cursados = pd.MultiIndex.from_frame(d.loc[cursado.eq(1), [GRUPO, "ANOSEMESTRE_ORD"]])
    anterior = pd.MultiIndex.from_arrays([d[GRUPO], d["ANOSEMESTRE_ORD"] - 1])
    anterior_cursado = anterior.isin(cursados)
    nao_cursado = (n_cursados_antes.gt(0) & ~anterior_cursado).astype(int)
    return pd.DataFrame({
        "N_SEMESTRES_CURSADOS_ANTES": n_cursados_antes,
        "N_TRANCAMENTOS_ANTERIORES": n_trancamentos,
        "TROCA_ANTERIOR": troca_antes,
        "SEMESTRE_ANTERIOR_NAO_CURSADO": nao_cursado,
    }, index=d.index).reindex(aluno_semestre.index)


def montar_tabela(aluno_semestre: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por exemplo, com GRUPO, ANOSEMESTRE_ORD, ROTULO_PROVISORIO, o rótulo e as colunas de X.

    Inclui as linhas de rótulo provisório (marcadas); preparar_conjuntos() as tira.
    """
    a = aluno_semestre.join(historico_anterior(aluno_semestre))
    a["ROTULO_PROVISORIO"] = marcar_rotulos_provisorios(aluno_semestre)
    a = a.loc[(a["TEM_ACADEMICA"] == 1) & a[ROTULO].notna()].copy()

    a["APROVEIT"] = a["APROVEIT"].fillna(0)
    a["PROPORCAO_CONCLUIDA"] = a["IA75_02"] / a["IA75_01"].where(a["IA75_01"] > 0)
    a["SEM_NOTAS"] = a[["CRENOSEMESTRE", "CREATESEMESTRE", "IA04_01"]].isna().any(axis=1).astype(int)
    a["TURNO_NOTURNO"] = a["TURNO"].eq("Noturno").astype(int)
    a["SEXO_M"] = a["SEXO"].eq("M").fillna(False).astype(int)
    cursos = sorted(a["SIGLACURSO"].dropna().unique())
    for curso in cursos:
        a[PREFIXO_CURSO + curso] = a["SIGLACURSO"].eq(curso).astype(int)

    tabela = a[[GRUPO, "ANOSEMESTRE_ORD", "ROTULO_PROVISORIO", ROTULO, *colunas_x(cursos)]].copy()
    tabela[ROTULO] = tabela[ROTULO].astype(int)
    tabela[list(NUMERICAS)] = tabela[list(NUMERICAS)].astype(float)
    return tabela.reset_index(drop=True)


def conferir_sem_vazamento(X: pd.DataFrame) -> None:
    """Falha se alguma coluna proibida (desfecho, status, identificador, data, flag) estiver em X."""
    proibidas = [c for c in X.columns if c in PROIBIDAS_EXATAS or c.startswith(PREFIXOS_PROIBIDOS)]
    assert not proibidas, f"Colunas que vazam informação ou identificam o aluno: {proibidas}"


def dividir(tabela: pd.DataFrame, proporcao_teste: float = 0.2, random_state: int = RANDOM_STATE) -> Conjuntos:
    """Divisão treino/teste por aluno, com estratificação aproximada do rótulo.

    Usa a primeira dobra de StratifiedGroupKFold como teste: como GroupShuffleSplit, nenhum
    aluno fica nos dois conjuntos, e a proporção de positivos fica parecida nos dois.

    proporcao_teste precisa ser 1/k com k inteiro de 2 em diante (0,5; 0,25; 0,2; 0,1...),
    porque o teste é uma das k dobras. Outros valores geram erro, em vez de uma proporção
    diferente da pedida. 1/k é a proporção nominal: como cada aluno fica inteiro em uma dobra
    e os alunos têm números diferentes de semestres, a proporção efetiva de exemplos no teste
    pode ficar um pouco acima ou abaixo (o notebook 09 mostra o valor obtido).
    A divisão exata depende da versão do scikit-learn (requirements.txt).
    """
    if not 0 < proporcao_teste <= 0.5:
        raise ValueError(f"proporcao_teste deve estar entre 0 e 0,5; recebido {proporcao_teste}.")
    n_dobras = round(1 / proporcao_teste)
    if abs(n_dobras * proporcao_teste - 1) > 1e-9:
        raise ValueError(f"proporcao_teste deve ser 1/k com k inteiro (0,5; 0,25; 0,2; 0,1...); "
                         f"recebido {proporcao_teste}, que daria {1 / n_dobras:.0%} no teste.")
    divisor = StratifiedGroupKFold(n_splits=n_dobras, shuffle=True, random_state=random_state)
    treino, teste = next(divisor.split(tabela, tabela[ROTULO], groups=tabela[GRUPO]))
    X = tabela.drop(columns=[GRUPO, "ANOSEMESTRE_ORD", "ROTULO_PROVISORIO", ROTULO])
    conferir_sem_vazamento(X)
    conjuntos = Conjuntos(
        X_treino=X.iloc[treino].reset_index(drop=True),
        X_teste=X.iloc[teste].reset_index(drop=True),
        y_treino=tabela[ROTULO].iloc[treino].reset_index(drop=True),
        y_teste=tabela[ROTULO].iloc[teste].reset_index(drop=True),
        grupos_treino=tabela[GRUPO].iloc[treino].reset_index(drop=True),
        grupos_teste=tabela[GRUPO].iloc[teste].reset_index(drop=True),
    )
    assert not set(conjuntos.grupos_treino) & set(conjuntos.grupos_teste)
    return conjuntos


def preparar_conjuntos(base: pd.DataFrame | None = None, salvar: bool = True,
                       proporcao_teste: float = 0.2, random_state: int = RANDOM_STATE) -> Conjuntos:
    """Carrega a base, monta a tabela, tira os rótulos provisórios e divide por aluno.

    Com salvar=True grava os conjuntos em data/processed/ (fora do git).
    """
    tabela = montar_tabela(visao_aluno_semestre(base))
    tabela = tabela.loc[~tabela["ROTULO_PROVISORIO"]].reset_index(drop=True)
    conjuntos = dividir(tabela, proporcao_teste, random_state)
    if salvar:
        PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
        for nome in ["X_treino", "X_teste"]:
            getattr(conjuntos, nome).to_parquet(PASTA_SAIDA / f"{nome}.parquet", index=False)
        for nome in ["y_treino", "y_teste", "grupos_treino", "grupos_teste"]:
            getattr(conjuntos, nome).to_frame().to_parquet(PASTA_SAIDA / f"{nome}.parquet", index=False)
    return conjuntos


def preprocessador(escalar: bool = True) -> ColumnTransformer:
    """Imputa as numéricas pela mediana (calculada no ajuste, ou seja, só no treino) e, se
    escalar=True, padroniza (para regressão logística e KNN). Binárias e cursos passam direto.

    Use sempre dentro de um Pipeline, para a validação cruzada não vazar informação.
    """
    passos = [("imputar", SimpleImputer(strategy="median"))]
    if escalar:
        passos.append(("padronizar", StandardScaler()))
    return ColumnTransformer(
        [("numericas", Pipeline(passos), list(NUMERICAS))],
        remainder="passthrough",
        verbose_feature_names_out=False,
    )


def descricao_variaveis(cursos) -> pd.DataFrame:
    """Tabela com nome, tipo, descrição e tratamento de cada coluna de X."""
    linhas = [{"variável": c, "tipo": "numérica", "descrição": d, "tratamento": t} for c, (d, t) in NUMERICAS.items()]
    linhas += [{"variável": c, "tipo": "binária", "descrição": d, "tratamento": t} for c, (d, t) in BINARIAS.items()]
    linhas += [{"variável": PREFIXO_CURSO + c, "tipo": "binária (one-hot)", "descrição": f"1 se o curso do semestre é {c}",
                "tratamento": "one-hot de SIGLACURSO"} for c in sorted(cursos)]
    return pd.DataFrame(linhas)
