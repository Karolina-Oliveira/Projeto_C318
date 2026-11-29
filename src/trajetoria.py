"""Trajetória dos indicadores nos semestres que antecedem a primeira saída (issue #10, P5).

Regras:
- Momentos: t−1 é o último semestre cursado (linha ACADEMICA) antes da
  primeira saída, t−2 o penúltimo e t−3 o antepenúltimo. Um semestre sem linha
  ACADEMICA no meio (trancamento, por exemplo) é pulado, como no notebook 06.
  Com consecutivos=True, os três têm de ser os semestres de calendário
  imediatamente anteriores à saída (análise de sensibilidade).
- Mesmos alunos nos três momentos: só entra quem tem os três semestres. Assim
  a curva não muda porque o grupo mudou de um momento para o outro.
- Referência: semestres ACADEMICA de alunos que nunca tiveram evento de saída
  na base, no mesmo período do curso (PERIODO) e no mesmo curso. Em cada
  momento, cada célula período × curso pesa na referência o mesmo que pesa no
  grupo com saída.
"""

import numpy as np
import pandas as pd

from src.comparacao import quantil_ponderado


CELULA_PERIODO = ["PERIODO", "SIGLACURSO"]
MOMENTOS = {3: "t−3", 2: "t−2", 1: "t−1"}


def semestres_antes_da_saida(aluno_semestre: pd.DataFrame, n: int = 3, consecutivos: bool = False) -> pd.DataFrame:
    """Os n últimos semestres cursados antes da primeira saída, só de alunos que têm os n.

    Espera a saída de marcar_saida_semestre_seguinte(). Acrescenta MOMENTO
    (1 = t−1, o último semestre cursado antes da saída; n = o mais antigo).
    """
    cursados = aluno_semestre.loc[
        (aluno_semestre["TEM_ACADEMICA"] == 1)
        & (aluno_semestre["ANTES_PRIMEIRA_SAIDA"] == 1)
        & aluno_semestre["PRIMEIRA_SAIDA_ORD"].notna()
    ].sort_values(["HANDLEALUNO", "ANOSEMESTRE_ORD"])
    cursados = cursados.assign(MOMENTO=cursados.groupby("HANDLEALUNO").cumcount(ascending=False) + 1)
    selecionados = cursados.loc[cursados["MOMENTO"] <= n]
    if consecutivos:
        distancia = selecionados["PRIMEIRA_SAIDA_ORD"] - selecionados["ANOSEMESTRE_ORD"]
        selecionados = selecionados.loc[distancia == selecionados["MOMENTO"]]
    completos = selecionados.groupby("HANDLEALUNO")["MOMENTO"].transform("size") == n
    return selecionados.loc[completos].reset_index(drop=True)


def semestres_de_referencia(aluno_semestre: pd.DataFrame) -> pd.DataFrame:
    """Semestres cursados por alunos que nunca tiveram evento de saída na base."""
    return aluno_semestre.loc[
        (aluno_semestre["TEM_ACADEMICA"] == 1) & aluno_semestre["PRIMEIRA_SAIDA_ORD"].isna()
    ].reset_index(drop=True)


def manter_com_referencia(trajetoria: pd.DataFrame, referencia: pd.DataFrame) -> pd.DataFrame:
    """Tira os alunos que, em algum momento, não têm período informado ou não têm
    semestre de referência no mesmo período e curso."""
    celulas_ref = pd.MultiIndex.from_frame(referencia[CELULA_PERIODO].dropna()).unique()
    tem_celula = pd.MultiIndex.from_frame(trajetoria[CELULA_PERIODO]).isin(celulas_ref)
    tem_celula = tem_celula & trajetoria["PERIODO"].notna().to_numpy()
    ok = pd.Series(tem_celula, index=trajetoria.index).groupby(trajetoria["HANDLEALUNO"]).transform("all")
    return trajetoria.loc[ok].reset_index(drop=True)


def _alinhar(saida_momento, referencia, coluna):
    """Linhas com a variável preenchida, só em células presentes nos dois grupos, e
    o peso de cada semestre de referência (alunos com saída / semestres de referência na célula)."""
    s = saida_momento.loc[saida_momento[coluna].notna()]
    r = referencia.loc[referencia[coluna].notna() & referencia["PERIODO"].notna()]
    n_s = s.groupby(CELULA_PERIODO).size()
    n_r = r.groupby(CELULA_PERIODO).size()
    celulas = n_s.index.intersection(n_r.index)
    s = s.loc[pd.MultiIndex.from_frame(s[CELULA_PERIODO]).isin(celulas)]
    r = r.loc[pd.MultiIndex.from_frame(r[CELULA_PERIODO]).isin(celulas)]
    peso = (n_s / n_r).reindex(pd.MultiIndex.from_frame(r[CELULA_PERIODO])).to_numpy()
    return s, r.assign(GRUPO_PESO=peso)


def resumo_trajetoria(trajetoria: pd.DataFrame, referencia: pd.DataFrame, colunas) -> pd.DataFrame:
    """Uma linha por indicador, momento e grupo: n, média, quartis e % com valor >= 1.

    No grupo com saída, n conta alunos; na referência, semestres.
    """
    linhas = []
    for coluna in colunas:
        for momento, rotulo in MOMENTOS.items():
            s, r = _alinhar(trajetoria.loc[trajetoria["MOMENTO"] == momento], referencia, coluna)
            if s.empty:
                continue
            for grupo, dados, pesos in [
                ("Com saída", s, np.ones(len(s))),
                ("Referência sem saída", r, r["GRUPO_PESO"].to_numpy()),
            ]:
                valores = dados[coluna].to_numpy(dtype=float)
                ao_menos_um = valores >= 1
                linhas.append({
                    "indicador": coluna,
                    "momento": rotulo,
                    "grupo": grupo,
                    "n": len(dados),
                    "média": np.average(valores, weights=pesos),
                    "Q1": quantil_ponderado(valores, pesos, 0.25),
                    "mediana": quantil_ponderado(valores, pesos, 0.5),
                    "Q3": quantil_ponderado(valores, pesos, 0.75),
                    "% com pelo menos 1": np.average(ao_menos_um, weights=pesos) * 100,
                    "alunos com pelo menos 1": dados.loc[ao_menos_um, "HANDLEALUNO"].nunique(),
                    "alunos com 0": dados.loc[~ao_menos_um, "HANDLEALUNO"].nunique(),
                })
    return pd.DataFrame(linhas)


def ocultar_percentuais_pequenos(resumo: pd.DataFrame, limite: int = 10) -> pd.DataFrame:
    """Apaga o "% com pelo menos 1" quando o numerador ou o complemento tem de 1 a
    limite - 1 alunos: o percentual vezes o n permitiria recuperar o grupo pequeno."""
    pequeno = resumo[["alunos com pelo menos 1", "alunos com 0"]].apply(lambda c: c.between(1, limite - 1)).any(axis=1)
    return resumo.assign(**{"% com pelo menos 1": resumo["% com pelo menos 1"].mask(pequeno)})
