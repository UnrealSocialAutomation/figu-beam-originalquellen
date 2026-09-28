"""Shared visual theme for the local and public Streamlit apps."""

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

div[data-testid="stFormSubmitButton"] button:hover,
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

[data-testid="stVerticalBlockBorderWrapper"] button,
[data-testid="stVerticalBlockBorderWrapper"] a {
    min-height: 2.6rem;
    border: 2px solid var(--archive-black);
    border-radius: 0;
    font-weight: 600;
}

[data-testid="stVerticalBlockBorderWrapper"] button {
    background: var(--archive-coral);
    color: var(--archive-black);
}

[data-testid="stVerticalBlockBorderWrapper"] a {
    background: var(--archive-blue);
    color: var(--archive-paper);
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