#!/usr/bin/env python3
"""Minimal local Streamlit UI for the SQLite FTS5 PDF index."""

from __future__ import annotations

import sqlite3
import os
from pathlib import Path
import subprocess
import sys

import streamlit as st


ROOT = Path(__file__).resolve().parent
INDEX_PATH = ROOT / "catalog" / "search-index.sqlite3"
DOCUMENTS_PATH = (ROOT / "documents").resolve()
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
    5_000,
    10_000,
    20_000,
    50_000,
    100_000,
    200_000,
    500_000,
    1_000_000,
    2_000_000,
)


def make_fts_query(query: str, literal: bool) -> str:
    if not literal:
        return query
    return '"' + query.replace('"', '""') + '"'


def format_result_limit(value: int) -> str:
    if value >= 1_000:
        return f"{value // 1_000}K"
    return str(value)


def search_index(query: str, literal: bool, limit: int) -> list[sqlite3.Row]:
    connection = sqlite3.connect(INDEX_PATH)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute(
            """
            SELECT p.local_path, p.page_number, p.ocr_used,
                   d.title, d.original_url, d.sha256, d.rights_status,
                   snippet(pages, 3, '[', ']', '...', 32) AS snippet,
                   bm25(pages) AS rank
            FROM pages AS p
            JOIN documents AS d ON d.local_path = p.local_path
            WHERE pages MATCH ?
            ORDER BY rank
            LIMIT ?
            """,
            (make_fts_query(query, literal), limit),
        ).fetchall()
    finally:
        connection.close()


def get_index_stats() -> tuple[int, int]:
    connection = sqlite3.connect(INDEX_PATH)
    try:
        document_count = connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        page_count = connection.execute("SELECT COUNT(*) FROM pages").fetchone()[0]
        return document_count, page_count
    finally:
        connection.close()


def get_local_pdf_path(local_path: str) -> Path | None:
    pdf_path = (ROOT / local_path).resolve()
    try:
        pdf_path.relative_to(DOCUMENTS_PATH)
    except ValueError:
        return None
    return pdf_path if pdf_path.is_file() else None


def open_pdf_with_default_app(pdf_path: Path) -> None:
    if sys.platform == "win32":
        startfile = getattr(os, "startfile")
        startfile(str(pdf_path))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(pdf_path)])
    else:
        subprocess.Popen(["xdg-open", str(pdf_path)])


def show_result(row: sqlite3.Row) -> None:
    st.markdown(f"**{row['local_path']} · Seite {row['page_number']}**")
    st.text(row["snippet"])

    details = f"Rechte: {row['rights_status']} · SHA-256: {row['sha256']}"
    if row["ocr_used"]:
        details += " · OCR"
    st.caption(details)

    pdf_path = get_local_pdf_path(row["local_path"])
    if pdf_path:
        button_key = f"open-pdf-{row['local_path']}-{row['page_number']}"
        if st.button("PDF lokal öffnen", key=button_key):
            try:
                open_pdf_with_default_app(pdf_path)
                st.success("PDF wurde mit der Standardanwendung geöffnet.")
            except OSError as error:
                st.error(f"PDF konnte nicht geöffnet werden: {error}")
    st.link_button("Originalquelle öffnen", row["original_url"])


def main() -> None:
    st.set_page_config(page_title="FIGU/BEAM PDF-Suche", page_icon="🔎", layout="wide")
    st.title("FIGU/BEAM PDF-Suche")
    st.caption("Kleine lokale Demo für den SQLite-FTS5-Index")

    if not INDEX_PATH.is_file():
        st.warning("Der Suchindex wurde noch nicht erstellt.")
        st.code("python scripts/build_search_index.py\nstreamlit run app.py", language="powershell")
        st.stop()

    document_count, page_count = get_index_stats()
    with st.sidebar:
        st.subheader("Index")
        st.metric("Dokumente", document_count)
        st.metric("Seiten", page_count)

    with st.form("search_form"):
        query = st.text_input(
            "Suchbegriff",
            value=st.session_state.get("search_query", "Apophis"),
            placeholder="z. B. Frieden",
        )
        literal = st.checkbox(
            "Als exakte Phrase suchen",
            value=st.session_state.get("search_literal", False),
        )
        stored_limit = st.session_state.get("search_limit", 20)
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
            st.session_state.pop("search_query", None)
            st.info("Bitte einen Suchbegriff eingeben.")
            return
        st.session_state["search_query"] = normalized_query
        st.session_state["search_literal"] = literal
        st.session_state["search_limit"] = limit

    search_query = st.session_state.get("search_query")
    if not search_query:
        st.info("Suchbegriff eingeben und Suche starten.")
        return

    try:
        rows = search_index(
            search_query,
            st.session_state.get("search_literal", False),
            st.session_state.get("search_limit", 20),
        )
    except sqlite3.OperationalError as error:
        st.error(f"Ungültige FTS5-Suche: {error}")
        return

    st.subheader(f"{len(rows)} Treffer")
    if not rows:
        st.info("Keine Treffer gefunden.")
        return

    for row in rows:
        with st.container(border=True):
            show_result(row)


if __name__ == "__main__":
    main()