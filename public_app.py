#!/usr/bin/env python3
"""Streamlit Community Cloud catalog backed by original-source URLs."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

import streamlit as st
from app_theme import APP_CSS


ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "catalog" / "documents.json"
RESULT_LIMIT_OPTIONS = (
    5,
    10,
    20,
    50,
    100,
    200,
    500,
    1_000,
    2_000,
)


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


def category_state_key(category: str) -> str:
    return f"catalog-folder-selected-{category}"


def set_all_categories(categories: tuple[str, ...]) -> None:
    selected = st.session_state["catalog-all-selected"]
    for category in categories:
        st.session_state[category_state_key(category)] = selected


def matches_query(document: dict[str, str], query: str, literal: bool) -> bool:
    searchable_text = " ".join(
        document.get(field, "")
        for field in ("title", "author", "filename", "category", "source_host")
    ).casefold()
    normalized_query = query.casefold().strip()
    if literal:
        return normalized_query in searchable_text
    return all(term in searchable_text for term in normalized_query.split())


def format_result_limit(value: int) -> str:
    return f"{value // 1_000}K" if value >= 1_000 else str(value)


def main() -> None:
    st.set_page_config(page_title="FIGU / BEAM Originalquellen", layout="wide")
    st.markdown(APP_CSS, unsafe_allow_html=True)
    st.markdown(
        """
        <div class="app-kicker">Originalquellen / offen erweitert</div>
        <div class="app-title">FIGU / BEAM <span>Originalquellen</span></div>
        <p class="app-subtitle">Ein unabhängiges Archiv deutscher FIGU- und BEAM-Texte · gesammelt, katalogisiert und bereit zum Weiterbauen.</p>
        """,
        unsafe_allow_html=True,
    )

    if not CATALOG_PATH.is_file():
        st.error("Der öffentliche Katalog fehlt. Erstellen Sie das Community-Cloud-Bundle erneut.")
        st.stop()

    documents = sorted(load_documents(), key=lambda document: document_label(document).casefold())
    if not documents:
        st.warning("Im öffentlichen Katalog sind keine Dokumente mit gültiger HTTPS-Quelle vorhanden.")
        return

    categories = tuple(sorted({document.get("category", "") for document in documents} - {""}))
    with st.sidebar:
        st.markdown('<div class="side-kicker">Index / Katalog</div>', unsafe_allow_html=True)
        st.metric("Dokumente", len(documents))
        st.metric("Sammlungen", len(categories))
        st.markdown('<div class="side-kicker">Quellenordner</div>', unsafe_allow_html=True)
        st.caption("Nur ausgewählte Sammlungen werden durchsucht.")

        for category in categories:
            state_key = category_state_key(category)
            if state_key not in st.session_state:
                st.session_state[state_key] = True
        st.session_state["catalog-all-selected"] = all(
            st.session_state[category_state_key(category)] for category in categories
        )
        st.checkbox(
            "Alle",
            key="catalog-all-selected",
            on_change=set_all_categories,
            args=(categories,),
        )
        selected_categories = []
        for category in categories:
            if st.checkbox(category, key=category_state_key(category)):
                selected_categories.append(category)
        st.caption(f"{len(selected_categories)} von {len(categories)} Sammlungen aktiv")

    st.markdown(
        """
        <div class="search-strip">
            <span>Katalog / Metadatensuche</span>
            <span class="search-dots"><i></i><i></i><i></i></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("catalog_search_form"):
        query = st.text_input(
            "Suchbegriff",
            value=st.session_state.get("catalog-search-query", ""),
            placeholder="z. B. Frieden",
        )
        literal = st.checkbox(
            "Als exakte Phrase suchen",
            value=st.session_state.get("catalog-search-literal", False),
        )
        stored_limit = st.session_state.get("catalog-search-limit", 20)
        if stored_limit not in RESULT_LIMIT_OPTIONS:
            stored_limit = 20
        limit = st.select_slider(
            "Maximale Treffer",
            options=RESULT_LIMIT_OPTIONS,
            value=stored_limit,
            format_func=format_result_limit,
        )
        submitted = st.form_submit_button("Suchen", type="primary")

    if submitted:
        normalized_query = query.strip()
        if not normalized_query:
            st.session_state.pop("catalog-search-query", None)
            st.info("Bitte einen Suchbegriff eingeben.")
            return
        st.session_state["catalog-search-query"] = normalized_query
        st.session_state["catalog-search-literal"] = literal
        st.session_state["catalog-search-limit"] = limit

    search_query = st.session_state.get("catalog-search-query")
    if not search_query:
        st.info("Suchbegriff eingeben und Suche starten.")
        return
    if not selected_categories:
        st.warning("Bitte mindestens eine Sammlung auswählen.")
        return

    literal_search = st.session_state.get("catalog-search-literal", False)
    filtered_documents = [
        document
        for document in documents
        if document.get("category") in selected_categories
        and matches_query(document, search_query, literal_search)
    ]
    filtered_documents.sort(key=document_label)

    st.markdown(
        f'<div class="result-label">{len(filtered_documents)} Treffer / Katalogeinträge</div>',
        unsafe_allow_html=True,
    )
    if not filtered_documents:
        st.info("Keine passenden Dokumente gefunden.")
        return

    result_limit = st.session_state.get("catalog-search-limit", 20)
    for document in filtered_documents[:result_limit]:
        with st.container(border=True):
            st.markdown('<div class="result-label">Dokument / Originalquelle</div>', unsafe_allow_html=True)
            st.markdown(f"**{document.get('title') or document.get('filename') or 'Untitled document'}**")
            st.markdown(f"{document.get('filename', '')} · {document.get('category', '')}")
            details = [
                value
                for value in (
                    document.get("author"),
                    document.get("language"),
                    document.get("rights_status"),
                )
                if value
            ]
            if details:
                st.caption(" · ".join(details))

            pdf_column, source_column = st.columns(2, gap="small")
            with pdf_column:
                st.link_button("Original-PDF öffnen", document["original_url"], use_container_width=True)
            with source_column:
                source_page = document.get("source_page", "")
                if is_https_url(source_page):
                    st.link_button("Originalquelle öffnen", source_page, use_container_width=True)

    st.markdown(
        """
        <div class="app-footnote">
            <span>Unabhängiges Community-Archiv</span>
            <span>Dokumente öffnen über ihre Originalquelle</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()