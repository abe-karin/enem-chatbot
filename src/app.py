import streamlit as st
import pandas as pd
import google.generativeai as genai  # type: ignore
from dotenv import load_dotenv
import os
import hashlib
import json
from pathlib import Path

from utils import build_compact_context

# 1. Configurações Iniciais
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))  # type: ignore

# 2. Configuração do Modelo (Usando o que apareceu no seu teste)
model = genai.GenerativeModel('models/gemini-flash-lite-latest')  # type: ignore

# 3. Sistema de Cache de Respostas (Economiza requisições da API)
CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)

def get_cache_key(pergunta: str, contexto: str) -> str:
    """Gera uma chave única para a pergunta + contexto"""
    combined = f"{pergunta.lower().strip()}_{contexto}"
    return hashlib.md5(combined.encode()).hexdigest()

def get_cached_response(cache_key: str) -> str | None:
    """Busca resposta no cache"""
    cache_file = CACHE_DIR / f"{cache_key}.json"
    if cache_file.exists():
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('response')
    return None

def save_to_cache(cache_key: str, pergunta: str, response: str):
    """Salva resposta no cache"""
    cache_file = CACHE_DIR / f"{cache_key}.json"
    with open(cache_file, 'w', encoding='utf-8') as f:
        json.dump({
            'pergunta': pergunta,
            'response': response
        }, f, ensure_ascii=False, indent=2)

# 4. Carregamento de Dados com Cache
@st.cache_data
def load_data():
    return pd.read_parquet("data/enem.parquet")

df = load_data()

# 5. Contador de Requisições (Session State)
if 'request_count' not in st.session_state:
    st.session_state.request_count = 0

# --- INTERFACE STREAMLIT ---
st.title("🤖 Assistente Inteligente de Dados - Censo Enem 2025")

# Alerta de limite de requisições
col1, col2 = st.columns([3, 1])
with col1:
    st.caption("💡 Perguntas repetidas usam cache e não consomem requisições da API")
with col2:
    st.metric("Requisições usadas", st.session_state.request_count, delta=f"de 15")

# Campo de pergunta
pergunta = st.text_input("O que você deseja saber sobre a base de dados?")

if pergunta:
    # Recorte compacto: poucas linhas, poucas colunas e valores truncados.
    dados_relevantes, contexto_str, colunas_usadas = build_compact_context(
        df,
        pergunta,
        max_rows=3,
        max_columns=5,
        max_value_chars=18,
    )

    # Gera chave de cache
    cache_key = get_cache_key(pergunta, contexto_str)
    
    # Verifica se já existe resposta em cache
    cached_response = get_cached_response(cache_key)
    
    if cached_response:
        # Usa resposta do cache (NÃO consome requisição da API!)
        st.success("✅ Resposta recuperada do cache (não consumiu requisição da API)")
        st.markdown("### Resposta:")
        st.write(cached_response)
        
        with st.expander("Ver dados utilizados para esta resposta"):
            st.dataframe(dados_relevantes)
    else:
        # Verifica limite antes de fazer requisição
        if st.session_state.request_count >= 15:
            st.error("🚫 Você atingiu o limite de 15 requisições da API gratuita. Aguarde ou use uma nova chave de API.")
            st.info("💡 Dica: Perguntas já feitas anteriormente usam cache e não contam no limite!")
        else:
            with st.spinner('Analisando dados e gerando resposta...'):
                try:
                    # Montagem do Prompt Otimizado
                    prompt = (
                        "Responda em português, curto e objetivo.\n"
                        f"Pergunta: {pergunta}\n"
                        "Contexto:\n"
                        f"{contexto_str or 'Sem linhas relevantes encontradas.'}\n\n"
                        "Use apenas o contexto acima. Se ele não for suficiente, diga exatamente o que falta."
                    )
                    
                    response = model.generate_content(
                        prompt,
                        generation_config={
                            "max_output_tokens": 220,
                            "temperature": 0.2,
                        },
                    )
                    response_text = response.text
                    
                    # Incrementa contador e salva no cache
                    st.session_state.request_count += 1
                    save_to_cache(cache_key, pergunta, response_text)
                    
                    st.markdown("### Resposta:")
                    st.write(response_text)
                    st.info(f"🔄 Nova requisição realizada. Total usado: {st.session_state.request_count}/15")
                    
                    # Expander para transparência (mostra o que foi enviado para a IA)
                    with st.expander("Ver dados utilizados para esta resposta"):
                        st.dataframe(dados_relevantes)
                        st.caption(f"Colunas usadas: {', '.join(colunas_usadas)}")

                except Exception as e:
                    if "429" in str(e):
                        st.error("⚠️ Limite de requisições atingido. Por favor, aguarde 60 segundos antes de perguntar novamente.")
                    else:
                        st.error(f"Ocorreu um erro inesperado: {e}")

# Rodapé formatado
st.divider()
col1, col2 = st.columns(2)
with col1:
    st.info(f"📊 Base carregada: {len(df)} linhas")
with col2:
    # Conta quantas respostas estão em cache
    cache_count = len(list(CACHE_DIR.glob("*.json")))
    st.info(f"💾 Respostas em cache: {cache_count}")