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
.passo {{ display: flex; gap: .7rem; margin-bottom: .55rem; }}
.passo .num {{ flex: none; width: 1.7rem; height: 1.7rem; border-radius: 50%; background: #EEEDFE; color: {PRIMARIA};
  font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: .85rem; }}
.passo b {{ color: {ESCURO}; }}
.cod {{ display: inline-block; background: {FUNDO}; color: {ESCURO}; border-radius: 4px; padding: 0 .3rem;
  font-size: .78rem; font-weight: 500; margin-right: .15rem; }}
.ref {{ margin-bottom: .5rem; }}
.ref b {{ color: {ESCURO}; }}
table.desvios {{ border-collapse: collapse; width: 100%; font-size: .86rem; }}
table.desvios th {{ text-align: left; font-weight: 600; color: {ESCURO}; background: {FUNDO}; padding: .45rem .6rem; }}
table.desvios td {{ border-bottom: 1px solid {BORDA}; padding: .45rem .6rem; vertical-align: top; color: {TEXTO}; }}
table.desvios td:first-child {{ font-weight: 600; color: {ESCURO}; white-space: nowrap; }}
div[data-testid="stMultiSelect"] label {{ display: none; }}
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
c_tit, c_f1, c_f2, c_f3 = st.columns([2.2, 1, 1, 1], vertical_alignment="center")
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
    ["O survey", "Amostra", "QP1: métricas usadas", "QP2: efeitos adversos", "Metodologia e desvios"])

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
        with st.container(border=True, height=560):
            titulo("Objetivo")
            nota("Caracterizar quais métricas os times de desenvolvimento usam de fato e quais efeitos adversos "
                 "os profissionais relatam, em empresas que atuam no Brasil (objetivo no modelo GQM).")
            st.write("")
            titulo("Questões de pesquisa")
            nota("<b>QP1.</b> Quais métricas os times usam de fato? A adoção de métricas DORA muda com o porte da "
                 "empresa?<br>M1: uso de cada métrica. M2: uso de ao menos uma DORA, até 249 × 250+ funcionários.")
            st.write("")
            nota("<b>QP2.</b> Quem trabalha em empresas que usam métricas para avaliar o desempenho individual "
                 "relata mais efeitos adversos?<br>M3: média de EA1 a EA4, Sim × Não em U4.")
            st.write("")
            titulo("Por que estudar isso")
            nota("Métricas ajudam a decidir, mas quando viram meta podem distorcer o trabalho (Lei de Goodhart). "
                 "Os levantamentos brasileiros recentes têm amostras pequenas ou só olham empresas grandes.")
    with m:
        with st.container(border=True, height=560):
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
        with st.container(border=True, height=560):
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
                layout(fig, 300, showlegend=True, legend=dict(orientation="h", y=-0.14, x=0),
                       yaxis=dict(range=[0, 55]))
                fig.update_xaxes(tickformat="%d/%m", dtick=86400000 * 2, showgrid=False)
                mostrar(fig)
                ordenado = dados.sort_values("data_hora")
                meio = len(ordenado) // 2
                pri, seg = ordenado.iloc[:meio], ordenado.iloc[meio:]
                nota(f"<b>Primeira × segunda metade das respostas</b> (aproximação da não resposta): usam DORA "
                     f"{br(100 * pri['usa_dora'].mean(), 0)}% e {br(100 * seg['usa_dora'].mean(), 0)}%; mediana "
                     f"de M3 {br(pri['M3'].median())} e {br(seg['M3'].median())} (n = {len(pri)} e {len(seg)}).")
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
                            error_x=dict(type="data", symmetric=False, array=uso["IC95% sup"] - uso["%"],
                                         arrayminus=uso["%"] - uso["IC95% inf"], color=CINZA, thickness=1.2, width=3),
                            customdata=uso[["n", "IC95% inf", "IC95% sup"]],
                            hovertemplate="%{y}: %{x:.0f}% (n = %{customdata[0]}), IC 95% "
                                          "%{customdata[1]:.0f}–%{customdata[2]:.0f}%<extra></extra>")
                ref = uso.dropna(subset=["Menezes et al. (%)"])
                fig.add_scatter(x=ref["Menezes et al. (%)"], y=ref["Métrica"], mode="markers",
                                marker=dict(symbol="diamond", size=10, color=LARANJA, line=dict(width=1, color="#fff")),
                                hovertemplate="Menezes et al. (2024): %{x:.0f}%<extra></extra>")
                layout(fig, 465, xaxis=dict(range=[0, 100], ticksuffix="%", side="top"), bargap=0.3)
                mostrar(fig)
                nota(f'Barra: % dos respondentes, com IC 95% de Wilson. <b style="color:{PRIMARIA}">Roxo</b>: '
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
                     "de falha de mudança ou MTTR. H0: a adoção independe do porte.")
                bloco_teste(q1, n)

# ---------- QP2 ----------
if q2 is not None:
    with aba_qp2:
        e, d = st.columns([1.3, 1])
        with e:
            with st.container(border=True, height=330):
                titulo(f"Concordância com cada frase sobre o time{recorte}")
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
                layout(fig, 260, barmode="relative", showlegend=True,
                       legend=dict(orientation="h", y=-0.2, x=0, font=dict(size=11)),
                       xaxis=dict(range=[-100, 100], tickvals=[-100, -50, 0, 50, 100],
                                  ticktext=["100%", "50%", "0", "50%", "100%"]), yaxis=dict(autorange="reversed"))
                mostrar(fig)
            with st.container(border=True, height=235):
                itens = dados[[c + "_n" for c in a.EA]]
                alfa = a.cronbach(itens)
                sem = a.cronbach_sem_item(itens)
                titulo(f"Confiabilidade do construto: α de Cronbach = {br(alfa)}")
                fig = go.Figure()
                fig.add_vrect(x0=0.70, x1=1, fillcolor=VERDE, opacity=0.08, line_width=0,
                              annotation_text="aceito (≥ 0,70)", annotation_position="top left",
                              annotation_font=dict(size=11, color=VERDE))
                nomes = [f"sem {c[:3]}" for c in sem] + ["EA1 a EA4"]
                valores = list(sem.values()) + [alfa]
                fig.add_bar(x=valores, y=nomes, orientation="h", width=0.5,
                            marker_color=[CINZA] * len(sem) + [PRIMARIA], text=[br(v) for v in valores],
                            textposition="outside")
                layout(fig, 170, xaxis=dict(range=[0, 1]), yaxis=dict(autorange="reversed"))
                mostrar(fig)
        with d:
            with st.container(border=True, height=575):
                titulo("Efeitos adversos por uso em avaliação individual")
                grupos = {"Sim": VERMELHO, "Não": VERDE, "Não sei": CINZA}
                fig = go.Figure()
                for g, c in grupos.items():
                    v = dados.loc[dados["U4"] == g, "M3"]
                    if len(v):
                        fig.add_box(y=v, name=f"{g} (n = {len(v)})", boxpoints="all", jitter=0.45, pointpos=0,
                                    marker=dict(color=c, size=9, opacity=0.85), line=dict(color=c, width=1.5),
                                    fillcolor="rgba(0,0,0,0)")
                layout(fig, 300, yaxis=dict(range=[0.8, 5.2], tickvals=[1, 2, 3, 4, 5],
                                            ticktext=["1 discordo", "2", "3 neutro", "4", "5 concordo"]))
                mostrar(fig)
                if "n_sim" in q2:
                    nota(f'Escore M3: média de EA1 a EA4. Mediana Sim {br(q2["med_sim"])}, Não {br(q2["med_nao"])}. '
                         f'"Não sei" ({q2["nao_sei"]}) aparece, mas fica fora do teste. r &gt; 0 indica escores '
                         'maiores no grupo Sim. H0: M3 igual nos dois grupos.')
                bloco_teste(q2, n)

# ---------- Metodologia ----------
with aba_metodo:
    inicio, fim = bruto["data_hora"].min(), bruto["data_hora"].max()
    alfa_total = a.cronbach(validas[[c + "_n" for c in a.EA]])
    teste_q1 = a.teste_qp1(validas).get("teste", "-").split(" (")[0]
    e, d = st.columns([1.6, 1])
    with e:
        with st.container(border=True, height=575):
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
            st.write("")
            titulo("Como os dados foram tratados")
            nota("Fonte: exportação bruta do Google Forms (data/respostas.csv), lida direto pelo dashboard. "
                 "Limpeza na ordem do protocolo; duplicata exata = mesmas respostas com horário diferente. "
                 f"Testes: χ² ou Fisher com φ (QP1), Mann-Whitney com r (QP2), Holm nos dois. "
                 f"Recortes com menos de {MINIMO} respostas ficam ocultos.")
    with d:
        with st.container(border=True, height=575):
            titulo("Limitações")
            for t, texto in [
                ("Não resposta e autosseleção", "Quem se interessa por métricas tende a responder mais. A aba "
                 "Amostra compara a primeira e a segunda metade das respostas."),
                ("Viés de rede", "A amostra vem da rede dos autores (canal de origem, P8) e não representa a "
                 "população. A margem de erro é só uma aproximação."),
                ("Poder estatístico", "Com grupos pequenos, só efeitos grandes seriam detectados. Resultado não "
                 "significativo não prova ausência de efeito."),
                ('"Não sei" em U4', "O pré-teste já indicava dúvida entre uso formal e informal; essas respostas "
                 "ficam fora da QP2."),
            ]:
                st.markdown(f'<p class="nota ref"><b>{t}.</b> {texto}</p>', unsafe_allow_html=True)
