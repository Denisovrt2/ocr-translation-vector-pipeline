from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class RawDocument:
    document_id: str
    source_type: str
    source_language: str
    raw_text: str
    requires_ocr: bool
    requires_translation: bool


@dataclass
class PipelineResult:
    document_id: str
    extracted_text: str
    cleaned_text: str
    translated_text: str
    chunks: List[str]
    embedding_ready: bool


def extract_text(record: RawDocument) -> str:
    """
    Demo-слой извлечения текста.

    В рабочем контуре здесь может быть:
    - парсинг документа
    - OCR для сканов / PDF
    - fallback-логика для шумных источников
    """
    text = record.raw_text.strip()

    if record.requires_ocr:
        # Публичный demo-смысл: OCR — это не отдельная кнопка,
        # а стадия ingestion pipeline.
        text = text.replace("Gerat", "Gerät")

    return text


def clean_text(text: str) -> str:
    """
    Нормализация текста перед downstream-стадиями.
    """
    return " ".join(text.replace("\n", " ").split())


def translate_if_needed(text: str, source_language: str, requires_translation: bool) -> str:
    """
    Demo-версия translation layer.

    В реальной системе здесь может быть API-перевод части корпуса
    для унификации retrieval-среды.
    """
    if not requires_translation:
        return text

    if source_language.lower() == "de":
        return (
            "Предупреждение: устройство нельзя использовать во влажной среде. "
            "Перед любым обслуживанием необходимо отключить питание."
        )

    return f"[translated] {text}"


def chunk_text(text: str, max_words: int = 12) -> List[str]:
    """
    Простая demo-разбивка на chunks.

    В production-логике чанкинг критичен для:
    - retrieval quality
    - снижения шума
    - качества evidence для RAG
    """
    words = text.split()
    if not words:
        return []

    chunks: List[str] = []
    current: List[str] = []

    for word in words:
        current.append(word)
        if len(current) >= max_words:
            chunks.append(" ".join(current))
            current = []

    if current:
        chunks.append(" ".join(current))

    return chunks


def build_pipeline(record: RawDocument) -> PipelineResult:
    """
    Полный demo ingestion pipeline:

    raw source -> extraction/OCR -> cleaning -> translation -> chunking -> vector-ready output
    """
    extracted_text = extract_text(record)
    cleaned_text = clean_text(extracted_text)
    translated_text = translate_if_needed(
        cleaned_text,
        source_language=record.source_language,
        requires_translation=record.requires_translation,
    )
    chunks = chunk_text(translated_text)

    return PipelineResult(
        document_id=record.document_id,
        extracted_text=extracted_text,
        cleaned_text=cleaned_text,
        translated_text=translated_text,
        chunks=chunks,
        embedding_ready=len(chunks) > 0,
    )


def build_summary(result: PipelineResult) -> Dict[str, object]:
    """
    Публичное summary для GitHub:
    показывает, что downstream AI зависит от качества ingestion.
    """
    return {
        "document_id": result.document_id,
        "stages": [
            "document_parsing",
            "ocr_extraction",
            "text_cleaning",
            "translation_via_api",
            "chunking",
            "vectorization_ready",
        ],
        "chunk_count": len(result.chunks),
        "embedding_ready": result.embedding_ready,
        "product_meaning": (
            "Качество retrieval и AI-ответа начинается не с модели, "
            "а с ingestion pipeline: OCR, перевод, очистка, чанкинг."
        ),
    }


if __name__ == "__main__":
    demo_document = RawDocument(
        document_id="doc_001",
        source_type="scanned_pdf",
        source_language="de",
        raw_text=(
            "Warnung: Das Gerat darf nicht in feuchter Umgebung betrieben werden. "
            "Die Stromversorgung muss vor jeder Wartung getrennt werden."
        ),
        requires_ocr=True,
        requires_translation=True,
    )

    result = build_pipeline(demo_document)
    summary = build_summary(result)

    print(summary)