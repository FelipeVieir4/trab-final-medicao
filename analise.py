"""Leitura, limpeza e estatísticas do survey (protocolo da Parte 1)."""
import math
import re

import numpy as np
import pandas as pd
from scipy import stats

DORA = {"Frequência de deploy", "Lead time", "Taxa de falha de mudança", "MTTR"}
PORTE_GRANDE = {"250–999", "1000+"}
EA = ["EA1", "EA2", "EA3", "EA4"]

# Menezes et al. (2024), SBQS: % de uso das métricas equivalentes (n = 145).
MENEZES = {
    "Lead time": 90.34,
    "Velocity/story points": 93.79,
    "Impedimentos/tarefas bloqueadas": 93.79,
    "WIP (trabalho em progresso)": 94.48,
    "Concluído vs. planejado": 73.79,
    "Cobertura de testes": 73.79,
    "Bugs/defeitos": 73.10,
    "Eficiência de fluxo": 77.93,
    "NPS/satisfação do cliente": 55.17,
}


def _codigo(coluna):
    if coluna.startswith("Carimbo"):
        return "ts"
    codigos = re.findall(r"\[([A-Z]+\d+)\]", coluna)
    return codigos[-1] if codigos else coluna


def ler_p3(valor):
    """Extrai anos de experiência de textos como '2,5', '3 anos' ou '1 ano'."""
    m = re.search(r"\d+(?:[.,]\d+)?", str(valor))
    return float(m.group().replace(",", ".")) if m else np.nan


def carregar(caminho):
    df = pd.read_csv(caminho, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.columns = [_codigo(c) for c in df.columns]
    df["data_hora"] = pd.to_datetime(
        df["ts"].str.replace(r"\s*GMT[+-]\d+", "", regex=True), format="%Y/%m/%d %I:%M:%S %p"
    )
    df["P3_anos"] = df["P3"].map(ler_p3)
    for c in EA + ["AT1"]:
        df[c + "_n"] = pd.to_numeric(df[c].str[:1], errors="coerce")
    return df


def limpar(df):
    """Aplica os descartes na ordem do protocolo. Retorna (válidas, funil)."""
    regras = [
        ("Sem consentimento (F1 ≠ Sim)", lambda d: d["F1"] != "Sim"),
        ("Aluno da disciplina (F2 = Sim)", lambda d: d["F2"] == "Sim"),
        ("Abandonou a triagem (F2 em branco)", lambda d: d["F2"] == ""),
        ("Não atua em desenvolvimento (F3 ≠ Sim)", lambda d: d["F3"] != "Sim"),
        ("Menos de 6 meses de experiência (P3 < 0,5)", lambda d: ~(d["P3_anos"] >= 0.5)),
        ("Errou a pergunta de atenção (AT1 ≠ 2)", lambda d: d["AT1_n"] != 2),
    ]
    funil = [("Respostas recebidas", len(df))]
    resto = df
    for motivo, regra in regras:
        fora = regra(resto)
        funil.append((motivo, int(fora.sum())))
        resto = resto[~fora]
    respostas = [c for c in df.columns if c not in ("ts", "data_hora")]
    dup = resto.duplicated(subset=respostas, keep="first")
    funil.append(("Duplicata exata (mesmas respostas)", int(dup.sum())))
    resto = resto[~dup].copy()
    funil.append(("Respostas válidas", len(resto)))

    resto["metricas"] = resto["U1"].map(lambda s: [m for m in s.split(";") if m])
    resto["usa_dora"] = resto["metricas"].map(lambda ms: bool(DORA & set(ms)))
    resto["porte_grupo"] = np.where(resto["P4"].isin(PORTE_GRANDE), "250+", "até 249")
    resto["M3"] = resto[[c + "_n" for c in EA]].mean(axis=1)
    resto["exp_faixa"] = pd.cut(
        resto["P3_anos"], [0, 2, 5, np.inf], labels=["até 2 anos", "2 a 5 anos", "mais de 5 anos"],
        right=True, include_lowest=True,
    ).astype(str)
    return resto, pd.DataFrame(funil, columns=["Etapa", "Respostas"])


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan, np.nan)
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (p, centro - meia, centro + meia)


def margem(n, p=0.5, z=1.96):
    return z * math.sqrt(p * (1 - p) / n) if n else np.nan


def uso_metricas(valid):
    n = len(valid)
    todas = pd.Series([m for ms in valid["metricas"] for m in ms])
    linhas = []
    for metrica, k in todas.value_counts().items():
        p, lo, hi = wilson(k, n)
        linhas.append({
            "Métrica": metrica, "n": int(k), "%": 100 * p,
            "IC95% inf": 100 * lo, "IC95% sup": 100 * hi,
            "Margem (± p.p.)": 100 * margem(n, p),
            "Menezes et al. (%)": MENEZES.get(metrica, np.nan),
        })
    return pd.DataFrame(linhas)


def teste_qp1(valid):
    tab = pd.crosstab(valid["porte_grupo"], valid["usa_dora"].map({True: "Usa DORA", False: "Não usa"}))
    if tab.shape != (2, 2):
        return {"tabela": tab, "erro": "É preciso ter os dois portes e os dois tipos de resposta."}
    esperado = stats.contingency.expected_freq(tab.values)
    chi2, p_chi, _, _ = stats.chi2_contingency(tab.values, correction=False)
    phi = math.sqrt(chi2 / tab.values.sum())
    if (esperado < 5).any():
        _, p = stats.fisher_exact(tab.values)
        teste = "Teste exato de Fisher (há frequência esperada < 5)"
    else:
        p = p_chi
        teste = f"χ² de independência (χ² = {chi2:.2f}, gl = 1)"
    return {"tabela": tab, "esperado": esperado, "teste": teste, "p": p, "efeito": phi,
            "efeito_nome": "φ (phi)"}


def teste_qp2(valid):
    sim = valid.loc[valid["U4"] == "Sim", "M3"]
    nao = valid.loc[valid["U4"] == "Não", "M3"]
    nao_sei = int((valid["U4"] == "Não sei").sum())
    if len(sim) == 0 or len(nao) == 0:
        return {"erro": "É preciso ter respostas Sim e Não em U4.", "nao_sei": nao_sei}
    u, p = stats.mannwhitneyu(sim, nao, alternative="two-sided")
    r = 2 * u / (len(sim) * len(nao)) - 1  # > 0: grupo Sim com escores maiores
    return {"teste": f"Mann-Whitney U (U = {u:.1f})", "p": p, "efeito": r,
            "efeito_nome": "r rank-bisserial", "n_sim": len(sim), "n_nao": len(nao),
            "med_sim": sim.median(), "med_nao": nao.median(), "nao_sei": nao_sei}


def holm(pvalores):
    """Correção de Holm-Bonferroni; mantém a ordem original."""
    m = len(pvalores)
    ordem = np.argsort(pvalores)
    ajust = np.empty(m)
    atual = 0.0
    for i, idx in enumerate(ordem):
        atual = max(atual, min(1.0, (m - i) * pvalores[idx]))
        ajust[idx] = atual
    return list(ajust)


def cronbach(itens):
    itens = itens.dropna()
    k = itens.shape[1]
    var_total = itens.sum(axis=1).var(ddof=1)
    if k < 2 or var_total == 0:
        return np.nan
    return k / (k - 1) * (1 - itens.var(ddof=1).sum() / var_total)


def cronbach_sem_item(itens):
    return {c: cronbach(itens.drop(columns=c)) for c in itens.columns}


def agrupar_pequenos(serie, minimo=5):
    """Junta categorias com menos de `minimo` respostas (protocolo: não mostrar n < 5)."""
    cont = serie.value_counts()
    pequenas = cont[cont < minimo].index
    return serie.where(~serie.isin(pequenas), f"Outros (n < {minimo} cada)")
