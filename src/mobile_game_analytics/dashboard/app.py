"""Streamlit dashboard for Cookie Cats retention analytics."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from mobile_game_analytics.analytics import advanced
from mobile_game_analytics.analytics.experiments import analyze_binary_experiment
from mobile_game_analytics.analytics.kpis import calculate_group_kpis, calculate_kpis
from mobile_game_analytics.analytics.queries import fetch_players
from mobile_game_analytics.database import get_engine
from mobile_game_analytics.ingestion.validation import validate_players

st.set_page_config(page_title="Cookie Cats Retention", page_icon="🎮", layout="wide")
COLORS = {"gate_30": "#1D5C75", "gate_40": "#D9822B", "D1": "#6A8D73", "D7": "#7B4B94"}

pio.templates["cookie"] = go.layout.Template(
    layout=dict(
        font=dict(family="IBM Plex Sans, sans-serif"),
        title=dict(font=dict(size=16)),
        margin=dict(l=10, r=10, t=60, b=10),
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=1, xanchor="right", title_text=""),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#E4EAEC"),
    )
)
pio.templates.default = "plotly_white+cookie"
st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');
h1, h2, h3, p, label, [data-testid="stMetricValue"] {font-family: 'IBM Plex Sans', sans-serif;}
.block-container {max-width: 1180px; padding-top: 3rem;}
[data-testid="stMetricValue"] {font-variant-numeric: tabular-nums;}
.verdict {border-left: 4px solid #1D5C75; background: #F1F5F6; padding: 1rem 1.25rem;
          margin-bottom: 1rem; font-size: 1.1rem;}
.hero {background: #12323F; border-radius: 10px; padding: 1.5rem 2rem;}
.hero h1, .hero p {color: #FFFFFF; margin: 0;}
</style>""",
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="hero"><h1>Cookie Cats retention report</h1>'
    "<p>A/B test: does moving the first gate from level 30 to level 40 keep more players?"
    "</p></div>",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=600)
def load_database() -> pd.DataFrame:
    engine = get_engine()
    try:
        return fetch_players(engine)
    finally:
        engine.dispose()


@st.cache_data
def load_upload(file) -> pd.DataFrame:
    return validate_players(pd.read_csv(file))


st.sidebar.header("Data")
upload = st.sidebar.file_uploader("CSV (default: data/raw or PostgreSQL)", type="csv")
try:
    local = Path(__file__).parents[3] / "data/raw/cookie_cats.csv"
    if upload or local.is_file():
        players = load_upload(upload or local)
    else:
        players = load_database()
except Exception as error:  # noqa: BLE001
    st.error(f"Could not load data. Upload cookie_cats.csv or check PostgreSQL. ({error})")
    st.stop()

if st.sidebar.checkbox("Exclude extreme outliers (> 10,000 rounds)", value=True):
    players = players[players.sum_gamerounds <= 10_000]
if players.version.nunique() < 2:
    st.warning("Both experiment groups are required.")
    st.stop()

headline = analyze_binary_experiment(players, "retention_7")
if headline.p_value >= 0.025:
    verdict = "No conclusive day 7 difference between the two gates."
else:
    best = "30" if headline.absolute_lift < 0 else "40"
    verdict = (
        f"<b>Gate at level {best} retains better on day 7</b>, by "
        f"{abs(headline.absolute_lift) * 100:.2f} percentage points."
    )
if advanced.sample_ratio_mismatch(players)[1] < 0.01:
    verdict += " Treat with caution: the group split looks unbalanced (see A/B test)."
st.markdown(f'<div class="verdict">{verdict}</div>', unsafe_allow_html=True)

kpis = calculate_kpis(players)
for column, (label, value) in zip(
    st.columns(5),
    [
        ("Players", f"{kpis['players']:,}"),
        ("D1 retention", f"{kpis['retention_d1']:.1%}"),
        ("D7 retention", f"{kpis['retention_d7']:.1%}"),
        ("Median rounds", f"{kpis['median_game_rounds']:.0f}"),
        ("Never played", f"{(players.sum_gamerounds == 0).mean():.1%}"),
    ],
):
    column.container(border=True).metric(label, value)

overview, experiment, engagement, data = st.tabs(["Overview", "A/B test", "Engagement", "Data"])

with overview:
    groups = calculate_group_kpis(players)
    long = groups.melt("version", ["retention_d1", "retention_d7"], "metric", "retention")
    fig = px.bar(
        long,
        x="metric",
        y="retention",
        color="version",
        barmode="group",
        color_discrete_map=COLORS,
        text_auto=".2%",
        title="Retention by group",
    )
    fig.update_yaxes(tickformat=".0%", title=None)
    fig.for_each_xaxis(
        lambda axis: axis.update(
            title=None, tickvals=["retention_d1", "retention_d7"], ticktext=["Day 1", "Day 7"]
        )
    )
    st.plotly_chart(fig)

    # Share of players who reach at least N rounds
    steps = [1, 10, 20, 30, 40, 50, 75, 100, 200]
    reach = pd.DataFrame(
        [
            (n, version, (group.sum_gamerounds >= n).mean())
            for version, group in players.groupby("version")
            for n in steps
        ],
        columns=["rounds", "version", "share"],
    )
    fig = px.line(
        reach,
        x="rounds",
        y="share",
        color="version",
        markers=True,
        color_discrete_map=COLORS,
        title="Players reaching at least N rounds",
        labels={"rounds": "Rounds played", "share": "Share of players"},
    )
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig)
    st.dataframe(
        groups,
        hide_index=True,
        column_config={
            "version": "Group",
            "players": st.column_config.NumberColumn("Players", format="%d"),
            "avg_game_rounds": st.column_config.NumberColumn("Avg. rounds", format="%.1f"),
            "retention_d1": st.column_config.NumberColumn("Day 1 (share)", format="%.4f"),
            "retention_d7": st.column_config.NumberColumn("Day 7 (share)", format="%.4f"),
        },
    )
    st.download_button(
        "Download summary",
        f"Day 7 lift (gate_40 - gate_30): {headline.absolute_lift * 100:+.2f} pp\n"
        f"p-value: {headline.p_value:.4g}\nPlayers: {len(players):,}\n",
        "summary.txt",
    )

    st.subheader("Player lifecycle")
    d1, d7 = players.retention_1, players.retention_7
    extra = [
        ("Day 7 among day 1 returners", f"{d7[d1].mean():.1%}"),
        ("Came back neither day", f"{(~d1 & ~d7).mean():.1%}"),
        ("Reached 30+ rounds", f"{(players.sum_gamerounds >= 30).mean():.1%}"),
        ("90th percentile rounds", f"{players.sum_gamerounds.quantile(0.9):.0f}"),
    ]
    for column, (label, value) in zip(st.columns(4), extra):
        column.container(border=True).metric(label, value)
    status = pd.Series("Neither day", index=players.index)
    status[d1 & ~d7] = "Day 1 only"
    status[~d1 & d7] = "Day 7 only"
    status[d1 & d7] = "Both days"
    mix = pd.crosstab(players.version, status, normalize="index").reset_index()
    mix = mix.melt("version", var_name="status", value_name="share")
    fig = px.bar(
        mix,
        y="version",
        x="share",
        color="status",
        orientation="h",
        title="Return pattern by group",
        text_auto=".1%",
        color_discrete_sequence=["#12323F", "#4F8A9E", "#D9822B", "#D5DEE1"],
    )
    fig.update_xaxes(tickformat=".0%", title=None)
    fig.update_yaxes(title=None)
    st.plotly_chart(fig)

with experiment:
    counts, srm_p = advanced.sample_ratio_mismatch(players)
    split = " vs ".join(f"{name}: {n:,}" for name, n in counts.items())
    if srm_p < 0.01:
        st.error(
            f"Sample ratio mismatch: {split} (p={srm_p:.4f}). Check the assignment "
            "process before trusting the results."
        )
    else:
        st.success(f"Sample split consistent with 50/50: {split} (p={srm_p:.4f})")

    metric = st.radio(
        "Metric",
        ["retention_7", "retention_1"],
        horizontal=True,
        format_func={"retention_7": "Day 7", "retention_1": "Day 1"}.get,
    )
    result = analyze_binary_experiment(players, metric)
    boot = advanced.bootstrap_lift(players, metric)
    cols = st.columns(4)
    cols[0].metric("Lift (gate_40 − gate_30)", f"{result.absolute_lift * 100:+.2f} pp")
    cols[1].metric("p-value", f"{result.p_value:.4g}")
    cols[2].metric("P(gate_30 > gate_40), bootstrap", f"{(boot < 0).mean():.1%}")
    cols[3].metric(
        "MDE (80% power)", f"{advanced.minimum_detectable_effect(players, metric) * 100:.2f} pp"
    )
    st.write(f"95% CI: [{result.ci_lower * 100:+.2f}, {result.ci_upper * 100:+.2f}] pp")
    fig = px.histogram(
        x=boot * 100,
        nbins=60,
        title="Bootstrap distribution of the lift",
        labels={"x": "Lift (pp)"},
        color_discrete_sequence=["#1D5C75"],
    )
    fig.add_vline(x=0, line_dash="dash")
    st.plotly_chart(fig)
    st.caption("Two metrics are tested: with a Bonferroni correction, use p < 0.025.")

    st.subheader("Business impact scenario")
    installs = st.number_input("New players per month", 1_000, 10_000_000, 100_000, 1_000)
    st.metric(
        f"Retained players with gate_40 vs gate_30 ({metric})",
        f"{installs * result.absolute_lift:+,.0f}",
        help="Assumes the observed lift holds for new players.",
    )
    if result.p_value < 0.025 and result.absolute_lift < 0:
        st.warning("Recommendation: keep the gate at level 30.")
    elif result.p_value < 0.025:
        st.warning("Recommendation: consider moving the gate to level 40.")
    else:
        st.info("No conclusive difference for this metric.")

with engagement:
    st.info(
        "Descriptive only: rounds are measured after assignment (and more days "
        "retained means more rounds), so this is not causal evidence."
    )
    segments = advanced.retention_by_segment(players)
    segments["plus"] = segments.ci_high - segments.retention
    segments["minus"] = segments.retention - segments.ci_low
    fig = px.line(
        segments,
        x="segment",
        y="retention",
        color="metric",
        markers=True,
        color_discrete_map=COLORS,
        error_y="plus",
        error_y_minus="minus",
        hover_data=["players"],
        title="Retention by rounds played (first 14 days)",
    )
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig)
    fig = px.histogram(
        players[players.sum_gamerounds <= 200],
        x="sum_gamerounds",
        color="version",
        barmode="overlay",
        nbins=100,
        color_discrete_map=COLORS,
        title="Rounds per player (up to 200)",
    )
    for level in (30, 40):
        fig.add_vline(x=level, line_dash="dash")
    st.plotly_chart(fig)
    st.caption("Rounds played are not the same as level reached.")

with data:
    st.download_button("Download segment table", segments.to_csv(index=False), "segments.csv")
    st.dataframe(players.head(500), hide_index=True)
