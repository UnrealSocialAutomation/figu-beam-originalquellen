#!/usr/bin/env python3
"""Streamlit Community Cloud catalog backed by original-source URLs."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

import streamlit as st


ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "catalog" / "documents.json"


def is_https_url(value: str) -> bool:
    parsed = urlsplit(value)
    return (
        parsed.scheme.lower() == "https"
        and parsed.hostname is not None
        and parsed.username is None
        and parsed.password is None
    )


@st.cache_data
def load_documents() -> list[dict[str, str]]:
    with CATALOG_PATH.open(encoding="utf-8") as file_handle:
        documents = json.load(file_handle)
    if not isinstance(documents, list):
        raise ValueError("The public catalog must contain a JSON list.")
    return [
        document
        for document in documents
        if isinstance(document, dict)
        and is_https_url(str(document.get("original_url", "")))
    ]


def document_label(document: dict[str, str]) -> str:
    title = document.get("title") or document.get("filename") or "Untitled document"
    filename = document.get("filename", "")
    return f"{title} ({filename})" if filename and filename != title else title


def main() -> None:
    st.set_page_config(page_title="FIGU / BEAM Originalquellen", layout="wide")
    st.title("FIGU / BEAM Originalquellen")
    st.caption("Unabhängiger Katalog mit Dokumentansicht über die jeweilige Originalquelle.")

    if not CATALOG_PATH.is_file():
        st.error("Der öffentliche Katalog fehlt. Erstellen Sie das Community-Cloud-Bundle erneut.")
        st.stop()

    documents = sorted(load_documents(), key=lambda document: document_label(document).casefold())
    if not documents:
        st.warning("Im öffentlichen Katalog sind keine Dokumente mit gültiger HTTPS-Quelle vorhanden.")
        return

    with st.sidebar:
        st.metric("Dokumente", len(documents))
        search_text = st.text_input("Katalogsuche", placeholder="Titel, Autor oder Dateiname")
        categories = sorted({document.get("category", "") for document in documents} - {""})
        selected_category = st.selectbox("Sammlung", ["Alle Sammlungen", *categories])

    normalized_search = search_text.strip().casefold()
    filtered_documents = [
        document
        for document in documents
        if (selected_category == "Alle Sammlungen" or document.get("category") == selected_category)
        and (
            not normalized_search
            or normalized_search
            in " ".join(
                document.get(field, "")
                for field in ("title", "author", "filename", "category")
            ).casefold()
        )
    ]

    st.caption(f"{len(filtered_documents)} Dokumente gefunden")
    if not filtered_documents:
        st.info("Keine passenden Dokumente gefunden.")
        return

    selected_index = st.selectbox(
        "Dokument",
        range(len(filtered_documents)),
        format_func=lambda index: document_label(filtered_documents[index]),
    )
    document = filtered_documents[selected_index]

    st.subheader(document.get("title") or document.get("filename") or "Untitled document")
    details = [
        value
        for value in (
            document.get("author"),
            document.get("language"),
            document.get("category"),
        )
        if value
    ]
    if details:
        st.write(" · ".join(details))
    if document.get("rights_status"):
        st.caption(f"Rechte-Status im Katalog: {document['rights_status']}")

    pdf_column, source_column = st.columns(2)
    with pdf_column:
        st.link_button("Original-PDF öffnen", document["original_url"], use_container_width=True)
    with source_column:
        source_page = document.get("source_page", "")
        if is_https_url(source_page):
            st.link_button("Quellseite öffnen", source_page, use_container_width=True)

    st.pdf(document["original_url"], height=700)
    st.caption("Die PDF-Ansicht lädt die Datei von der Originalquelle; lokale PDF-Kopien sind nicht Teil dieses Deployments.")


if __name__ == "__main__":
    main()