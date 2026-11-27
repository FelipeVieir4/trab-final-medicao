import math

import pandas as pd
import pytest

import analise


@pytest.fixture(scope="module")
def dados():
    return analise.limpar(analise.carregar("data/respostas.csv"))


def test_funil_bate_com_contagem_manual(dados):
    valid, funil = dados
    etapas = dict(zip(funil["Etapa"], funil["Respostas"]))
    assert etapas["Respostas recebidas"] == 32
    assert etapas["Aluno da disciplina (F2 = Sim)"] == 2
    assert etapas["Abandonou a triagem (F2 em branco)"] == 1
    assert etapas["Não atua em desenvolvimento (F3 ≠ Sim)"] == 4
    assert etapas["Errou a pergunta de atenção (AT1 ≠ 2)"] == 5
    assert etapas["Duplicata exata (mesmas respostas)"] == 1
    assert len(valid) == etapas["Respostas válidas"] == 19


@pytest.mark.parametrize("texto,anos", [("2,5", 2.5), ("3 anos", 3.0), ("1 ano", 1.0), ("0.5", 0.5), ("", None)])
def test_ler_p3(texto, anos):
    valor = analise.ler_p3(texto)
    assert (math.isnan(valor) if anos is None else valor == anos)


def test_wilson_valor_conhecido():
    p, lo, hi = analise.wilson(5, 10)
    assert p == 0.5 and lo == pytest.approx(0.2366, abs=1e-4) and hi == pytest.approx(0.7634, abs=1e-4)


def test_margem_do_protocolo():
    assert analise.margem(50) == pytest.approx(0.1386, abs=1e-4)


def test_holm():
    assert analise.holm([0.01, 0.04]) == pytest.approx([0.02, 0.04])
    assert analise.holm([0.04, 0.03]) == pytest.approx([0.06, 0.06])


def test_cronbach_itens_iguais_da_1():
    itens = pd.DataFrame({"a": [1, 2, 3, 4], "b": [1, 2, 3, 4]})
    assert analise.cronbach(itens) == pytest.approx(1.0)


def test_testes_rodam_nos_dados(dados):
    valid, _ = dados
    q1 = analise.teste_qp1(valid)
    q2 = analise.teste_qp2(valid)
    assert 0 <= q1["p"] <= 1 and 0 <= q2["p"] <= 1
    assert q2["n_sim"] + q2["n_nao"] + q2["nao_sei"] == len(valid)


def test_dashboard_roda_sem_erro():
    from streamlit.testing.v1 import AppTest
    with open("app.py", encoding="utf-8") as f:
        compile(f.read(), "app.py", "exec")  # o AppTest não acusa erro de sintaxe
    app = AppTest.from_file("app.py", default_timeout=60).run()
    assert not app.exception
