# 📄 Docling AI Document Structurer & RAG Analyzer

Um aplicativo web moderno, intuitivo e de nível de produção desenvolvido em **Python** e **Streamlit**, projetado para converter documentos complexos, desorganizados e densos em dados altamente estruturados (Markdown e JSON), integrando análise preditiva de tokens para Inteligência Artificial.

O core do projeto utiliza o **Docling** (da IBM) combinado com o **tiktoken** (da OpenAI). Juntos, eles superam os OCRs tradicionais ao compreender o layout real dos documentos, extraindo tabelas complexas e gerando métricas exatas de consumo para LLMs e pipelines de RAG (Retrieval-Augmented Generation).

---

## ✨ Funcionalidades

* **Upload Multiformato:** Suporte nativo para PDFs, arquivos do Office (DOCX, PPTX) e imagens (PNG, JPG, JPEG).
* **Análise de Layout Avançada:** Detecta títulos, parágrafos, cabeçalhos, rodapés e preserva a hierarquia natural de leitura.
* **Extração Avançada de Tabelas:** Converte tabelas complexas e planilhas em Markdown limpo (`| coluna |`), pronto para processamento de IA sem perda de contexto.
* **Análise Preditiva de Tokens (RAG-Ready):** Medição em tempo real da quantidade exata de tokens gerados com base no modelo `gpt-4o`. O sistema avisa o desenvolvedor se o documento cabe em um prompt direto ou se precisará passar por uma estratégia de fragmentação (*chunking*).
* **Exportação Estruturada:** Disponibiliza o download imediato dos dados limpos em **Markdown** (padrão ouro para prompts) e **JSON** (com suporte a schemas completos).
* **Desempenho Otimizado:** Configuração sênior com cache de recursos (`st.cache_resource`) que otimiza o processamento e evita o recarregamento desnecessário de modelos de IA entre interações.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.10+**
* **Streamlit:** Para a interface de usuário (Front-end rápido e responsivo).
* **Docling (IBM AI Tools):** Motor de inteligência artificial para análise de layout e OCR.
* **tiktoken (OpenAI):** Tokenizador BPE de alta performance (escrito em Rust/Python) para auditoria e contagem de contexto de IA.

---

## 🚀 Como Executar o Projeto

1. Instale as dependências obrigatórias:
   ```bash
   pip install -r requirements.txt
