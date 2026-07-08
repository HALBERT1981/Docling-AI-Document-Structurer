"""
document_processor.py
Módulo responsável pela conversão de documentos usando a biblioteca Docling.
"""
import json
import os
import tempfile
import logging
from pathlib import Path
from dataclasses import dataclass, field

import tiktoken

from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Tipos de saída
# ---------------------------------------------------------------------------

@dataclass
class ConversionResult:
    """Resultado estruturado de uma conversão de documento."""
    markdown: str
    json: dict
    source_filename: str
    page_count: int = 0
    warnings: list[str] = field(default_factory=list)
    markdown_tokens: int = 0
    json_tokens: int = 0


# ---------------------------------------------------------------------------
# Configuração do pipeline (Single Responsibility + Open/Closed)
# ---------------------------------------------------------------------------

def build_pdf_pipeline_options(
    do_ocr: bool = False,
    do_table_structure: bool = True,
) -> PdfPipelineOptions:
    """
    Constrói as opções de pipeline para PDFs.

    Separar a construção das opções em uma função pura facilita
    testes unitários e permite extensão sem modificar o conversor.
    """
    options = PdfPipelineOptions(
        do_ocr=do_ocr,
        do_table_structure=do_table_structure,
    )
    return options


def build_converter(pdf_options: PdfPipelineOptions) -> DocumentConverter:
    """
    Instancia o DocumentConverter com as opções de formato corretas.

    Usa PdfFormatOption (tipado) em vez de um dicionário genérico,
    o que é a API correta a partir das versões recentes do Docling.
    """
    return DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_options),
        }
    )


# ---------------------------------------------------------------------------
# Processador principal
# ---------------------------------------------------------------------------

class DoclingProcessor:
    """
    Encapsula a lógica de conversão de documentos via Docling.

    Responsabilidade única: receber um arquivo e retornar um ConversionResult.
    A configuração do pipeline é delegada às funções auxiliares acima.
    """

    SUPPORTED_EXTENSIONS: frozenset[str] = frozenset(
        {".pdf", ".docx", ".pptx", ".png", ".jpg", ".jpeg"}
    )

    def __init__(self, do_ocr: bool = False, do_table_structure: bool = True) -> None:
        pdf_options = build_pdf_pipeline_options(
            do_ocr=do_ocr,
            do_table_structure=do_table_structure,
        )
        self._converter = build_converter(pdf_options)
        self._encoder = tiktoken.encoding_for_model("gpt-4o")
        logger.info(
            "DoclingProcessor inicializado | OCR=%s | table_structure=%s",
            do_ocr,
            do_table_structure,
        )

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------

    def process_file(self, uploaded_file) -> ConversionResult:
        """
        Converte um arquivo enviado pelo Streamlit em um ConversionResult.

        Garante limpeza do arquivo temporário via `finally`,
        independentemente de erros durante a conversão.
        """
        suffix = Path(uploaded_file.name).suffix.lower()
        self._validate_extension(suffix, uploaded_file.name)

        tmp_path = self._write_temp_file(uploaded_file, suffix)
        try:
            return self._convert(tmp_path, source_filename=uploaded_file.name)
        finally:
            self._cleanup(tmp_path)

    # ------------------------------------------------------------------
    # Métodos internos
    # ------------------------------------------------------------------

    def _validate_extension(self, suffix: str, filename: str) -> None:
        if suffix not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Formato não suportado: '{suffix}'. "
                f"Formatos aceitos: {sorted(self.SUPPORTED_EXTENSIONS)}"
            )

    def _write_temp_file(self, uploaded_file, suffix: str) -> Path:
        """Persiste o buffer do Streamlit em um arquivo temporário e retorna o Path."""
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            return Path(tmp.name)

    def _convert(self, tmp_path: Path, source_filename: str) -> ConversionResult:
        logger.info("Convertendo: %s", source_filename)
        result = self._converter.convert(str(tmp_path))
        doc = result.document

        markdown_text = doc.export_to_markdown()
        json_dict = doc.export_to_dict()
        json_text = json.dumps(json_dict, ensure_ascii=False)

        markdown_tokens = len(self._encoder.encode(markdown_text))
        json_tokens = len(self._encoder.encode(json_text))

        return ConversionResult(
            markdown=markdown_text,
            json=json_dict,
            source_filename=source_filename,
            markdown_tokens=markdown_tokens,
            json_tokens=json_tokens,
        )

    def _cleanup(self, path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except OSError as exc:
            logger.warning("Não foi possível remover arquivo temporário %s: %s", path, exc)
