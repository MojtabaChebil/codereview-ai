"""CodeReview AI – Streamlit front end."""

import html
import os

import streamlit as st

from reviewer.demo import SAMPLE_CODE, sample_review
from reviewer.github import EXTENSIONS, GitHubError, fetch_file
from reviewer.i18n import t
from reviewer.limits import LIMIT_PER_HOUR, check_limit
from reviewer.llm import MAX_CODE_CHARS, ReviewError, review_code
from reviewer.prompts import FOCUS_AREAS
from reviewer.providers import PROVIDERS, make_client
from reviewer.report import to_markdown
from reviewer.schema import Review, Severity

st.set_page_config(
    page_title="CodeReview AI",
    page_icon=":material/rate_review:",
    layout="wide",
    initial_sidebar_state="collapsed",
)


SEVERITY = {
    Severity.critical: ("red", "#E5484D", "#FF7A7E"),
    Severity.major: ("orange", "#EF7D16", "#FFA552"),
    Severity.minor: ("yellow", "#C99400", "#F5C542"),
    Severity.info: ("blue", "#2F7DF6", "#7DB0FF"),
}
LANGUAGES = sorted(set(EXTENSIONS.values()))

st.markdown(
    """
    <style>
      [data-testid="stHeader"] {background: transparent}
      [data-testid="stSidebarCollapsedControl"] {display: none}
      .block-container {padding-top: 2.2rem; max-width: 1280px}

      .brand {display:flex; align-items:center; gap:.55rem; font-weight:800; font-size:1.15rem}
      .brand svg {display:block}
      .hero h1 {font-size: clamp(2.3rem, 4.6vw, 3.8rem); line-height:1.04; letter-spacing:-0.035em;
                padding:0; margin: 2.2rem 0 .9rem; max-width: 15ch}
      .hero p {color:#5A5378; font-size:1.1rem; line-height:1.6; max-width: 60ch; margin-bottom: 1.6rem}
      .demo {border-left:3px solid #5B3CF5; padding:.15rem 0 .15rem .9rem; color:#5A5378;
             font-size:.95rem; margin: 0 0 1.4rem; max-width: 75ch}

      /* Cards */
      .st-key-input_card, .st-key-result_card {background:#fff; border-color:#E4DFF3 !important;
             box-shadow: 0 1px 2px rgba(25,20,47,.05), 0 12px 32px -18px rgba(25,20,47,.35)}

      /* The code input looks like an editor */
      .stTextArea textarea {background:#17132B !important; color:#E9E5FF !important; caret-color:#B9A8FF;
             font-family:"JetBrains Mono", ui-monospace, monospace !important; font-size:.86rem; line-height:1.65;
             white-space:pre; overflow-x:auto}
      .stTextArea textarea::placeholder {color:#7D7699}
      .stTextArea [data-baseweb="textarea"] {border-color:#17132B !important}

      .stButton button[kind="primary"] {font-weight:700; padding:.65rem 1rem; font-size:1rem}

      /* Score */
      .score {display:flex; align-items:baseline; gap:.3rem; font-weight:800; line-height:1}
      .score b {font-size:4.2rem; letter-spacing:-0.04em}
      .score span {font-size:1.3rem; color:#8A83A6}
      .meta {color:#5A5378; font-size:.92rem; margin-top:.35rem}
      .bar {display:flex; height:10px; border-radius:99px; overflow:hidden; background:#EEEAF8; margin:.9rem 0 .7rem}
      .legend {display:flex; flex-wrap:wrap; gap:.4rem 1rem; font-size:.9rem; color:#3B3459; margin-bottom:1.2rem}
      .legend i {display:inline-block; width:.65rem; height:.65rem; border-radius:3px; margin-right:.35rem}

      /* Annotated code – the centre piece */
      .annot {background:#17132B; border-radius:12px; padding:.7rem 0; max-height:760px; overflow:auto;
              margin-bottom:1.6rem;
              font-family:"JetBrains Mono", ui-monospace, monospace; font-size:.8rem; line-height:1.7; color:#E9E5FF}
      .annot .row {display:flex; border-left:3px solid transparent; padding-right:1rem}
      .annot .no {flex:0 0 3rem; text-align:right; padding-right:1rem; color:#5F5880; user-select:none}
      .annot .src {white-space:pre; flex:1}
      .annot .note {margin:.15rem 1rem .5rem 3.2rem; padding:.35rem .7rem; border-radius:8px;
              font-family:"Bricolage Grotesque", sans-serif; font-size:.85rem; line-height:1.4;
              background:rgba(255,255,255,.06); white-space:normal}
      .annot .note b {font-weight:700; margin-right:.4rem}

      .muted {color:#5A5378}
      .waiting {color:#5A5378; padding: 3rem 1rem; text-align:center; line-height:1.6}
    </style>
    """,
    unsafe_allow_html=True,
)


def secret(name: str) -> str:
    try:
        return st.secrets.get(name, "") or os.getenv(name, "")
    except Exception: 
        return os.getenv(name, "")


def annotated_code(code: str, review: Review, tx: dict) -> str:
    """The reviewed code with each issue pinned below its line."""
    notes: dict[int, list] = {}
    for issue in review.sorted_issues():
        if issue.line:
            notes.setdefault(issue.line, []).append(issue)
    rows = []
    for no, line in enumerate(code.splitlines(), start=1):
        flagged = notes.get(no, [])
        border = SEVERITY[flagged[0].severity][2] if flagged else "transparent"
        tint = "background:rgba(255,255,255,.05);" if flagged else ""
        rows.append(
            f'<div class="row" style="border-left-color:{border};{tint}">'
            f'<span class="no">{no}</span><span class="src">{html.escape(line) or " "}</span></div>'
        )
        for issue in flagged:
            color = SEVERITY[issue.severity][2]
            rows.append(
                f'<div class="note"><b style="color:{color}">{tx["severity"][issue.severity.value]}</b>'
                f"{html.escape(issue.title)}</div>"
            )
    return f'<div class="annot">{"".join(rows)}</div>'


LOGO = """<svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true">
  <rect width="26" height="26" rx="7" fill="#19142F"/>
  <rect x="6" y="7" width="14" height="2.2" rx="1.1" fill="#8F7BFF"/>
  <rect x="9" y="11.9" width="11" height="2.2" rx="1.1" fill="#FF7A7E"/>
  <rect x="6" y="16.8" width="9" height="2.2" rx="1.1" fill="#8F7BFF"/>
</svg>"""

# ---------- header ----------
brand_col, lang_col = st.columns([5, 1], vertical_alignment="center")
with lang_col:
    lang = (st.segmented_control("Language", ["EN", "DE"], default="EN", label_visibility="collapsed") or "EN").lower()
tx = t(lang)
brand_col.markdown(f'<div class="brand">{LOGO}{tx["title"]}</div>', unsafe_allow_html=True)

st.markdown(
    f'<div class="hero"><h1>{tx["headline"]}</h1><p>{tx["tagline"]}</p></div>',
    unsafe_allow_html=True,
)

if "code" not in st.session_state:
    st.session_state.code = ""
if "detected_lang" not in st.session_state:
    st.session_state.detected_lang = ""

left, right = st.columns([1, 1], gap="large")

# ---------- input ----------
with left, st.container(border=True, key="input_card"):
    source = st.radio(tx["source"], [tx["paste"], tx["github"]], horizontal=True, label_visibility="collapsed")
    if source == tx["github"]:
        url = st.text_input(tx["url_label"], placeholder="https://github.com/user/repo/blob/main/app.py")
        if st.button(tx["load"]) and url:
            try:
                code, detected = fetch_file(url)
                st.session_state.code = code
                st.session_state.detected_lang = detected
                st.success(tx["loaded"].format(n=len(code.splitlines())))
            except GitHubError as exc:
                st.error(str(exc))

    if st.button(tx["try_example"], icon=":material/code:"):
        st.session_state.code = SAMPLE_CODE
        st.session_state.detected_lang = "python"

    code = st.text_area(
        tx["code_label"],
        key="code",
        height=340,
        max_chars=MAX_CODE_CHARS,
        label_visibility="collapsed",
        placeholder="def hello():\n    ...",
    )

    c1, c2 = st.columns([1, 2])
    options = [tx["auto"]] + LANGUAGES
    default_idx = options.index(st.session_state.detected_lang) if st.session_state.detected_lang in options else 0
    language = c1.selectbox(tx["language"], options, index=default_idx)
    focus = c2.multiselect(
        tx["focus"],
        list(FOCUS_AREAS),
        default=list(FOCUS_AREAS),
        format_func=lambda f: tx["focus_names"][f],
    )

    with st.expander(tx["ai_settings"]):
        provider_id = st.selectbox(tx["provider"], list(PROVIDERS), format_func=lambda p: PROVIDERS[p].name)
        provider = PROVIDERS[provider_id]
        k1, k2 = st.columns(2)
        user_key = k1.text_input(tx["api_key"], type="password", help=tx["api_key_help"], key=f"key_{provider_id}")
        model = k2.text_input(tx["model"], value=provider.default_model, key=f"model_{provider_id}")
        st.caption(f"[{tx['get_key']}]({provider.key_url})")

    run = st.button(tx["review"], type="primary", use_container_width=True)

api_key = user_key or secret(provider.secret_name)
demo_mode = not api_key

# ---------- review ----------
if run:
    if not code.strip():
        st.session_state.pop("review", None)
        left.warning(tx["empty"])
    elif demo_mode:
        st.session_state.review = sample_review(lang)
        st.session_state.reviewed_code = code
    elif not user_key and not check_limit(st.session_state.setdefault("review_times", []))[0]:
        
        _, minutes = check_limit(st.session_state["review_times"])
        right.warning(tx["limit"].format(n=LIMIT_PER_HOUR, minutes=minutes))
    else:
        with right, st.spinner(tx["reviewing"]):
            try:
                st.session_state.review = review_code(
                    code,
                    language="" if language == tx["auto"] else language,
                    focus=focus,
                    output_lang=lang,
                    client=make_client(provider_id, api_key),
                    model=model,
                )
                st.session_state.reviewed_code = code
            except ReviewError as exc:
                st.session_state.pop("review", None)
                right.error(str(exc))
            except Exception as exc: 
                st.session_state.pop("review", None)
                right.error(f"{provider.name}: {exc}")

# ---------- results ----------
review = st.session_state.get("review")
with right:
    if demo_mode:
        st.markdown(f'<p class="demo">{tx["demo_banner"]}</p>', unsafe_allow_html=True)

    if not review:
        with st.container(border=True, key="result_card"):
            st.markdown(f'<p class="waiting">{tx["waiting"]}</p>', unsafe_allow_html=True)
    else:
        counts = review.count_by_severity()
        total = sum(counts.values()) or 1
        bar = "".join(
            f'<span style="width:{n / total * 100:.1f}%;background:{SEVERITY[s][1]}"></span>'
            for s, n in counts.items()
            if n
        )
        legend = "".join(
            f'<span><i style="background:{SEVERITY[s][1]}"></i>{tx["severity"][s.value]} {n}</span>'
            for s, n in counts.items()
        )
        with st.container(border=True, key="result_card"):
            st.markdown(
                f'<div class="score"><b>{review.score}</b><span>/10</span></div>'
                f'<div class="meta">{tx["score"]} · {tx["language"]}: {html.escape(review.language)}</div>'
                f'<div class="bar">{bar}</div><div class="legend">{legend}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(f"#### {tx['summary']}")
            st.write(review.summary)
            if review.strengths:
                st.markdown(f"**{tx['strengths']}**")
                for s in review.strengths:
                    st.markdown(f"- {s}")

        st.markdown(f"#### {tx['annotated']}")
        st.markdown(annotated_code(st.session_state.get("reviewed_code", ""), review, tx), unsafe_allow_html=True)

        st.markdown(f"#### {tx['issues']} ({len(review.issues)})")
        if not review.issues:
            st.success(tx["no_issues"])
        for issue in review.sorted_issues():
            color = SEVERITY[issue.severity][0]
            where = f" · {tx['line']} {issue.line}" if issue.line else ""
            with st.expander(f":{color}-badge[{tx['severity'][issue.severity.value]}] {issue.title}{where}"):
                st.caption(issue.category)
                st.markdown(f"**{tx['why']}:** {issue.explanation}")
                st.markdown(f"**{tx['fix']}:** {issue.suggestion}")

        if review.improved_code:
            with st.expander(tx["improved"], icon=":material/auto_fix_high:"):
                st.code(review.improved_code, language=review.language)

        st.download_button(
            tx["download"],
            to_markdown(review, tx),
            file_name="code-review.md",
            mime="text/markdown",
            icon=":material/download:",
            use_container_width=True,
        )

st.markdown(
    f'<p class="muted" style="margin-top:3rem;font-size:.9rem">{tx["footer"]} · '
    '<a href="https://mojtabachebil.vercel.app">Portfolio</a> · <a href="https://github.com/MojtabaChebil">GitHub</a></p>',
    unsafe_allow_html=True,
)
