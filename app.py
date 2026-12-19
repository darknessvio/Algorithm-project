import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import subprocess
import time
import random
import re
import os
from pathlib import Path

st.set_page_config(
    page_title="Book Search Engine — Interactive Lab",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Dark Mode + Terracotta + Glassmorphism Custom CSS
st.markdown("""
<style>
    /* 1. Hide Streamlit branding (Deploy button, menu, footer) */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header [data-testid="stToolbar"] {visibility: hidden;}
    .stDeployButton {display: none;}

    /* 2. Ambient Glow Background */
    .stApp {
        background:
            radial-gradient(circle at 12% 10%, rgba(224, 122, 95, 0.14), transparent 35%),
            radial-gradient(circle at 88% 85%, rgba(56, 189, 248, 0.08), transparent 38%),
            #090D16;
    }

    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.2rem;
        max-width: 1280px;
    }

    /* 3. Glassmorphic Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.82) 0%, rgba(30, 41, 59, 0.65) 55%, rgba(224, 122, 95, 0.24) 100%);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.10);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
        border-radius: 18px;
        padding: 28px 32px;
        margin-bottom: 24px;
    }
    .hero-title {
        background: linear-gradient(90deg, #FFFFFF 0%, #FDE68A 55%, #E07A5F 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.15rem;
        font-weight: 800;
        margin: 0 0 8px 0;
        letter-spacing: -0.025em;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 1rem;
        margin: 0;
        max-width: 780px;
        line-height: 1.5;
    }

    /* 4. Modern Pill Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: rgba(17, 24, 39, 0.65);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 6px;
        margin-bottom: 18px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        border-radius: 10px;
        padding: 0 18px;
        color: #9CA3AF;
        font-weight: 600;
        border: none !important;
        background: transparent;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #F9FAFB;
        background: rgba(255, 255, 255, 0.06);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #E07A5F 0%, #C8644B 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 14px rgba(224, 122, 95, 0.35);
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* 5. Glass Cards & Big KPI Typography */
    .race-card, .winner-card, .stat-box, .book-card {
        background: rgba(17, 24, 39, 0.62);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
        transition: transform 0.18s ease, border-color 0.2s ease;
    }
    .race-card:hover, .book-card:hover {
        transform: translateY(-2px);
        border-color: rgba(255, 255, 255, 0.18);
    }
    .winner-card {
        border: 1px solid rgba(224, 122, 95, 0.75);
        box-shadow: 0 0 28px rgba(224, 122, 95, 0.20), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }
    .book-card {
        border-left: 4px solid #E07A5F;
        padding: 15px 18px;
        border-radius: 12px;
    }

    .stat-label {
        color: #94A3B8;
        font-size: 0.80rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
    }
    .stat-val {
        color: #F8FAFC;
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        line-height: 1.15;
    }

    /* Highlighted matching characters */
    .hl {
        background: rgba(224, 122, 95, 0.28);
        color: #FFE4DB;
        padding: 1px 5px;
        border-radius: 5px;
        font-weight: 700;
    }

    .badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(224, 122, 95, 0.28), rgba(245, 158, 11, 0.20));
        color: #FDBA74;
        border: 1px solid rgba(224, 122, 95, 0.55);
        border-radius: 999px;
        padding: 2px 11px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        margin-left: 8px;
        vertical-align: middle;
    }

    /* Trace Steps */
    .step-pill {
        background: rgba(30, 41, 59, 0.75);
        border-left: 3px solid #60A5FA;
        color: #E2E8F0;
        padding: 9px 13px;
        border-radius: 8px;
        margin-bottom: 6px;
        font-family: "JetBrains Mono", Consolas, monospace;
        font-size: 0.85rem;
    }
    .step-found {
        background: rgba(16, 185, 129, 0.14);
        border-left: 3px solid #10B981;
        color: #6EE7B7;
        padding: 9px 13px;
        border-radius: 8px;
        margin-bottom: 6px;
        font-family: "JetBrains Mono", Consolas, monospace;
        font-size: 0.85rem;
        font-weight: 600;
    }

    /* Progress Bars */
    .bar-wrap {
        background: rgba(255, 255, 255, 0.07);
        border-radius: 999px;
        height: 10px;
        width: 100%;
        overflow: hidden;
        margin: 10px 0 12px 0;
    }
    .bar-fill-bst {
        background: linear-gradient(90deg, #E07A5F, #F59E0B);
        height: 100%;
        border-radius: 999px;
    }
    .bar-fill-qs {
        background: linear-gradient(90deg, #3B82F6, #38BDF8);
        height: 100%;
        border-radius: 999px;
    }

    /* Primary Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #E07A5F 0%, #C8644B 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        padding: 0.58rem 1.25rem;
        box-shadow: 0 4px 14px rgba(224, 122, 95, 0.28);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(224, 122, 95, 0.42);
        color: #FFFFFF;
    }

    /* Sidebar Polish */
    [data-testid="stSidebar"] {
        background-color: rgba(11, 15, 25, 0.92);
        border-right: 1px solid rgba(255, 255, 255, 0.07);
    }
</style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = BASE_DIR / "sample_books.csv"
BST_MD = BASE_DIR / "BST_PSEUDOCODE.md"
QS_MD = BASE_DIR / "QUICKSORT_PSEUDOCODE.md"
CLI_BIN = BASE_DIR / "build" / ("cli.exe" if os.name == "nt" else "cli")
BENCHMARK_BIN = BASE_DIR / "build" / ("benchmark.exe" if os.name == "nt" else "benchmark")


# ---------- Helpers ----------
def highlight_text(text: str, query: str) -> str:
    if not query.strip():
        return text
    pattern = re.compile(re.escape(query.strip()), re.IGNORECASE)
    return pattern.sub(lambda m: f'<span class="hl">{m.group(0)}</span>', text)


class BSTNode:
    def __init__(self, key, title):
        self.key = key
        self.title = title
        self.left = None
        self.right = None


class BookBST:
    def __init__(self):
        self.root = None
        self.count = 0

    def insert(self, key, title):
        self.count += 1
        if self.root is None:
            self.root = BSTNode(key, title)
            return
        cur = self.root
        while True:
            if key < cur.key:
                if cur.left is None:
                    cur.left = BSTNode(key, title)
                    return
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = BSTNode(key, title)
                    return
                cur = cur.right

    def get_height_and_balance(self):
        def check(node):
            if node is None:
                return 0, True
            lh, lb = check(node.left)
            rh, rb = check(node.right)
            balanced = lb and rb and abs(lh - rh) <= 1
            return 1 + max(lh, rh), balanced
        return check(self.root)

    def search_with_trace(self, target_key):
        steps = []
        visited_keys = []
        comparisons = 0
        cur = self.root
        start = time.perf_counter()
        found = None
        while cur is not None:
            comparisons += 1
            visited_keys.append(cur.key)
            if target_key == cur.key:
                steps.append(("found", f"Step {comparisons}: Matched '{cur.key}' -> {cur.title}"))
                found = (cur.key, cur.title)
                break
            elif target_key < cur.key:
                steps.append(("move", f"Step {comparisons}: '{target_key}' < '{cur.key}' -> Go LEFT"))
                cur = cur.left
            else:
                steps.append(("move", f"Step {comparisons}: '{target_key}' > '{cur.key}' -> Go RIGHT"))
                cur = cur.right
        elapsed_ms = (time.perf_counter() - start) * 1000
        if found is None:
            steps.append(("move", f"End: '{target_key}' not found in BST after {comparisons} comparisons."))
        return found, comparisons, elapsed_ms, steps, visited_keys


def build_bst_figure(root, visited_keys=None, found_key=None, active_step_key=None):
    visited_set = set(visited_keys or [])
    edges = []
    node_info = []

    def layout(node, depth=0, x=0.0, span=4.0):
        if node is None:
            return
        label = node.title.split(" (ID")[0]
        if len(label) > 15:
            label = label[:14] + "…"
        if found_key and node.key == found_key and (active_step_key is None or active_step_key == found_key):
            color = "#10B981"  # Found green
        elif active_step_key and node.key == active_step_key:
            color = "#E07A5F"  # Current playback step terracotta
        elif node.key in visited_set:
            color = "#F59E0B"  # Previously visited amber
        else:
            color = "#374151"  # Unvisited slate
        node_info.append((x, -depth, label, node.title, color))
        if node.left is not None:
            edges.append(((x, -depth), (x - span, -(depth + 1)), node.key in visited_set and node.left.key in visited_set))
            layout(node.left, depth + 1, x - span, span * 0.54)
        if node.right is not None:
            edges.append(((x, -depth), (x + span, -(depth + 1)), node.key in visited_set and node.right.key in visited_set))
            layout(node.right, depth + 1, x + span, span * 0.54)

    layout(root)

    fig = go.Figure()
    for (x0, y0), (x1, y1), is_active in edges:
        fig.add_trace(go.Scatter(
            x=[x0, x1], y=[y0, y1],
            mode="lines",
            line=dict(color="#E07A5F" if is_active else "#4B5563", width=3 if is_active else 1.5),
            hoverinfo="none",
            showlegend=False,
        ))

    if node_info:
        xs, ys, labels, hovers, colors = zip(*node_info)
        fig.add_trace(go.Scatter(
            x=xs, y=ys,
            mode="markers+text",
            marker=dict(size=36, color=colors, line=dict(color="#F9FAFB", width=1.4)),
            text=labels,
            textposition="bottom center",
            textfont=dict(color="#F3F4F6", size=11),
            hovertext=hovers,
            hoverinfo="text",
            showlegend=False,
        ))

    fig.update_layout(
        title="BST Structure (Amber = Visited · Terracotta = Current Step · Green = Match)",
        paper_bgcolor="rgba(11,15,25,0)",
        plot_bgcolor="rgba(17,24,39,0.55)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=420,
        margin=dict(l=20, r=20, t=50, b=30),
    )
    return fig


def quicksort_books(items, stats):
    if len(items) <= 1:
        return items
    pivot = items[len(items) // 2]
    pivot_key = pivot[0]
    left, mid, right = [], [], []
    for item in items:
        stats["comparisons"] += 1
        if item[0] < pivot_key:
            left.append(item)
        elif item[0] > pivot_key:
            right.append(item)
        else:
            mid.append(item)
    return quicksort_books(left, stats) + mid + quicksort_books(right, stats)


def binary_search_with_trace(sorted_items, target_key):
    lo, hi = 0, len(sorted_items) - 1
    comparisons = 0
    steps = []
    found = None
    while lo <= hi:
        mid = (lo + hi) // 2
        comparisons += 1
        mid_key, mid_title = sorted_items[mid]
        if mid_key == target_key:
            steps.append(("found", f"Step {comparisons}: Mid[{mid}] = '{mid_key}' -> FOUND {mid_title}"))
            found = (mid_key, mid_title)
            break
        elif target_key < mid_key:
            steps.append(("move", f"Step {comparisons}: '{target_key}' < Mid[{mid}] ('{mid_key}') -> Search Left Half"))
            hi = mid - 1
        else:
            steps.append(("move", f"Step {comparisons}: '{target_key}' > Mid[{mid}] ('{mid_key}') -> Search Right Half"))
            lo = mid + 1
    if found is None:
        steps.append(("move", f"End: '{target_key}' not found in sorted array."))
    return found, comparisons, steps


# ---------- Load Initial CSV ----------
def load_initial_csv(path: Path):
    if not path.exists():
        return pd.DataFrame([
            {"ID": "1", "Title": "Math"},
            {"ID": "2", "Title": "Physics"},
            {"ID": "3", "Title": "Algorithms"},
            {"ID": "4", "Title": "Data Structures"},
            {"ID": "5", "Title": "Operating Systems"},
            {"ID": "6", "Title": "Cybersecurity"},
        ])
    try:
        preview = pd.read_csv(path, header=None, on_bad_lines="skip", engine="python")
        if preview.empty:
            return pd.DataFrame(columns=["ID", "Title"])
        first_val = str(preview.iloc[0, 0]).strip()
        if first_val.isdigit():
            df_loaded = preview.iloc[:, :2].copy()
            df_loaded.columns = ["ID", "Title"]
            df_loaded["ID"] = df_loaded["ID"].astype(str).str.strip()
            df_loaded["Title"] = df_loaded["Title"].astype(str).str.strip()
            return df_loaded.reset_index(drop=True)
        else:
            df_loaded = pd.read_csv(path, on_bad_lines="skip", engine="python")
            if df_loaded.shape[1] >= 2:
                df_loaded = df_loaded.iloc[:, :2].copy()
                df_loaded.columns = ["ID", "Title"]
                return df_loaded.astype(str).reset_index(drop=True)
            return df_loaded
    except Exception:
        return pd.DataFrame(columns=["ID", "Title"])


if "books_df" not in st.session_state:
    st.session_state.books_df = load_initial_csv(DEFAULT_CSV)

df = st.session_state.books_df

# ---------- Hero Banner ----------
st.markdown("""
<div class="hero-banner">
    <h1 class="hero-title">Book Search Engine — Interactive Algorithm Lab</h1>
    <p class="hero-sub">Compare Binary Search Tree (BST) vs QuickSort in real time with step-by-step tree playback, worst-case skew demos, and exportable benchmarks.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.header("Live Catalog Manager")
    with st.form("add_book_form", clear_on_submit=True):
        new_id = st.text_input("Book ID", value=str(len(df) + 1))
        new_title = st.text_input("Book Title", placeholder="e.g., Network Security")
        add_clicked = st.form_submit_button("Add Book", use_container_width=True)
        if add_clicked and new_title.strip():
            new_row = pd.DataFrame([{"ID": new_id.strip(), "Title": new_title.strip()}])
            st.session_state.books_df = pd.concat([st.session_state.books_df, new_row], ignore_index=True)
            st.success(f"Added: {new_title.strip()}")
            st.rerun()

    st.divider()
    st.markdown("**Demo Scenarios**")
    if st.button("Test Skewed Tree (Worst Case)", use_container_width=True):
        skew_titles = ["Algorithms", "Compilers", "Cybersecurity", "Databases", "Networks", "Operating Systems"]
        st.session_state.books_df = pd.DataFrame([
            {"ID": str(i + 1), "Title": t} for i, t in enumerate(skew_titles)
        ])
        st.rerun()

    if st.button("Reset to sample_books.csv", use_container_width=True):
        st.session_state.books_df = load_initial_csv(DEFAULT_CSV)
        st.rerun()

    st.divider()
    uploaded = st.file_uploader("Replace Catalog (CSV)", type=["csv"])
    if uploaded is not None:
        try:
            temp_df = pd.read_csv(uploaded, header=None, on_bad_lines="skip", engine="python")
            if temp_df.shape[1] >= 2:
                temp_df = temp_df.iloc[:, :2].copy()
                temp_df.columns = ["ID", "Title"]
                st.session_state.books_df = temp_df.astype(str).reset_index(drop=True)
                st.success("CSV loaded!")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")

    st.divider()
    st.caption(f"Books in memory: **{len(st.session_state.books_df)}**")
    st.caption(f"C++ CLI binary: **{'Ready' if CLI_BIN.exists() else 'Not built'}**")
    st.caption(f"C++ Benchmark binary: **{'Ready' if BENCHMARK_BIN.exists() else 'Not built'}**")

# Build BST for current catalog
bst = BookBST()
items = []
for _, row in df.iterrows():
    t_str = str(row["Title"]).strip()
    i_str = str(row["ID"]).strip()
    bst.insert(t_str.lower(), f"{t_str} (ID #{i_str})")
    items.append((t_str.lower(), f"{t_str} (ID #{i_str})"))

# ---------- Tabs ----------
tab_race, tab_viz, tab_bench, tab_docs, tab_catalog = st.tabs([
    "Live Race",
    "BST Tree & Playback",
    "Benchmark",
    "Complexity & Pseudocode",
    "Manage Catalog",
])

active_visited = []
active_found_key = None
active_steps = []

with tab_race:
    st.subheader("Side-by-Side Algorithm Race")
    all_titles = df["Title"].tolist() if not df.empty else []

    c_pick, c_in, c_btn = st.columns([2, 2.5, 1])
    with c_pick:
        quick_pick = st.selectbox(
            "Quick pick from catalog",
            ["— Custom input —"] + all_titles,
            index=0,
            label_visibility="collapsed",
        )
    default_q = quick_pick if quick_pick != "— Custom input —" else (all_titles[min(1, len(all_titles) - 1)] if all_titles else "Physics")
    with c_in:
        query = st.text_input(
            "Search target",
            value=default_q,
            placeholder="Enter book title...",
            label_visibility="collapsed",
        )
    with c_btn:
        run_race = st.button("Run Race", use_container_width=True)

    target_key = query.strip().lower()
    if target_key and (run_race or query):
        bst_found, bst_comps, bst_ms, bst_steps, bst_visited = bst.search_with_trace(target_key)
        active_visited = bst_visited
        active_found_key = bst_found[0] if bst_found else None
        active_steps = bst_steps

        qs_stats = {"comparisons": 0}
        qs_start = time.perf_counter()
        sorted_items = quicksort_books(items.copy(), qs_stats)
        bs_found, bs_comps, bs_steps = binary_search_with_trace(sorted_items, target_key)
        qs_total_ms = (time.perf_counter() - qs_start) * 1000
        qs_total_comps = qs_stats["comparisons"] + bs_comps

        bst_wins = bst_comps <= qs_total_comps
        max_c = max(bst_comps, qs_total_comps, 1)
        bst_pct = int((bst_comps / max_c) * 100)
        qs_pct = int((qs_total_comps / max_c) * 100)

        col_l, col_r = st.columns(2)
        with col_l:
            cls = "winner-card" if bst_wins else "race-card"
            badge = '<span class="badge">WINNER</span>' if bst_wins else ""
            st.markdown(
                f"""
                <div class="{cls}">
                    <div class="stat-label">Binary Search Tree (BST) {badge}</div>
                    <div class="stat-val">{bst_comps} comparisons</div>
                    <div class="bar-wrap"><div class="bar-fill-bst" style="width:{bst_pct}%;"></div></div>
                    <div class="stat-label">Execution Time: <b>{bst_ms:.4f} ms</b> · Match: <b>{'Found' if bst_found else 'Not Found'}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.expander("View BST Trace"):
                for kind, msg in bst_steps:
                    css = "step-found" if kind == "found" else "step-pill"
                    st.markdown(f'<div class="{css}">{msg}</div>', unsafe_allow_html=True)

        with col_r:
            cls = "winner-card" if not bst_wins else "race-card"
            badge = '<span class="badge">WINNER</span>' if not bst_wins else ""
            st.markdown(
                f"""
                <div class="{cls}">
                    <div class="stat-label">QuickSort + Binary Search {badge}</div>
                    <div class="stat-val">{qs_total_comps} comparisons</div>
                    <div class="bar-wrap"><div class="bar-fill-qs" style="width:{qs_pct}%;"></div></div>
                    <div class="stat-label">Sort + Search Time: <b>{qs_total_ms:.4f} ms</b> · Match: <b>{'Found' if bs_found else 'Not Found'}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.expander("View QuickSort + Binary Search Trace"):
                st.caption(f"QuickSort phase took {qs_stats['comparisons']} comparisons.")
                for kind, msg in bs_steps:
                    css = "step-found" if kind == "found" else "step-pill"
                    st.markdown(f'<div class="{css}">{msg}</div>', unsafe_allow_html=True)

        if CLI_BIN.exists():
            with st.expander("Run Native C++ CLI Output"):
                try:
                    proc = subprocess.run(
                        [str(CLI_BIN)],
                        input=f"{query.strip()}\n",
                        text=True,
                        capture_output=True,
                        timeout=5,
                    )
                    st.code(proc.stdout or proc.stderr or "No output.", language="text")
                except Exception as e:
                    st.error(f"C++ CLI error: {e}")

        matches = df[df["Title"].str.contains(query.strip(), case=False, na=False) | df["ID"].str.contains(query.strip(), case=False, na=False)]
        if not matches.empty:
            st.markdown("#### Matching Books (Live Highlight)")
            for _, row in matches.iterrows():
                highlighted_title = highlight_text(str(row["Title"]), query)
                st.markdown(
                    f"""
                    <div class="book-card">
                        <div class="stat-label">ID #{row['ID']}</div>
                        <div style="color:#F9FAFB;font-size:1.12rem;font-weight:600;">{highlighted_title}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

with tab_viz:
    st.subheader("BST Tree Visualization & Step Playback")
    if df.empty or bst.root is None:
        st.warning("Add some books in the sidebar first.")
    else:
        step_slice = active_visited
        step_key = None
        if len(active_visited) > 0:
            if len(active_visited) > 1:
                step_num = st.slider(
                    "Step-by-Step Playback (slide to watch BST search move)",
                    min_value=1,
                    max_value=len(active_visited),
                    value=len(active_visited),
                )
            else:
                step_num = 1
            step_slice = active_visited[:step_num]
            step_key = active_visited[step_num - 1]
            if step_num <= len(active_steps):
                kind, msg = active_steps[step_num - 1]
                css = "step-found" if kind == "found" else "step-pill"
                st.markdown(f'<div class="{css}">{msg}</div>', unsafe_allow_html=True)

        fig_tree = build_bst_figure(
            bst.root,
            visited_keys=step_slice,
            found_key=active_found_key,
            active_step_key=step_key,
        )
        st.plotly_chart(fig_tree, use_container_width=True)

        height, is_balanced = bst.get_height_and_balance()
        b1, b2, b3 = st.columns(3)
        with b1:
            st.markdown(f'<div class="stat-box"><div class="stat-label">Total Nodes</div><div class="stat-val">{bst.count}</div></div>', unsafe_allow_html=True)
        with b2:
            st.markdown(f'<div class="stat-box"><div class="stat-label">Tree Height</div><div class="stat-val">{height}</div></div>', unsafe_allow_html=True)
        with b3:
            status_text = "Balanced" if is_balanced else "Skewed (Worst Case)"
            status_color = "#10B981" if is_balanced else "#F59E0B"
            st.markdown(f'<div class="stat-box"><div class="stat-label">Balance Status</div><div class="stat-val" style="color:{status_color};">{status_text}</div></div>', unsafe_allow_html=True)

        st.divider()
        st.subheader("Before vs After QuickSort (Title Lengths)")
        col_v1, col_v2 = st.columns(2)
        raw_df = df.copy()
        raw_df["Length"] = raw_df["Title"].str.len()
        sorted_df = raw_df.sort_values(by="Title", key=lambda s: s.str.lower()).reset_index(drop=True)

        with col_v1:
            fig_raw = px.bar(raw_df, x="Title", y="Length", title="Original Order", template="plotly_dark", color_discrete_sequence=["#60A5FA"])
            fig_raw.update_layout(paper_bgcolor="rgba(11,15,25,0)", plot_bgcolor="rgba(17,24,39,0.55)")
            st.plotly_chart(fig_raw, use_container_width=True)

        with col_v2:
            fig_sorted = px.bar(sorted_df, x="Title", y="Length", title="After QuickSort", template="plotly_dark", color_discrete_sequence=["#E07A5F"])
            fig_sorted.update_layout(paper_bgcolor="rgba(11,15,25,0)", plot_bgcolor="rgba(17,24,39,0.55)")
            st.plotly_chart(fig_sorted, use_container_width=True)

with tab_bench:
    st.subheader("Interactive Performance Benchmark")
    max_n = st.slider("Max Dataset Size", min_value=100, max_value=3000, value=1000, step=100)
    if st.button("Run Real Benchmark"):
        sizes = [int(max_n * f) for f in [0.1, 0.25, 0.5, 0.75, 1.0]]
        bst_times, qs_times = [], []
        progress = st.progress(0)
        for idx, n in enumerate(sizes):
            keys = [f"Book_{k:05d}" for k in range(n)]
            random.shuffle(keys)
            target = keys[random.randint(0, n - 1)]

            b_tree = BookBST()
            for k in keys:
                b_tree.insert(k, k)
            t0 = time.perf_counter()
            b_tree.search_with_trace(target)
            bst_times.append((time.perf_counter() - t0) * 1000)

            arr = [(k, k) for k in keys]
            t1 = time.perf_counter()
            s_arr = quicksort_books(arr, {"comparisons": 0})
            binary_search_with_trace(s_arr, target)
            qs_times.append((time.perf_counter() - t1) * 1000)

            progress.progress((idx + 1) / len(sizes))

        res_df = pd.DataFrame({
            "Dataset Size": sizes + sizes,
            "Time (ms)": bst_times + qs_times,
            "Algorithm": ["BST Search"] * len(sizes) + ["QuickSort + Binary Search"] * len(sizes),
        })
        st.session_state["last_bench_df"] = res_df

    if "last_bench_df" in st.session_state:
        res_df = st.session_state["last_bench_df"]
        fig_b = px.line(
            res_df,
            x="Dataset Size",
            y="Time (ms)",
            color="Algorithm",
            markers=True,
            color_discrete_map={"BST Search": "#E07A5F", "QuickSort + Binary Search": "#60A5FA"},
            template="plotly_dark",
            title="Measured Execution Time",
        )
        fig_b.update_layout(paper_bgcolor="rgba(11,15,25,0)", plot_bgcolor="rgba(17,24,39,0.55)")
        st.plotly_chart(fig_b, use_container_width=True)

        csv_bytes = res_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Benchmark Results (CSV)",
            data=csv_bytes,
            file_name="benchmark_results.csv",
            mime="text/csv",
        )

    if BENCHMARK_BIN.exists():
        st.divider()
        if st.button("Run Native C++ Benchmark Binary"):
            proc = subprocess.run([str(BENCHMARK_BIN)], text=True, capture_output=True, timeout=30)
            st.code(proc.stdout or proc.stderr, language="text")

with tab_docs:
    st.subheader("Time & Space Complexity Comparison")
    comp_df = pd.DataFrame([
        {"Algorithm": "BST Search", "Best Case": "O(1)", "Average Case": "O(log n)", "Worst Case": "O(n) (Skewed)", "Space": "O(n)"},
        {"Algorithm": "QuickSort", "Best Case": "O(n log n)", "Average Case": "O(n log n)", "Worst Case": "O(n²)", "Space": "O(log n)"},
        {"Algorithm": "Binary Search (after Sort)", "Best Case": "O(1)", "Average Case": "O(log n)", "Worst Case": "O(log n)", "Space": "O(1)"},
    ])
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    st.divider()
    d1, d2 = st.columns(2)
    with d1:
        st.markdown("### BST Pseudocode")
        if BST_MD.exists():
            st.markdown(BST_MD.read_text(encoding="utf-8", errors="replace"))
        else:
            st.info("`BST_PSEUDOCODE.md` not found in the project folder.")
    with d2:
        st.markdown("### QuickSort Pseudocode")
        if QS_MD.exists():
            st.markdown(QS_MD.read_text(encoding="utf-8", errors="replace"))
        else:
            st.info("`QUICKSORT_PSEUDOCODE.md` not found in the project folder.")

with tab_catalog:
    st.subheader("Current Book Catalog")
    st.dataframe(df, use_container_width=True, hide_index=True)
    if not df.empty:
        to_delete = st.selectbox("Select a book to remove", df["Title"].tolist())
        if st.button("Delete Selected Book"):
            idx = df.index[df["Title"] == to_delete].tolist()
            if idx:
                st.session_state.books_df = df.drop(idx[0]).reset_index(drop=True)
                st.rerun()