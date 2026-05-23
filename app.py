# ======================================================
# MVP - Análise de Fraude Financeira com IA Generativa
# Projeto simples para Hackathon de Ciência de Dados e IA
# ======================================================

import os
import pandas as pd
import streamlit as st
import plotly.express as px
from openai import OpenAI
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env, como a chave da OpenAI
load_dotenv()

# Configuração visual da página
st.set_page_config(
    page_title="Fraude Financeira com IA",
    page_icon="💳",
    layout="wide"
)

# -----------------------------
# Funções auxiliares
# -----------------------------

@st.cache_data
def carregar_dados(arquivo):
    """Carrega o CSV e mantém em cache para deixar o app mais rápido."""
    return pd.read_csv(arquivo)


def preparar_resumo(df):
    """Cria um resumo simples dos dados para enviar para a IA."""
    total_transacoes = len(df)
    total_fraudes = int(df["isFraud"].sum()) if "isFraud" in df.columns else 0
    percentual_fraude = (total_fraudes / total_transacoes) * 100 if total_transacoes > 0 else 0

    fraude_por_tipo = (
        df.groupby("type")["isFraud"]
        .agg(["count", "sum", "mean"])
        .reset_index()
        .sort_values("sum", ascending=False)
        if "type" in df.columns and "isFraud" in df.columns
        else pd.DataFrame()
    )

    valor_total = df["amount"].sum() if "amount" in df.columns else 0
    valor_fraudes = df.loc[df["isFraud"] == 1, "amount"].sum() if "amount" in df.columns and "isFraud" in df.columns else 0

    texto = f"""
    Total de transações: {total_transacoes}
    Total de fraudes: {total_fraudes}
    Percentual de fraude: {percentual_fraude:.2f}%
    Valor total movimentado: {valor_total:,.2f}
    Valor movimentado em fraudes: {valor_fraudes:,.2f}

    Fraudes por tipo de transação:
    {fraude_por_tipo.to_string(index=False)}
    """
    return texto


def chamar_ia(prompt_usuario, resumo_dados):
    """Envia um prompt para a OpenAI e retorna a resposta da IA.

    A chave da API fica no arquivo .env.
    Isso evita deixar a chave exposta diretamente no código.
    """
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "cole_sua_api_key_aqui":
        return (
            "⚠️ API Key não encontrada. Crie um arquivo .env na raiz do projeto "
            "e coloque: OPENAI_API_KEY=sua_chave_aqui"
        )

    client = OpenAI(api_key=api_key)

    resposta = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Você é uma assistente de dados. Responda em português, de forma simples, didática e objetiva."
            },
            {
                "role": "user",
                "content": f"""
                Analise os dados resumidos abaixo e responda à pergunta do usuário.

                RESUMO DOS DADOS:
                {resumo_dados}

                PERGUNTA OU TAREFA:
                {prompt_usuario}
                """
            }
        ],
        temperature=0.3
    )

    return resposta.choices[0].message.content


def classificar_suspeita(row):
    """Regra simples para marcar transações suspeitas.

    A ideia é deixar o MVP fácil de explicar:
    - se já está marcada como fraude na base, é suspeita;
    - se for TRANSFER ou CASH_OUT com valor alto, também entra como alerta.
    """
    if row.get("isFraud", 0) == 1:
        return "Fraude confirmada na base"

    if row.get("type") in ["TRANSFER", "CASH_OUT"] and row.get("amount", 0) > 200000:
        return "Suspeita por regra simples"

    return "Sem alerta"


# -----------------------------
# Tela inicial
# -----------------------------

st.title("💳 MVP - Análise de Fraude Financeira com IA")
st.write(
    "Este sistema analisa transações financeiras, identifica possíveis fraudes "
    "e usa IA Generativa para gerar insights e responder perguntas sobre os dados."
)

st.info(
    "Projeto criado como MVP simples para hackathon, com foco em clareza, funcionamento e apresentação."
)

# -----------------------------
# Upload/carregamento dos dados
# -----------------------------

st.sidebar.header("📁 Carregamento da base")
arquivo_enviado = st.sidebar.file_uploader("Envie o arquivo CSV do Kaggle", type=["csv"])

caminho_padrao = "data/onlinefraud.csv"

if arquivo_enviado is not None:
    df = carregar_dados(arquivo_enviado)
elif os.path.exists(caminho_padrao):
    df = carregar_dados(caminho_padrao)
else:
    st.warning("Envie o CSV do Kaggle na barra lateral ou coloque o arquivo em data/onlinefraud.csv.")
    st.stop()

# Criar uma amostra para deixar o app leve em computadores simples
limite_linhas = st.sidebar.slider("Quantidade de linhas para analisar", 1000, min(len(df), 200000), min(len(df), 50000), step=1000)
df = df.head(limite_linhas).copy()

# Aplicar regra simples de suspeita
if "alerta" not in df.columns:
    df["alerta"] = df.apply(classificar_suspeita, axis=1)

# -----------------------------
# Dashboard básico
# -----------------------------

st.header("📊 Dashboard básico")

col1, col2, col3, col4 = st.columns(4)

total_transacoes = len(df)
total_fraudes = int(df["isFraud"].sum()) if "isFraud" in df.columns else 0
percentual_fraude = (total_fraudes / total_transacoes) * 100 if total_transacoes > 0 else 0
valor_total = df["amount"].sum() if "amount" in df.columns else 0

col1.metric("Total de transações", f"{total_transacoes:,}".replace(",", "."))
col2.metric("Qtd. de fraudes", f"{total_fraudes:,}".replace(",", "."))
col3.metric("% de fraude", f"{percentual_fraude:.2f}%")
col4.metric("Valor movimentado", f"R$ {valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

aba1, aba2, aba3 = st.tabs(["Tipos de transação", "Fraudes por tipo", "Transações suspeitas"])

with aba1:
    if "type" in df.columns:
        transacoes_tipo = df["type"].value_counts().reset_index()
        transacoes_tipo.columns = ["Tipo", "Quantidade"]
        fig = px.bar(transacoes_tipo, x="Tipo", y="Quantidade", title="Quantidade de transações por tipo")
        st.plotly_chart(fig, use_container_width=True)

with aba2:
    if "type" in df.columns and "isFraud" in df.columns:
        fraudes_tipo = df.groupby("type")["isFraud"].sum().reset_index()
        fraudes_tipo.columns = ["Tipo", "Fraudes"]
        fig = px.bar(fraudes_tipo, x="Tipo", y="Fraudes", title="Fraudes por tipo de transação")
        st.plotly_chart(fig, use_container_width=True)

with aba3:
    st.write("Abaixo estão transações marcadas por uma regra simples de alerta.")
    suspeitas = df[df["alerta"] != "Sem alerta"]
    st.dataframe(suspeitas.head(50), use_container_width=True)

# -----------------------------
# Insights com IA
# -----------------------------

st.header("🤖 Insights com IA")
resumo_dados = preparar_resumo(df)

if st.button("Gerar insights automáticos"):
    with st.spinner("Gerando análise com IA..."):
        prompt_insights = "Gere insights sobre fraudes, padrões suspeitos, riscos e melhorias possíveis."
        insights = chamar_ia(prompt_insights, resumo_dados)
        st.write(insights)

# -----------------------------
# Resumo executivo automático
# -----------------------------

st.header("🧾 Resumo automático executivo")

if st.button("Gerar resumo executivo"):
    with st.spinner("Gerando resumo executivo..."):
        prompt_resumo = "Crie um resumo executivo com: visão geral, principais riscos e possíveis impactos financeiros."
        resumo = chamar_ia(prompt_resumo, resumo_dados)
        st.write(resumo)

# -----------------------------
# Campo de perguntas
# -----------------------------

st.header("💬 Pergunte aos dados")
pergunta = st.text_input("Digite sua pergunta sobre os dados:", placeholder="Ex: Qual tipo de transação possui mais fraude?")

if st.button("Responder pergunta"):
    if pergunta.strip() == "":
        st.warning("Digite uma pergunta antes de continuar.")
    else:
        with st.spinner("A IA está analisando sua pergunta..."):
            resposta = chamar_ia(pergunta, resumo_dados)
            st.write(resposta)

# -----------------------------
# Explicação simples do MVP
# -----------------------------

with st.expander("📌 Como este MVP funciona?"):
    st.write(
        "O sistema carrega a base de transações, calcula indicadores simples, "
        "cria gráficos e usa IA Generativa para transformar os números em explicações fáceis. "
        "A detecção de suspeita usa uma regra simples, ideal para um primeiro MVP."
    )
