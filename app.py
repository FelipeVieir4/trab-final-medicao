"""Dashboard do survey sobre uso de métricas. Rodar: streamlit run app.py"""
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import analise as a

CSV = Path(__file__).parent / "data" / "respostas.csv"
FORMS = "https://docs.google.com/forms/d/e/1FAIpQLSf1FbpJHQyIycAx6vIxvtf6FwXtIeCO1OalGBC2Bta-ufoGQQ/viewform"
MINIMO = 5
COLETA_PLANEJADA = (date(2026, 11, 14), date(2026, 11, 21))

# Paleta do tema NextAdmin (mesma do projeto NutriSmart).
ESCURO, TEXTO, BORDA, FUNDO = "#111928", "#6B7280", "#E6EBF1", "#F3F4F6"
PRIMARIA, AZUL, VERDE, VERMELHO, LARANJA, CINZA = "#5750F1", "#0ABEF9", "#22AD5C", "#F23030", "#F59460", "#9CA3AF"
FONTE = "Satoshi, sans-serif"

st.set_page_config(page_title="Survey de métricas", layout="wide", initial_sidebar_state="collapsed")
st.markdown(f"""
<style>
@import url('https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700&display=swap');
html, body, [class*="st-"], .stMarkdown, button, input {{ font-family: {FONTE}; }}
[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="collapsedControl"], footer {{ display: none; }}
.block-container {{ padding: 1rem 1.75rem 0 1.75rem; max-width: 100%; }}
h1 {{ font-size: 1.5rem !important; font-weight: 700; color: {ESCURO}; padding: 0 !important; margin: 0 !important; }}
.sub {{ color: {TEXTO}; font-size: .9rem; margin-top: .1rem; }}
.stTabs [data-baseweb="tab-list"] {{ gap: .4rem; background: #fff; padding: .35rem; border-radius: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,.08); width: fit-content; }}
.stTabs [data-baseweb="tab"] {{ height: 2.2rem; padding: 0 1rem; border-radius: 7px; font-weight: 500; color: {TEXTO}; }}
.stTabs [aria-selected="true"] {{ background: {PRIMARIA}; color: #fff !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
.stTabs [data-baseweb="tab-panel"] {{ padding-top: .75rem; }}
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"]),
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: #fff; border: none !important; border-radius: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
.card-titulo {{ font-size: 1.02rem; font-weight: 700; color: {ESCURO}; margin: 0 0 .2rem 0; }}
.nota {{ color: {TEXTO}; font-size: .84rem; line-height: 1.4; margin: 0; }}
.kpi {{ display: flex; align-items: center; gap: .9rem; }}
.kpi .bola {{ width: 2.6rem; height: 2.6rem; border-radius: 50%; display: flex; align-items: center;
  justify-content: center; font-weight: 700; color: #fff; font-size: .95rem; }}
.kpi .valor {{ font-size: 1.45rem; font-weight: 700; color: {ESCURO}; line-height: 1.1; }}
.kpi .rotulo {{ font-size: .85rem; font-weight: 500; color: {TEXTO}; }}
.teste {{ background: #F7F6FF; border-radius: 8px; padding: .55rem .8rem; margin-top: .2rem; }}
.teste .veredito {{ font-weight: 700; color: {PRIMARIA}; }}
.teste .nums {{ font-size: .86rem; color: {ESCURO}; margin-top: .15rem; }}
.hip {{ font-size: .86rem; color: {ESCURO}; border-left: 3px solid {PRIMARIA}; padding: .1rem .6rem; margin: .3rem 0 .4rem; }}
.passo {{ display: flex; gap: .7rem; margin-bottom: .55rem; }}
.passo .num {{ flex: none; width: 1.7rem; height: 1.7rem; border-radius: 50%; background: #EEEDFE; color: {PRIMARIA};
  font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: .85rem; }}
.passo b {{ color: {ESCURO}; }}
.cod {{ display: inline-block; background: {FUNDO}; color: {ESCURO}; border-radius: 4px; padding: 0 .3rem;
  font-size: .78rem; font-weight: 500; margin-right: .15rem; }}
.ref {{ margin-bottom: .5rem; }}
.ref b {{ color: {ESCURO}; }}
table.desvios {{ border-collapse: collapse; width: 100%; font-size: .86rem; }}
table.desvios th {{ text-align: left; font-weight: 600; color: {ESCURO}; background: {FUNDO}; padding: .3rem .6rem; }}
table.desvios td {{ border-bottom: 1px solid {BORDA}; padding: .3rem .6rem; vertical-align: top; color: {TEXTO}; }}
table.desvios td:first-child {{ font-weight: 600; color: {ESCURO}; white-space: nowrap; }}
div[data-testid="stMultiSelect"] label {{ display: none; }}
.st-key-faq button {{ width: 46px; height: 46px; min-height: 0; border-radius: 50%; background: {PRIMARIA}; color: #fff;
  border: none; box-shadow: 0 2px 8px rgba(0,0,0,.2); }}
.st-key-faq button p {{ font-size: 1.3rem; font-weight: 700; }}
.st-key-faq button:hover {{ background: #4840d6; color: #fff; }}
details.faq {{ border-bottom: 1px solid {BORDA}; padding: .5rem 0; }}
details.faq summary {{ cursor: pointer; font-weight: 600; color: {ESCURO}; font-size: .9rem; }}
details.faq summary::marker {{ color: {PRIMARIA}; }}
details.faq p {{ margin-top: .4rem; }}
</style>
""", unsafe_allow_html=True)


def br(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def titulo(texto):
    st.markdown(f'<p class="card-titulo">{texto}</p>', unsafe_allow_html=True)


def nota(html):
    st.markdown(f'<p class="nota">{html}</p>', unsafe_allow_html=True)


def layout(fig, altura, **kw):
    base = dict(
        height=altura, margin=dict(l=4, r=8, t=8, b=4), paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(family=FONTE, color=TEXTO, size=12),
        separators=",.", showlegend=False,
    )
    fig.update_layout(**{**base, **kw})
    fig.update_xaxes(gridcolor=BORDA, zeroline=False, linecolor=BORDA)
    fig.update_yaxes(gridcolor=BORDA, zeroline=False, linecolor=BORDA)
    return fig


def mostrar(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def kpi(col, valor, rotulo, cor, sigla):
    with col.container(border=True):
        st.markdown(f'<div class="kpi"><div class="bola" style="background:{cor}">{sigla}</div>'
                    f'<div><div class="valor">{valor}</div><div class="rotulo">{rotulo}</div></div></div>',
                    unsafe_allow_html=True)


def hipoteses(h0, h1):
    st.markdown(f'<div class="hip"><b>H0:</b> {h0}<br><b>H1:</b> {h1}'
                '</div>', unsafe_allow_html=True)


def bloco_teste(t, n):
    if "erro" in t:
        st.warning(t["erro"])
        return
    veredito = "Rejeita H0" if t["p_holm"] < 0.05 else "Não rejeita H0"
    st.markdown(
        f'<div class="teste"><span class="veredito">{veredito}</span> (α = 0,05, p ajustado por Holm)'
        f'<div class="nums">{t["teste"]}: p = <b>{br(t["p"], 3)}</b>, p Holm = <b>{br(t["p_holm"], 3)}</b>, '
        f'{t["efeito_nome"]} = <b>{br(t["efeito"])}</b>, margem de erro ±{br(100 * a.margem(n), 1)} p.p. '
        f'(n = {n})</div></div>', unsafe_allow_html=True)


if not CSV.exists():
    st.error(f"Não encontrei {CSV}. Exporte as respostas do Google Forms em CSV e salve nesse caminho.")
    st.stop()

bruto = a.carregar(CSV)
validas, funil = a.limpar(bruto)

# ---------- cabeçalho com filtros ----------
c_faq, c_tit, c_f1, c_f2, c_f3 = st.columns([0.12, 2.1, 1, 1, 1], vertical_alignment="center")
abrir_faq = c_faq.button("?", key="faq", help="Perguntas frequentes")
with c_tit:
    st.markdown("<h1>Uso de métricas em times de software</h1>"
                '<div class="sub">Survey pré-registrado, Medição e Experimentação em ES, PUC Minas 2026/2</div>', unsafe_allow_html=True)
f_papel = c_f1.multiselect("Papel", sorted(validas["P2"].unique()), placeholder="Papel: todos")
f_exp = c_f2.multiselect("Experiência", ["até 2 anos", "2 a 5 anos", "mais de 5 anos"], placeholder="Experiência: todas")
f_porte = c_f3.multiselect("Porte", ["1–49", "50–249", "250–999", "1000+"], placeholder="Porte: todos")

dados = validas
if f_papel:
    dados = dados[dados["P2"].isin(f_papel)]
if f_exp:
    dados = dados[dados["exp_faixa"].isin(f_exp)]
if f_porte:
    dados = dados[dados["P4"].isin(f_porte)]
n = len(dados)
recorte = f" no recorte ({n} de {len(validas)})" if n != len(validas) else ""

aba_sobre, aba_amostra, aba_qp1, aba_qp2, aba_metodo = st.tabs(
    ["O survey", "Amostra", "QP1: métricas usadas", "QP2: efeitos adversos", "Metodologia, limitações e conclusão"])

q1 = q2 = None
if n < MINIMO:
    for aba in (aba_amostra, aba_qp1, aba_qp2):
        aba.warning(f"Este recorte tem {n} resposta(s). Recortes com menos de {MINIMO} ficam ocultos para que "
                    "ninguém seja reidentificado. Remova um filtro.")
else:
    q1, q2 = a.teste_qp1(dados), a.teste_qp2(dados)
    ajust = iter(a.holm([t["p"] for t in (q1, q2) if "p" in t]))
    for t in (q1, q2):
        if "p" in t:
            t["p_holm"] = next(ajust)

# ---------- O survey ----------
with aba_sobre:
    e, m, d = st.columns([1.05, 1, 1.05])
    with e:
        with st.container(border=True, height=630):
            titulo("Objetivo")
            nota("Caracterizar quais métricas os times de desenvolvimento usam de fato e quais efeitos adversos "
                 "os profissionais relatam, em empresas que atuam no Brasil (objetivo no modelo GQM).")
            titulo("Questões de pesquisa")
            nota("<b>QP1.</b> Quais métricas os times usam de fato? A adoção de métricas DORA muda com o porte da "
                 "empresa?<br>M1: uso de cada métrica. M2: uso de ao menos uma DORA, até 249 × 250+ funcionários.")
            nota("<br><b>QP2.</b> Quem trabalha em empresas que usam métricas para avaliar o desempenho individual "
                 "relata mais efeitos adversos?<br>M3: média de EA1 a EA4, Sim × Não em U4.")
            titulo("Por que estudar isso")
            nota("Métricas ajudam a decidir, mas quando viram meta podem distorcer o trabalho (Lei de Goodhart). "
                 "Os levantamentos brasileiros recentes têm amostras pequenas ou só olham empresas grandes.")
            titulo("O que são efeitos adversos")
            nota("Consequências indesejadas das métricas. Duas são a Lei de Goodhart na prática (ajustar o "
                 "trabalho ao número, EA1; deixar de lado o que não é medido, EA4) e duas afetam as pessoas "
                 "(pressão ou ansiedade, EA2; comparação injusta, EA3).")
    with m:
        with st.container(border=True, height=630):
            titulo("Como o questionário foi montado")
            nota("Google Forms, cerca de 5 minutos, sem pedir nome nem e-mail. As páginas aparecem nesta ordem:")
            st.write("")
            passos = [
                ("Termo e triagem", "Consentimento e dois filtros que encerram o formulário: aluno da disciplina "
                 "ou quem não atua em desenvolvimento.", ["F1", "F2", "F3"]),
                ("Perfil", "Papel no time, anos de experiência, porte da empresa e canal por onde recebeu o link.",
                 ["P2", "P3", "P4", "P8"]),
                ("Métricas no time", "Quais das 20 métricas da lista o time consulta ao menos uma vez por mês e se "
                 "elas avaliam o desempenho individual.", ["U1", "U4"]),
                ("Opinião", "Grade Likert de 1 a 5 com quatro frases sobre efeitos adversos e uma pergunta de "
                 "atenção no meio.", ["EA1", "EA2", "EA3", "EA4", "AT1"]),
            ]
            for i, (nome, desc, cods) in enumerate(passos, 1):
                tags = "".join(f'<span class="cod">{c}</span>' for c in cods)
                st.markdown(f'<div class="passo"><div class="num">{i}</div><div class="nota"><b>{nome}</b><br>'
                            f'{desc}<br>{tags}</div></div>', unsafe_allow_html=True)
            nota(f'Pré-teste com 3 profissionais (6,5 min em média); nenhum item precisou ser reescrito. '
                 f'<a href="{FORMS}" target="_blank" style="color:{PRIMARIA}">Abrir o formulário</a>')
    with d:
        with st.container(border=True, height=630):
            titulo("Público-alvo")
            nota("Quem trabalha hoje em times de desenvolvimento de empresas no Brasil (dev, QA, liderança, "
                 "produto, DevOps, gestão), com 6 meses ou mais de experiência. Alunos desta disciplina ficam de fora.")
            nota("Amostra por conveniência e bola de neve (LinkedIn, empresas e comunidades). Meta de 100 válidas, "
                 "mínimo de 50, coleta de 14 a 21/11/2026.")
            st.write("")
            titulo("Trabalhos que inspiraram")
            refs = [
                ("Menezes, Marinho e Sampaio (2024)", "survey com 145 profissionais sobre métricas em ágil de larga "
                 "escala. Base da lista de U1 e da comparação na QP1."),
                ("Alexandre et al. (2024)", "KPIs em empresas brasileiras de software, com 13 respondentes."),
                ("Forsgren, Humble e Kim (2018)", "Accelerate, origem das métricas DORA."),
                ("Kitchenham e Pfleeger (2008); Wohlin et al. (2012)", "guias de survey e experimentação."),
            ]
            for autor, texto in refs:
                st.markdown(f'<p class="nota ref"><b>{autor}</b>: {texto}</p>', unsafe_allow_html=True)

# ---------- Amostra ----------
if q1 is not None:
    with aba_amostra:
        k1, k2, k3, k4 = st.columns(4)
        kpi(k1, len(bruto), "respostas recebidas", PRIMARIA, "R")
        kpi(k2, len(validas), "respostas válidas", VERDE, "V")
        kpi(k3, len(bruto) - len(validas), "descartadas na limpeza", LARANJA, "D")
        kpi(k4, f"{br(dados['P3_anos'].mean(), 1)} anos", f"experiência média{recorte}", AZUL, "E")
        e, m, d = st.columns([1.1, 1.3, 1])
        with e:
            with st.container(border=True, height=440):
                titulo("Da resposta recebida à válida")
                passos = funil.iloc[1:-1]
                fig = go.Figure(go.Waterfall(
                    orientation="h", measure=["absolute"] + ["relative"] * len(passos) + ["total"],
                    y=["Recebidas"] + [s.split(" (")[0] for s in passos["Etapa"]] + ["Válidas"],
                    x=[funil.iloc[0, 1]] + [-v for v in passos["Respostas"]] + [0],
                    text=[funil.iloc[0, 1]] + [f"−{v}" if v else "0" for v in passos["Respostas"]] + [funil.iloc[-1, 1]],
                    textposition="outside", connector=dict(line=dict(color=BORDA)),
                    decreasing=dict(marker_color=LARANJA), totals=dict(marker_color=VERDE),
                    increasing=dict(marker_color=PRIMARIA),
                ))
                layout(fig, 375, yaxis=dict(autorange="reversed"),
                       xaxis=dict(range=[0, funil.iloc[0, 1] * 1.18], showgrid=False))
                mostrar(fig)
        with m:
            with st.container(border=True, height=440):
                titulo("Coleta por dia")
                dias = pd.date_range(COLETA_PLANEJADA[0] - timedelta(days=1), max(
                    bruto["data_hora"].max().date(), COLETA_PLANEJADA[1]) + timedelta(days=1)).date
                rec = bruto["data_hora"].dt.date.value_counts().reindex(dias, fill_value=0)
                val = validas["data_hora"].dt.date.value_counts().reindex(dias, fill_value=0).cumsum()
                fig = go.Figure()
                fig.add_vrect(x0=COLETA_PLANEJADA[0] - timedelta(hours=12), x1=COLETA_PLANEJADA[1] + timedelta(hours=12),
                              fillcolor=PRIMARIA, opacity=0.06, line_width=0, annotation_text="janela planejada",
                              annotation_position="top left", annotation_font=dict(size=11, color=PRIMARIA))
                fig.add_bar(x=list(dias), y=rec.values, marker_color=AZUL, name="recebidas no dia")
                fig.add_scatter(x=list(dias), y=val.values, mode="lines+markers", name="válidas acumuladas",
                                line=dict(color=PRIMARIA, width=3, shape="spline"), marker=dict(size=6))
                fig.add_hline(y=50, line=dict(color=VERMELHO, dash="dot"), annotation_text="mínimo exigido: 50",
                              annotation_position="top right", annotation_font=dict(size=11, color=VERMELHO))
                layout(fig, 365, showlegend=True, legend=dict(orientation="h", y=-0.12, x=0),
                       yaxis=dict(range=[0, 55]))
                fig.update_xaxes(tickformat="%d/%m", dtick=86400000 * 2, showgrid=False)
                mostrar(fig)
        with d:
            with st.container(border=True, height=440):
                titulo(f"Quem respondeu{recorte}")
                cores = {"P2": PRIMARIA, "P4": AZUL, "P8": VERDE}
                for cod, nome in [("P2", "Papel"), ("P4", "Porte da empresa"), ("P8", "Canal de origem")]:
                    serie = a.agrupar_pequenos(dados[cod], MINIMO)
                    cont = serie.value_counts()
                    if cod == "P4":
                        ordem = ["1–49", "50–249", "250–999", "1000+"]
                        cont = cont.reindex([o for o in ordem if o in cont.index] + [i for i in cont.index if i not in ordem])
                    fig = go.Figure(go.Bar(x=cont.values, y=cont.index, orientation="h", marker_color=cores[cod],
                                           text=cont.values, textposition="outside", width=0.55))
                    layout(fig, 112, title=dict(text=nome, font=dict(size=12, color=ESCURO), x=0, y=0.97),
                           yaxis=dict(autorange="reversed", showgrid=False),
                           xaxis=dict(visible=False, range=[0, cont.max() * 1.25]), margin=dict(l=4, r=8, t=22, b=0))
                    mostrar(fig)

# ---------- QP1 ----------
if q1 is not None:
    with aba_qp1:
        e, d = st.columns([1.3, 1])
        with e:
            with st.container(border=True, height=575):
                titulo(f"Quais métricas os times usam de fato{recorte}")
                uso = a.uso_metricas(dados).sort_values("%")
                cor = [PRIMARIA if m in a.DORA else AZUL for m in uso["Métrica"]]
                fig = go.Figure()
                fig.add_bar(x=uso["%"], y=uso["Métrica"], orientation="h", marker_color=cor, width=0.55,
                            customdata=uso["n"],
                            hovertemplate="%{y}: %{x:.0f}% (%{customdata} de " + str(n) + ")<extra></extra>")
                ref = uso.dropna(subset=["Menezes et al. (%)"])
                fig.add_scatter(x=ref["Menezes et al. (%)"], y=ref["Métrica"], mode="markers",
                                marker=dict(symbol="diamond", size=10, color=LARANJA, line=dict(width=1, color="#fff")),
                                hovertemplate="Menezes et al. (2024): %{x:.0f}%<extra></extra>")
                layout(fig, 465, xaxis=dict(range=[0, 100], ticksuffix="%", side="top"), bargap=0.3)
                mostrar(fig)
                nota(f'Barra: % de quem disse que o time usa a métrica. <b style="color:{PRIMARIA}">Roxo</b>: '
                     f'métrica DORA. <b style="color:{LARANJA}">Losango</b>: Menezes et al. (2024), 145 '
                     'profissionais de empresas grandes, só para métricas equivalentes.')
        with d:
            with st.container(border=True, height=575):
                titulo("A adoção de DORA muda com o porte?")
                if "tabela" in q1:
                    tab = q1["tabela"].reindex(["até 249", "250+"])
                    usa = tab.get("Usa DORA", pd.Series(0, index=tab.index))
                    total = tab.sum(axis=1)
                    fig = go.Figure()
                    for i, porte in enumerate(tab.index):
                        fig.add_pie(values=[usa[porte], total[porte] - usa[porte]], labels=["usa DORA", "não usa"],
                                    hole=0.68, sort=False, marker=dict(colors=[PRIMARIA, BORDA]), textinfo="none",
                                    domain=dict(x=[i * 0.5 + 0.03, i * 0.5 + 0.47]),
                                    hovertemplate="%{label}: %{value}<extra></extra>")
                        fig.add_annotation(x=i * 0.5 + 0.25, y=0.5, showarrow=False,
                                           text=f"<b style='font-size:22px;color:{ESCURO}'>{br(100 * usa[porte] / total[porte], 0)}%</b>"
                                                f"<br>{usa[porte]} de {total[porte]}")
                        fig.add_annotation(x=i * 0.5 + 0.25, y=-0.08, showarrow=False,
                                           text=f"<b>{porte} funcionários</b>", font=dict(color=ESCURO))
                    layout(fig, 270, margin=dict(l=4, r=4, t=4, b=30))
                    mostrar(fig)
                nota("Porcentagem de quem usa pelo menos uma métrica DORA: frequência de deploy, lead time, taxa "
                     "de falha de mudança ou MTTR.")
                hipoteses("a proporção de quem usa DORA é a mesma até 249 e com 250+ funcionários.",
                          "a proporção é diferente entre os dois portes.")
                bloco_teste(q1, n)

# ---------- QP2 ----------
if q2 is not None:
    with aba_qp2:
        e, d = st.columns([1.3, 1])
        with e:
            with st.container(border=True, height=330):
                titulo(f"Concordância com cada frase sobre o time{recorte}")
                nota("<b>Efeitos adversos</b> são consequências indesejadas de usar métricas no time. Dois são a Lei de Goodhart na prática: ajustar o trabalho para melhorar o número (EA1) e deixar de lado o que não é medido (EA4). Os outros dois são efeitos sobre as pessoas: pressão ou ansiedade (EA2) e comparação injusta entre colegas (EA3).")
                frases = {"EA1": "Ajustam o trabalho para melhorar o número", "EA2": "Métricas geram pressão ou ansiedade",
                          "EA3": "Comparam pessoas de forma injusta", "EA4": "Tarefas fora das métricas ficam de lado"}
                rot = ["Discordo totalmente", "Discordo parcialmente", "Neutro", "Concordo parcialmente", "Concordo totalmente"]
                cores = [VERDE, "#82E6AC", "#D1D5DB", "#F89090", VERMELHO]
                pct = pd.DataFrame({c: dados[c + "_n"].value_counts(normalize=True).reindex(range(1, 6), fill_value=0) * 100
                                    for c in a.EA}).T
                y = [f"{frases[c]} ({c})" for c in a.EA]
                fig = go.Figure()
                vistos = set()
                # Empilha a partir do zero: neutro dividido ao meio, depois parcial, depois total.
                for valores, nivel in [(-pct[3] / 2, 3), (-pct[2], 2), (-pct[1], 1), (pct[3] / 2, 3), (pct[4], 4), (pct[5], 5)]:
                    fig.add_bar(x=valores, y=y, orientation="h", marker_color=cores[nivel - 1], name=rot[nivel - 1],
                                legendgroup=str(nivel), legendrank=nivel, showlegend=nivel not in vistos, width=0.6,
                                customdata=pct[nivel], hovertemplate=rot[nivel - 1] + ": %{customdata:.0f}%<extra></extra>")
                    vistos.add(nivel)
                fig.add_vline(x=0, line=dict(color=ESCURO, width=1))
                layout(fig, 200, barmode="relative", showlegend=True,
                       legend=dict(orientation="h", y=0, yref="container", yanchor="bottom", x=0, font=dict(size=11)),
                       margin=dict(l=4, r=8, t=22, b=48),
                       xaxis=dict(side="top", range=[-100, 100], tickvals=[-100, -50, 0, 50, 100],
                                  ticktext=["100%", "50%", "0", "50%", "100%"]), yaxis=dict(autorange="reversed"))
                mostrar(fig)
            with st.container(border=True, height=275):
                itens = dados[[c + "_n" for c in a.EA]]
                alfa = a.cronbach(itens)
                sem = a.cronbach_sem_item(itens)
                titulo(f"Confiabilidade do construto: α de Cronbach = {br(alfa)}")
                nota("Serve para medir se as quatro perguntas (EA1 a EA4) estão medindo a mesma coisa, "
                     "ou seja, se faz sentido juntá-las na nota M3. Vai até 1; aceitamos a partir de 0,70.")
                fig = go.Figure()
                fig.add_vrect(x0=0.70, x1=1, fillcolor=VERDE, opacity=0.08, line_width=0,
                              annotation_text="aceito (≥ 0,70)", annotation_position="top left",
                              annotation_font=dict(size=11, color=VERDE))
                nomes = [f"sem {c[:3]}" for c in sem] + ["EA1 a EA4"]
                valores = list(sem.values()) + [alfa]
                fig.add_bar(x=valores, y=nomes, orientation="h", width=0.5,
                            marker_color=[CINZA] * len(sem) + [PRIMARIA], text=[br(v) for v in valores],
                            textposition="outside")
                layout(fig, 140, xaxis=dict(range=[0, 1]), yaxis=dict(autorange="reversed"))
                mostrar(fig)
        with d:
            with st.container(border=True, height=440):
                titulo("Efeitos adversos por uso em avaliação individual")
                grupos = {"Sim": VERMELHO, "Não": VERDE, "Não sei": CINZA}
                fig = go.Figure()
                for g, c in grupos.items():
                    v = dados.loc[dados["U4"] == g, "M3"]
                    if len(v):
                        fig.add_box(y=v, name=f"{g} (n = {len(v)})", boxpoints="all", jitter=0.45, pointpos=0,
                                    marker=dict(color=c, size=9, opacity=0.85), line=dict(color=c, width=1.5),
                                    fillcolor="rgba(0,0,0,0)")
                layout(fig, 170, yaxis=dict(range=[0.8, 5.2], tickvals=[1, 2, 3, 4, 5],
                                            ticktext=["1 discordo", "2", "3 neutro", "4", "5 concordo"]))
                mostrar(fig)
                if "n_sim" in q2:
                    nota(f'M3 = média das notas de EA1 a EA4 (quanto maior, mais efeitos adversos percebidos). Mediana Sim '
                         f'{br(q2["med_sim"])}, Não {br(q2["med_nao"])}; "Não sei" ({q2["nao_sei"]}) fica fora do teste.')
                hipoteses("M3 tem a mesma distribuição nos grupos Sim e Não de U4.",
                          "M3 difere entre os grupos (r &gt; 0 indica escores maiores no Sim).")
                bloco_teste(q2, n)
            with st.container(border=True, height=165):
                titulo(f"Margem de erro: ±{br(100 * a.margem(n), 1)} p.p. com {n} respostas")
                nota(f"Cada porcentagem pode variar até esse tanto para mais ou para menos. Para reduzir o erro é "
                     f"preciso aumentar a amostra: 50 respostas, ±{br(100 * a.margem(50), 1)} p.p.; 100, "
                     f"±{br(100 * a.margem(100), 1)} p.p.; 385, ±{br(100 * a.margem(385), 1)} p.p.")

# ---------- Metodologia ----------
with aba_metodo:
    inicio, fim = bruto["data_hora"].min(), bruto["data_hora"].max()
    alfa_total = a.cronbach(validas[[c + "_n" for c in a.EA]])
    teste_q1 = a.teste_qp1(validas).get("teste", "-").split(" (")[0]
    with st.container(border=True, height=278):
        titulo("O que mudou em relação ao protocolo da Parte 1")
        desvios = pd.DataFrame([
            ("Tamanho da amostra", "Meta 100, mínimo 50 válidas", f"{len(validas)} válidas",
             "Abaixo do mínimo; conclusões tratadas como exploratórias."),
            ("Período de coleta", "14/11 a 21/11/2026", f"{inicio:%d/%m} a {fim:%d/%m/%Y}",
             "Primeira resposta em 18/11 e respostas após 21/11; todas mantidas."),
            ("Formato de P3", "Número em anos", "Parte em texto (ex.: 3 anos)",
             "O número é extraído; nenhuma resposta perdida."),
            ("Confiabilidade", "α ≥ 0,70", f"α = {br(alfa_total)}",
             "Nenhum item retirado leva α a 0,70; M3 relatado com ressalva."),
            ("Teste da QP1", "χ² 2×2", teste_q1, "Previsto no protocolo para frequência esperada < 5."),
            ("Armazenamento", "Planilha bruta só no Drive do grupo", "CSV público no GitHub",
             "Necessário para publicar o dashboard; não há nome, e-mail, empresa nem texto aberto."),
        ], columns=["Item", "Planejado", "Executado", "Por quê / efeito"])
        st.markdown(desvios.to_html(index=False, classes="desvios", border=0), unsafe_allow_html=True)
    e, d = st.columns([1.75, 1])
    with e:
        with st.container(border=True, height=352):
            titulo("Limitações")
            n_dev = int((validas["P2"] == "Dev").sum())
            n_ns = int((validas["U4"] == "Não sei").sum())
            itens = [
                ("Amostra pequena", f"{len(validas)} respostas válidas, abaixo do mínimo de 50. A margem de erro "
                 f"é de ±{br(100 * a.margem(len(validas)), 1)} p.p."),
                ("Poder estatístico", "Com grupos pequenos, só efeitos grandes seriam detectados. Resultado não "
                 "significativo não prova que o efeito não existe."),
                ("Amostra por conveniência", "As respostas vêm da rede do grupo (LinkedIn, WhatsApp, amigos e "
                 "repasse) e não representam todos os profissionais do Brasil."),
                ("Autosseleção", "Quem se interessa por métricas tende a responder mais, o que pode inflar o uso "
                 "de métricas e os efeitos relatados."),
                ("Perfil concentrado", f"{n_dev} de {len(validas)} são desenvolvedores; a visão de gestão e produto "
                 "está pouco representada."),
                ("Construto", f"α de Cronbach de {br(alfa_total)}: as quatro frases medem a mesma coisa só em parte, "
                 "então o M3 é um resumo imperfeito."),
                ("Autorrelato", "As respostas são percepções das pessoas, não medições feitas nas empresas."),
                ("Associação não é causa", "O survey é um retrato de um momento; mesmo uma diferença significativa "
                 "não mostraria que avaliar por métricas causa os efeitos."),
                ('"Não sei" em U4', f"{n_ns} pessoas não sabiam se são avaliadas por métricas e ficam fora da QP2; "
                 "o pré-teste já indicava dúvida entre uso formal e informal."),
            ]
            colunas = st.columns(3)
            for i, (t, texto) in enumerate(itens):
                colunas[i // 3].markdown(f'<p class="nota ref"><b>{t}.</b> {texto}</p>', unsafe_allow_html=True)
    with d:
        with st.container(border=True, height=352):
            # Conclusão sempre com a amostra completa, igual ao relatório.
            c1, c2 = a.teste_qp1(validas), a.teste_qp2(validas)
            ch1, ch2 = a.holm([c1["p"], c2["p"]])
            top = a.uso_metricas(validas).head(3)
            tab_c = c1["tabela"].reindex(["até 249", "250+"])
            pct_c = (100 * tab_c["Usa DORA"] / tab_c.sum(axis=1)).round()
            mais = ", ".join(f"{m} ({br(v, 0)}%)" for m, v in zip(top["Métrica"], top["%"]))
            titulo("Conclusão")
            nota(f"<b>QP1.</b> As métricas mais usadas são as do dia a dia: {mais}. As DORA aparecem menos. "
                 f"Empresas com 250+ funcionários usam mais DORA ({br(pct_c['250+'], 0)}% contra "
                 f"{br(pct_c['até 249'], 0)}%), mas a diferença é pequena (φ = {br(c1['efeito'])}) e não "
                 f"significativa (p Holm = {br(ch1, 3)}).")
            st.markdown('<div style="height:.4rem"></div>', unsafe_allow_html=True)
            nota(f"<b>QP2.</b> Quem é avaliado individualmente por métricas relata mais efeitos adversos (mediana "
                 f"de M3 {br(c2['med_sim'])} contra {br(c2['med_nao'])}), com efeito médio (r = {br(c2['efeito'])}), "
                 f"também sem significância (p Holm = {br(ch2, 3)}).")
            st.markdown('<div style="height:.4rem"></div>', unsafe_allow_html=True)
            nota(f"Com {len(validas)} respostas, os resultados são indícios a confirmar com uma amostra maior, "
                 "não conclusões. O processo, porém, seguiu o protocolo pré-registrado e todos os desvios estão "
                 "documentados.")

# ---------- Perguntas frequentes ----------
@st.dialog("Perguntas frequentes", width="large")
def faq():
    # Sempre com a amostra completa, sem filtros, para bater com o relatório.
    f1, f2 = a.teste_qp1(validas), a.teste_qp2(validas)
    h1, h2 = a.holm([f1["p"], f2["p"]])
    alfa_f = a.cronbach(validas[[c + "_n" for c in a.EA]])
    nv = len(validas)

    def pergunta(titulo_p, texto):
        st.markdown(f'<details class="faq"><summary>{titulo_p}</summary><p class="nota">{texto}</p></details>',
                    unsafe_allow_html=True)

    e, d = st.columns(2)
    with e:
        with st.container():
            titulo("Sobre os testes escolhidos")
            pergunta("Por que Fisher na QP1, e não o χ² planejado?",
                     "A QP1 cruza duas variáveis de sim ou não (porte até 249 ou 250+, usa ou não DORA), formando "
                     "uma tabela 2×2. O χ² é o teste padrão para isso, mas só é confiável quando cada célula tem "
                     "frequência esperada de pelo menos 5. Com as nossas respostas isso não aconteceu, e o próprio "
                     "protocolo já previa trocar pelo teste exato de Fisher, que calcula o p-valor exato e funciona "
                     "com amostras pequenas.")
            pergunta("Por que Mann-Whitney na QP2, e não o teste t?",
                     "O M3 vem de notas Likert de 1 a 5, que são ordinais: sabemos que 4 é mais que 3, mas não que a "
                     "distância entre eles é igual à entre 1 e 2. Além disso, os grupos são pequenos "
                     f"({f2['n_sim']} Sim e {f2['n_nao']} Não) e não dá para assumir distribuição normal. O "
                     "Mann-Whitney compara os postos (a ordem) das respostas, sem essas suposições.")
            pergunta("O que é o p-valor e por que α = 0,05?",
                     "O p-valor é a chance de ver uma diferença igual ou maior que a observada se H0 fosse verdadeira. "
                     "Se ficar abaixo de 0,05 (o nível combinado antes da coleta), rejeitamos H0. Os testes são "
                     "bilaterais porque o protocolo não apostou em uma direção.")
            pergunta("O que é a correção de Holm?",
                     "Fizemos dois testes, um por QP. A cada teste a mais, cresce a chance de achar um resultado "
                     "\"significativo\" só por acaso. Holm corrige isso: ordena os p-valores do menor para o maior, "
                     "multiplica o menor por 2 e o seguinte por 1, sem deixar a ordem se inverter. Aqui, "
                     f"QP2: {br(f2['p'], 3)} × 2 = {br(h2, 3)}; QP1: {br(f1['p'], 3)} continua {br(h1, 3)}. É menos "
                     "conservador que Bonferroni, que multiplicaria os dois por 2.")
            pergunta("O que são φ e r? Por que mostrar efeito além do p?",
                     "O p-valor diz se a diferença pode ser acaso; o tamanho de efeito diz quão grande ela é, sem "
                     "depender de n. φ (QP1) e r rank-bisserial (QP2) vão de 0 a 1 em módulo; pela referência de "
                     "Cohen, cerca de 0,1 é pequeno, 0,3 médio e 0,5 grande. Obtivemos "
                     f"φ = {br(f1['efeito'])} e r = {br(f2['efeito'])}: há alguma diferença, mas com {nv} respostas "
                     "não dá para afirmar que ela não é acaso.")
            pergunta("\"Não rejeita H0\" quer dizer que não há diferença?",
                     "Não. Quer dizer que os dados não foram suficientes para mostrar a diferença. Com grupos pequenos "
                     "o teste tem pouco poder e só detectaria efeitos grandes. Por isso os resultados são tratados "
                     "como exploratórios.")
    with d:
        with st.container():
            titulo("Sobre a validação e a leitura dos dados")
            pergunta("Como garantimos que as respostas são válidas?",
                     "Filtros na ordem do protocolo: consentimento (F1); aluno da disciplina fica de fora (F2); "
                     "precisa atuar em desenvolvimento (F3); pelo menos 6 meses de experiência (P3); e a pergunta de "
                     "atenção AT1, no meio da grade Likert, que pede para marcar 2. Quem marca outra coisa "
                     "provavelmente respondeu sem ler. Por fim, removemos duplicatas exatas. "
                     f"Resultado: {len(bruto)} recebidas e {nv} válidas (veja a aba Amostra).")
            pergunta("O que é o α de Cronbach?",
                     "Mede se as quatro frases de efeitos adversos (EA1 a EA4) andam juntas, ou seja, se faz sentido "
                     "juntá-las em um escore único (M3). Vai até 1 e o protocolo aceitava a partir de 0,70. Deu "
                     f"{br(alfa_f)}, e tirar qualquer item não chega a 0,70; por isso o M3 é relatado com ressalva.")
            pergunta("Para que serviu o pré-teste?",
                     "Antes da coleta, 3 profissionais responderam o formulário para medir o tempo (6,5 min em média) "
                     "e ver se alguma pergunta era confusa. Nenhum item precisou ser reescrito; a dúvida em U4 "
                     "(uso formal ou informal) ficou registrada como limitação.")
            pergunta("O que é a margem de erro?",
                     "Cada porcentagem do dashboard é estimada com poucas respostas, então o valor real pode ser "
                     "diferente. A margem de "
                     f"±{br(100 * a.margem(nv), 1)} p.p. é o pior caso (proporção de 50%) para n = {nv}; com 50 "
                     f"respostas seria ±{br(100 * a.margem(50), 1)} p.p.")
            pergunta('Por que "Não sei" em U4 fica fora da QP2?',
                     "A QP2 compara quem sabe que a empresa usa métricas para avaliar pessoas com quem sabe que não "
                     f"usa. \"Não sei\" ({f2['nao_sei']} respostas) não pertence a nenhum dos dois grupos; aparece "
                     "no gráfico, mas não entra no teste.")
            pergunta("Por que alguns filtros escondem os gráficos?",
                     f"Recortes com menos de {MINIMO} respostas são ocultados para que ninguém seja reconhecido pelas "
                     "respostas e porque estatística com 2 ou 3 pessoas não diz nada.")
            pergunta("Como sabemos que os números do dashboard estão certos?",
                     "O repositório tem testes automáticos (pytest) que conferem o funil de descartes contra a "
                     "contagem manual, as fórmulas de Wilson, margem, Holm e Cronbach com valores conhecidos, e se o "
                     "dashboard abre sem erro.")


if abrir_faq:
    faq()
