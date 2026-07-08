"""
app.py
Interface Streamlit para conversão de documentos via Docling.
"""
import json
import logging
import streamlit as st

from document_processor import DoclingProcessor, ConversionResult

# ---------------------------------------------------------------------------
# Configuração global
# ---------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO)

st.set_page_config(
    page_title="Docling AI Structurer",
    page_icon="📄",
    layout="wide",
)

ACCEPTED_TYPES = ["pdf", "docx", "pptx", "png", "jpg", "jpeg"]


# ---------------------------------------------------------------------------
# Inicialização com cache (evita recarregar o modelo a cada interação)
# ---------------------------------------------------------------------------

@st.cache_resource
def get_processor() -> DoclingProcessor:
    """
    Usa st.cache_resource em vez de st.session_state para armazenar o
    processador: o objeto é criado uma única vez por sessão do servidor
    e compartilhado entre reruns, sem serialização desnecessária.
    """
    return DoclingProcessor(do_ocr=False, do_table_structure=True)


# ---------------------------------------------------------------------------
# Componentes de UI (cada função tem uma única responsabilidade)
# ---------------------------------------------------------------------------

def render_header() -> None:
    st.title("📄 Docling AI Document Structurer")
    st.subheader("Converta documentos complexos em dados prontos para LLMs")
    st.markdown(
        "Utiliza os modelos avançados do **Docling** para extrair layouts, "
        "tabelas e texto de forma estruturada. Ideal para pipelines de RAG e IA."
    )


def render_uploader():
    """Renderiza o widget de upload e retorna o arquivo selecionado (ou None)."""
    return st.file_uploader(
        "Escolha um documento (PDF, DOCX, PPTX, Imagens...)",
        type=ACCEPTED_TYPES,
    )


def render_results(results: ConversionResult, base_name: str) -> None:
    """Renderiza as abas com os resultados da conversão."""
    st.write("### 📊 Dados Extraídos")

    col_md, col_json = st.columns(2)
    with col_md:
        st.metric(
            label="Tokens no formato Markdown",
            value=f"{results.markdown_tokens:,}",
        )
    with col_json:
        st.metric(
            label="Tokens no formato JSON",
            value=f"{results.json_tokens:,}",
        )

    if results.markdown_tokens > 800:
        st.warning(
            "O documento gerou um Markdown longo e é recomendado dividi-lo em "
            "pedaços (chunks) menores de 500 a 800 tokens antes de salvar no "
            "banco de vetores."
        )
    else:
        st.success(
            "O documento é pequeno e está pronto para ser injetado diretamente "
            "em qualquer janela de contexto de LLM."
        )

    st.write("---")

    tab_md, tab_json = st.tabs(
        ["📝 Visualização Markdown (Ideal para LLMs)", "💻 JSON Estruturado"]
    )

    with tab_md:
        st.markdown("#### Conteúdo em Markdown (com tabelas e hierarquia preservadas)")
        st.code(results.markdown, language="markdown")
        st.download_button(
            label="📥 Baixar Markdown",
            data=results.markdown,
            file_name=f"{base_name}_structured.md",
            mime="text/markdown",
        )

    with tab_json:
        st.markdown("#### Schema completo do documento")
        st.json(results.json)
        json_str = json.dumps(results.json, indent=2, ensure_ascii=False)
        st.download_button(
            label="📥 Baixar JSON",
            data=json_str,
            file_name=f"{base_name}_layout.json",
            mime="application/json",
        )


def process_and_store(uploaded_file) -> None:
    """Executa a conversão e persiste o resultado na session_state."""
    processor = get_processor()
    with st.spinner(
        "Analisando layout, aplicando OCR e extraindo tabelas... "
        "(Isso pode levar alguns segundos)"
    ):
        try:
            st.session_state.results = processor.process_file(uploaded_file)
            st.success("Documento processado com sucesso!")
        except ValueError as exc:
            st.error(f"Arquivo inválido: {exc}")
        except Exception as exc:
            st.error(f"Erro inesperado ao processar o documento: {exc}")
            logging.exception("Falha na conversão de '%s'", uploaded_file.name)


# ---------------------------------------------------------------------------
# Orquestrador principal
# ---------------------------------------------------------------------------

def main() -> None:
    render_header()
    uploaded_file = render_uploader()

    if uploaded_file is None:
        st.session_state.pop("results", None)   # limpa resultado anterior
        return

    st.info(f"Arquivo selecionado: **{uploaded_file.name}**")

    if st.button("🚀 Processar Documento", type="primary"):
        process_and_store(uploaded_file)

    if "results" in st.session_state:
        base_name = uploaded_file.name.rsplit(".", 1)[0]
        render_results(st.session_state.results, base_name)


if __name__ == "__main__":
    main()
