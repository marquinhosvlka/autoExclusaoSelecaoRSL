import streamlit as st
import pandas as pd
import google.generativeai as genai
import json
import time

# --- CONFIGURAÇÃO DA API ---
API_KEY = "API_KEY_AQUI"  # Substitua pela sua chave de API
genai.configure(api_key=API_KEY)

# Configuração para resposta em JSON e segurança
generation_config = {
  "temperature": 0,
  "response_mime_type": "application/json",
}

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]

model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    generation_config=generation_config,
    safety_settings=safety_settings
)

# --- INTERFACE STREAMLIT ---
st.set_page_config(page_title="Triagem RSL IA - Batch Mode", layout="wide")

st.title("🧪 Triagem Automatizada para RSL (Modo Batch)")

col1, col2 = st.columns(2)
with col1:
    inc_criteria = st.text_area("✅ Critérios de INCLUSÃO", height=150)
with col2:
    exc_criteria = st.text_area("❌ Critérios de EXCLUSÃO", height=150)

uploaded_file = st.file_uploader("Suba o arquivo CSV", type=["csv"])

if uploaded_file and inc_criteria and exc_criteria:
    df = pd.read_csv(uploaded_file)
    cols = df.columns.tolist()
    
    c1, c2 = st.columns(2)
    with c1:
        title_col = st.selectbox("Coluna do Título", cols, index=cols.index('title') if 'title' in cols else 0)
    with c2:
        abs_col = st.selectbox("Coluna do Resumo", cols, index=cols.index('abstract') if 'abstract' in cols else 0)

    if st.button("🚀 Iniciar Análise em Lote"):
        all_results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        batch_size = 5  # Número de artigos por chamada
        total_rows = len(df)

        for i in range(0, total_rows, batch_size):
            # Seleciona o lote de artigos
            batch_df = df.iloc[i:i+batch_size]
            current_batch_num = (i // batch_size) + 1
            status_text.text(f"Processando Lote {current_batch_num}... (Artigos {i} a {min(i+batch_size, total_rows)})")
            
            # Monta o texto do lote para o prompt único
            artigos_input = ""
            for idx, row in batch_df.iterrows():
                artigos_input += f"ID: {idx} | Título: {row[title_col]} | Resumo: {row[abs_col]}\n---\n"

            prompt = f"""
            Você é um assistente de pesquisa em Revisão Sistemática. 
            Analise os {len(batch_df)} artigos abaixo com base nos critérios:
            
            INCLUSÃO: {inc_criteria}
            EXCLUSÃO: {exc_criteria}

            DADOS DOS ARTIGOS:
            {artigos_input}

            Retorne obrigatoriamente uma LISTA de objetos JSON no formato:
            [
              {{"id": id_original, "decisao": "INCLUIR" ou "EXCLUIR", "motivo": "justificativa curta"}}
            ]
            """

            try:
                response = model.generate_content(prompt)
                # Converte a resposta texto em lista de dicionários
                batch_data = json.loads(response.text)
                all_results.extend(batch_data)
                
                # Pausa obrigatória para o plano gratuito (5 RPM = 1 chamada a cada 12 segundos)
                if i + batch_size < total_rows:
                    time.sleep(12) 

            except Exception as e:
                st.error(f"Erro no lote {current_batch_num}: {e}")
                # Em caso de erro, preenche o lote com a mensagem de erro para não desalinharem as linhas
                for idx_err in batch_df.index:
                    all_results.append({"id": idx_err, "decisao": "ERRO", "motivo": str(e)})

            progress_bar.progress(min((i + batch_size) / total_rows, 1.0))

        # --- PROCESSAMENTO FINAL DOS DADOS ---
        # Criamos um DataFrame com os resultados da IA
        results_df = pd.DataFrame(all_results)
        
        # Unimos com o DataFrame original baseado na ordem (reset_index garante o alinhamento)
        final_df = pd.concat([df.reset_index(drop=True), results_df[['decisao', 'motivo']]], axis=1)
        
        st.success("✅ Análise Finalizada!")
        
        # Estatísticas
        st.metric("Total Analisado", len(final_df))
        st.metric("Incluídos", len(final_df[final_df['decisao'] == 'INCLUIR']))
        
        st.dataframe(final_df[[title_col, 'decisao', 'motivo']])
        
        # Download
        csv = final_df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Baixar Planilha Completa", csv, "triagem_finalizada_batch.csv", "text/csv")