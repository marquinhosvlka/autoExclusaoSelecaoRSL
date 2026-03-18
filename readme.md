# 📚 Assistente de Triagem RSL com IA
Ferramenta em Python + Streamlit para automatizar a triagem (rastreamento) de Revisões Sistemáticas de Literatura (RSL) usando a API do Google Gemini. Analisa títulos e resumos com base em critérios de inclusão e exclusão personalizados.

## 🚀 Funcionalidades
- **Processamento em lote (5 artigos por vez):** economiza tokens e respeita o rate limit da API gratuita.
- **Integração com Gemini 2.5/3 Flash:** alta velocidade e baixo custo.
- **Saída em JSON nativo:** dados estruturados prontos para planilha.
- **Exportação de dados:** gera CSV final com decisões e justificativas.

## 🛠️ Como instalar e rodar
1) **Pré-requisitos**
	- Tenha Python instalado.
	- (Recomendado) crie um ambiente virtual:

	```bash
	python -m venv venv
	# No Windows
	.\venv\Scripts\activate
	# No Linux/Mac
	source venv/bin/activate
	```

2) **Instale as dependências**

	```bash
	pip install streamlit pandas google-generativeai
	```

3) **Configuração da API**
	- Acesse o Google AI Studio e gere uma API KEY.
	- No arquivo `app.py`, substitua o valor da variável `API_KEY`.

4) **Executar o aplicativo**
	- No terminal, dentro da pasta do projeto, rode:

	```bash
	python -m streamlit run app.py
	```

## 📖 Passo a passo de uso
- **Defina os critérios:** descreva o que faz um artigo ser aceito ou rejeitado.
- **Upload do arquivo:** envie o CSV exportado do Rayyan, PubMed ou Scopus (colunas com `title` e `abstract`).
- **Mapeamento de colunas:** ajuste quais colunas ler, se não forem detectadas automaticamente.
- **Processamento:** clique em **Iniciar Análise em Lote** (há espera de ~12s entre lotes para respeitar 5 req/min).
- **Download:** ao final, clique em **Baixar Planilha Completa** para obter o CSV com decisões e justificativas.

## ⚠️ Avisos importantes
- **Validação humana:** revise especialmente os "Excluídos" para manter o rigor científico da RSL.
- **Segurança:** nunca compartilhe sua API Key publicamente.
- **Filtros de segurança:** configurado como `BLOCK_NONE` para evitar bloqueios indevidos de artigos médicos ou sensíveis.