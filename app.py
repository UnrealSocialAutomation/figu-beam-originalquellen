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

APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --archive-blue: #3e78ad;
    --archive-black: #070707;
    --archive-yellow: #f5c928;
    --archive-teal: #52b998;
    --archive-coral: #df8e87;
    --archive-brown: #b78d68;
    --archive-paper: #ffffff;
    --archive-cloud: #f4f9fc;
}

.stApp {
    background: var(--archive-paper);
    color: var(--archive-black);
    font-family: "Space Grotesk", "Trebuchet MS", sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        linear-gradient(90deg, rgba(62, 120, 173, 0.045) 1px, transparent 1px),
        linear-gradient(rgba(62, 120, 173, 0.045) 1px, transparent 1px),
        var(--archive-paper);
    background-size: 34px 34px;
}

[data-testid="stHeader"] { background: transparent; }

main .block-container {
    max-width: 1280px;
    padding: 3.5rem 4rem 5rem;
}

h1, h2, h3, p, label, button, input {
    font-family: "Space Grotesk", "Trebuchet MS", sans-serif;
}

.app-kicker,
.search-strip,
.side-kicker,
.result-label,
.app-footnote {
    color: var(--archive-blue);
    font-family: "DM Mono", Consolas, monospace;
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.app-kicker {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: 0.75rem;
}

.app-kicker::before {
    width: 2.8rem;
    height: 3px;
    background: var(--archive-blue);
    content: "";
}

.app-title {
    max-width: 850px;
    color: var(--archive-blue);
    font-size: clamp(2.7rem, 6vw, 5.8rem);
    font-weight: 700;
    letter-spacing: -0.045em;
    line-height: 0.95;
}

.app-title span { color: var(--archive-coral); }

.app-subtitle {
    max-width: 680px;
    margin: 1.4rem 0 2.2rem;
    color: var(--archive-black);
    font-family: "DM Mono", Consolas, monospace;
    font-size: 0.88rem;
    line-height: 1.55;
    text-transform: uppercase;
}

section[data-testid="stSidebar"] {
    border-right: 5px solid var(--archive-blue);
    background: var(--archive-cloud);
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding: 1.2rem 1rem 2rem;
}

section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: var(--archive-black);
    font-weight: 700;
}

section[data-testid="stSidebar"] [data-testid="stMetric"] {
    margin-bottom: 0.7rem;
    border: 2px solid var(--archive-black);
    border-left: 8px solid var(--archive-coral);
    background: var(--archive-paper);
    box-shadow: 5px 5px 0 var(--archive-yellow);
}

section[data-testid="stSidebar"] [data-testid="stMetric"]:nth-of-type(2) {
    border-left-color: var(--archive-teal);
    box-shadow: 5px 5px 0 var(--archive-brown);
}

section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
    color: var(--archive-blue);
    font-weight: 700;
}

section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
    color: var(--archive-black);
    font-family: "DM Mono", Consolas, monospace;
    text-transform: uppercase;
}

.side-kicker {
    margin: 1.5rem 0 0.35rem;
    color: var(--archive-coral);
    font-weight: 500;
}

section[data-testid="stSidebar"] [data-testid="stCheckbox"] label p {
    color: var(--archive-black);
    font-size: 0.85rem;
}

section[data-testid="stSidebar"] input[type="checkbox"] {
    accent-color: var(--archive-blue);
}

section[data-testid="stSidebar"] [data-testid="stCheckbox"] > label > div:first-of-type {
    border-color: var(--archive-blue);
    border-radius: 0;
    background: var(--archive-paper);
}

section[data-testid="stSidebar"] [data-testid="stCheckbox"] > label[data-selected="true"] > div:first-of-type {
    border-color: var(--archive-blue);
    background: var(--archive-blue) !important;
}

.search-strip {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 1rem 0 0.8rem;
    padding: 0.8rem 1rem;
    border: 2px solid var(--archive-black);
    border-bottom: 5px solid var(--archive-blue);
    background: var(--archive-paper);
}

.search-dots { display: flex; gap: 0.4rem; }
.search-dots i { width: 0.65rem; height: 0.65rem; border-radius: 50%; background: var(--archive-coral); }
.search-dots i:nth-child(2) { background: var(--archive-yellow); }
.search-dots i:nth-child(3) { background: var(--archive-teal); }

div[data-testid="stForm"] {
    border: 2px solid var(--archive-black);
    background: var(--archive-paper);
    box-shadow: 10px 10px 0 var(--archive-yellow);
    padding: 1.25rem 1.35rem 1rem;
}

div[data-testid="stForm"] label p {
    color: var(--archive-black);
    font-weight: 600;
}

div[data-baseweb="input"] {
    border: 2px solid var(--archive-black);
    border-radius: 0;
    background: var(--archive-paper);
}

div[data-baseweb="input"]:focus-within {
    border-color: var(--archive-teal);
    box-shadow: 0 0 0 2px var(--archive-teal);
}

div[data-testid="stSlider"] [role="slider"] { background: var(--archive-blue); }
div[data-testid="stSlider"] [data-testid="stTickBar"] div { color: var(--archive-black); }
div[data-testid="stSlider"] [role="group"] > div > div:nth-child(2) {
    background: var(--archive-coral) !important;
}

button[kind="primary"] {
    min-height: 3rem;
    border: 2px solid var(--archive-black);
    border-radius: 0;
    background: var(--archive-blue);
    color: var(--archive-paper);
    font-weight: 700;
}

div[data-testid="stFormSubmitButton"] button {
    min-height: 3rem;
    border: 2px solid var(--archive-black);
    border-radius: 0;
    background: var(--archive-blue);
    color: var(--archive-paper);
    font-weight: 700;
}

div[data-testid="stFormSubmitButton"] button:hover {
    border-color: var(--archive-black);
    background: var(--archive-coral);
    color: var(--archive-black);
}

button[kind="primary"]:hover {
    border-color: var(--archive-black);
    background: var(--archive-coral);
    color: var(--archive-black);
}

.result-label {
    margin: 2.2rem 0 0.6rem;
    color: var(--archive-coral);
}

[data-testid="stVerticalBlockBorderWrapper"] {
    margin-bottom: 1.2rem;
    border: 2px solid var(--archive-black);
    border-radius: 0;
    background: var(--archive-paper);
    box-shadow: 7px 7px 0 var(--archive-teal);
}

[data-testid="stVerticalBlockBorderWrapper"] strong { color: var(--archive-blue); }

[data-testid="stVerticalBlockBorderWrapper"] pre {
    border-left: 5px solid var(--archive-brown);
    border-radius: 0;
    background: #fbf7f2;
    color: var(--archive-black);
}

[data-testid="stVerticalBlockBorderWrapper"] button {
    min-height: 2.6rem;
    border: 2px solid var(--archive-black);
    border-radius: 0;
    background: var(--archive-coral);
    color: var(--archive-black);
    font-weight: 600;
}

[data-testid="stVerticalBlockBorderWrapper"] a {
    min-height: 2.6rem;
    border: 2px solid var(--archive-black);
    border-radius: 0;
    background: var(--archive-blue);
    color: var(--archive-paper);
    font-weight: 600;
    text-decoration: none;
}

[data-testid="stVerticalBlockBorderWrapper"] button:hover,
[data-testid="stVerticalBlockBorderWrapper"] a:hover {
    background: var(--archive-yellow);
    color: var(--archive-black);
}

[data-testid="stAlert"] { border-radius: 0; border: 2px solid var(--archive-black); }
[data-testid="stAlert"] svg { color: var(--archive-blue); }

.app-footnote {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    margin-top: 3rem;
    padding-top: 1rem;
    border-top: 2px solid var(--archive-black);
    color: var(--archive-blue);
}

@media (max-width: 720px) {
    main .block-container { padding: 2rem 1.1rem 3rem; }
    .app-title { font-size: 3rem; }
    .app-footnote { flex-direction: column; gap: 0.3rem; }
}
</style>
"""


def make_fts_query(query: str, literal: bool) -> str:
    if not literal:
        return query
    return '"' + query.replace('"', '""') + '"'


def format_result_limit(value: int) -> str:
    if value >= 1_000:
        return f"{value // 1_000}K"
    return str(value)


def get_document_folders() -> tuple[str, ...]:
    return tuple(
        sorted(
            path.name
            for path in DOCUMENTS_PATH.iterdir()
            if path.is_dir()
        )
    )


def folder_state_key(folder: str) -> str:
    return f"folder-selected-{folder}"


def set_all_folders(document_folders: tuple[str, ...]) -> None:
    all_selected = st.session_state["all-folders-selected"]
    for folder in document_folders:
        st.session_state[folder_state_key(folder)] = all_selected


def search_index(
    query: str,
    literal: bool,
    limit: int,
    selected_folders: list[str],
) -> list[sqlite3.Row]:
    if not selected_folders:
        return []

    folder_conditions = " OR ".join("p.local_path LIKE ?" for _ in selected_folders)
    folder_parameters = [f"documents/{folder}/%" for folder in selected_folders]
    connection = sqlite3.connect(INDEX_PATH)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute(
            f"""
            SELECT p.local_path, p.page_number, p.ocr_used,
                   d.title, d.original_url, d.sha256, d.rights_status,
                   snippet(pages, 3, '[', ']', '...', 32) AS snippet,
                   bm25(pages) AS rank
            FROM pages AS p
            JOIN documents AS d ON d.local_path = p.local_path
            WHERE pages MATCH ?
              AND ({folder_conditions})
            ORDER BY rank
            LIMIT ?
            """,
            (make_fts_query(query, literal), *folder_parameters, limit),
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
    st.markdown(
        f"<div class=\"result-label\">SOURCE / SEITE {row['page_number']}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(f"**{row['local_path']} · Seite {row['page_number']}**")
    st.text(row["snippet"])

    details = f"Rechte: {row['rights_status']} · SHA-256: {row['sha256']}"
    if row["ocr_used"]:
        details += " · OCR"
    st.caption(details)

    pdf_path = get_local_pdf_path(row["local_path"])
    pdf_column, source_column = st.columns(2, gap="small")
    with pdf_column:
        if pdf_path:
            button_key = f"open-pdf-{row['local_path']}-{row['page_number']}"
            if st.button("PDF lokal öffnen", key=button_key):
                try:
                    open_pdf_with_default_app(pdf_path)
                    st.success("PDF wurde mit der Standardanwendung geöffnet.")
                except OSError as error:
                    st.error(f"PDF konnte nicht geöffnet werden: {error}")
    with source_column:
        st.link_button("Originalquelle öffnen", row["original_url"])


def main() -> None:
    st.set_page_config(page_title="FIGU/BEAM Originalquellen", layout="wide")
    st.markdown(APP_CSS, unsafe_allow_html=True)
    st.markdown(
        """
        <div class="app-kicker">Originalquellen / offen erweitert</div>
        <div class="app-title">FIGU / BEAM <span>Originalquellen</span></div>
        <p class="app-subtitle">Ein unabhängiges Archiv deutscher FIGU- und BEAM-Texte · gesammelt, katalogisiert und bereit zum Weiterbauen.</p>
        """,
        unsafe_allow_html=True,
    )

    if not INDEX_PATH.is_file():
        st.warning("Der Suchindex wurde noch nicht erstellt.")
        st.code("python scripts/build_search_index.py\nstreamlit run app.py", language="powershell")
        st.stop()

    document_count, page_count = get_index_stats()
    document_folders = get_document_folders()
    with st.sidebar:
        st.markdown('<div class="side-kicker">Index / Katalog</div>', unsafe_allow_html=True)
        st.metric("Dokumente", document_count)
        st.metric("Seiten", page_count)
        st.markdown('<div class="side-kicker">Quellenordner</div>', unsafe_allow_html=True)
        st.caption("Nur ausgewählte Ordner werden durchsucht.")
        for folder in document_folders:
            state_key = folder_state_key(folder)
            if state_key not in st.session_state:
                st.session_state[state_key] = True
        st.session_state["all-folders-selected"] = all(
            st.session_state[folder_state_key(folder)] for folder in document_folders
        )
        st.checkbox(
            "Alle",
            key="all-folders-selected",
            on_change=set_all_folders,
            args=(document_folders,),
        )
        selected_folders = []
        for folder in document_folders:
            state_key = folder_state_key(folder)
            if st.checkbox(folder, key=state_key):
                selected_folders.append(folder)
        st.caption(f"{len(selected_folders)} von {len(document_folders)} Ordnern aktiv")

    st.markdown(
        """
        <div class="search-strip">
            <span>SQLite / Full-Text Search</span>
            <span class="search-dots"><i></i><i></i><i></i></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
    if not selected_folders:
        st.warning("Bitte mindestens einen Ordner auswählen.")
        return

    try:
        rows = search_index(
            search_query,
            st.session_state.get("search_literal", False),
            st.session_state.get("search_limit", 20),
            selected_folders,
        )
    except sqlite3.OperationalError as error:
        st.error(f"Ungültige FTS5-Suche: {error}")
        return

    st.markdown(
        f'<div class="result-label">{len(rows)} Treffer / seitenweise PDF-Ergebnisse</div>',
        unsafe_allow_html=True,
    )
    if not rows:
        st.info("Keine Treffer gefunden.")
        return

    for row in rows:
        with st.container(border=True):
            show_result(row)

    st.markdown(
        """
        <div class="app-footnote">
            <span>Unabhängiges Community-Archiv</span>
            <span>Quellenrechte bleiben unberührt</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()