"""Streamlit dashboard for the AED currency tracker. Run with: streamlit run streamlit_app.py"""

import os
import subprocess
import sys
import time
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from src.build_dashboard import collect
from src.ingest import DEFAULT_DB

ROOT = Path(__file__).resolve().parent
MAX_AGE_SECONDS = 12 * 60 * 60
RANGES = {"3M": 91, "1Y": 365, "2Y": None}


def refresh(db_path: Path) -> None:
    """Run ingest and the dbt models, as `make pipeline` does."""
    env = {**os.environ, "DUCKDB_PATH": str(db_path), "DBT_PROFILES_DIR": "."}
    for args, cwd in ((["src.ingest"], ROOT), (["dbt.cli.main", "build"], ROOT / "dbt")):
        subprocess.run([sys.executable, "-m", *args], cwd=cwd, env=env, check=True)


@st.cache_data(ttl=3600, show_spinner="Loading exchange rates...")
def load_data(db_path: Path) -> tuple[dict, bool]:
    """Return the mart data and whether it is stale because a refresh failed."""
    stale = False
    if not db_path.exists() or time.time() - db_path.stat().st_mtime > MAX_AGE_SECONDS:
        try:
            refresh(db_path)
        except subprocess.CalledProcessError:
            if not db_path.exists():
                raise
            stale = True
    return collect(db_path), stale


def main() -> None:
    st.set_page_config(page_title="AED Currency Tracker", layout="wide")
    st.title("AED currency tracker")

    db_path = Path(os.getenv("DUCKDB_PATH", DEFAULT_DB)).resolve()
    try:
        data, stale = load_data(db_path)
    except Exception as error:
        st.error(f"Could not load exchange rates: {error}")
        st.stop()
    if stale:
        st.warning("The latest refresh failed, so older data is shown.")

    codes = list(data)
    daily = {
        code: pd.DataFrame(
            data[code]["daily"], columns=["date", "Rate", "7-day average", "30-day average", "chg"]
        ).assign(date=lambda f: pd.to_datetime(f["date"]))
        for code in codes
    }
    latest = {code: daily[code].iloc[-1] for code in codes}
    places = {code: 3 if code == "INR" else 4 for code in codes}

    st.caption(f"Value of 1 UAE dirham. Data to {latest[codes[0]]['date']:%d %b %Y}.")
    for column, code in zip(st.columns(len(codes)), codes, strict=True):
        column.metric(
            f"AED to {code}",
            f"{latest[code]['Rate']:.{places[code]}f}",
            f"{latest[code]['chg']:+.2f}% on the day",
        )

    code = st.radio("Currency", codes, horizontal=True)
    span = st.radio("Range", list(RANGES), index=2, horizontal=True)

    rows = daily[code]
    if RANGES[span]:
        rows = rows[rows["date"] >= rows["date"].max() - pd.Timedelta(days=RANGES[span])]
    lines = rows.drop(columns="chg").melt("date", var_name="Series", value_name="value")
    st.subheader(f"AED to {code}")
    st.altair_chart(
        alt.Chart(lines)
        .mark_line()
        .encode(
            x=alt.X("date:T", title=None),
            y=alt.Y("value:Q", title=None, scale=alt.Scale(zero=False)),
            color=alt.Color("Series:N", title=None, legend=alt.Legend(orient="top")),
            tooltip=["date:T", "Series:N", alt.Tooltip("value:Q", format=f".{places[code]}f")],
        )
    )

    st.subheader("Converter")
    amount = st.number_input("AED", min_value=0.0, value=1000.0, step=100.0)
    for column, target in zip(st.columns(len(codes)), codes, strict=True):
        column.metric(target, f"{amount * latest[target]['Rate']:,.2f}")
    st.caption("Uses mid-market reference rates. Banks and exchange houses add a margin.")

    st.subheader("Monthly summary")
    months = pd.DataFrame(
        data[code]["monthly"], columns=["Month", "Average", "Low", "High", "Change %"]
    )
    months["Month"] = pd.to_datetime(months["Month"]).dt.strftime("%b %Y")
    number = f"%.{places[code]}f"
    st.dataframe(
        months,
        hide_index=True,
        column_config={
            **{
                name: st.column_config.NumberColumn(format=number)
                for name in ("Average", "Low", "High")
            },
            "Change %": st.column_config.NumberColumn(format="%+.2f%%"),
        },
    )
    st.caption("The latest month is partial.")

    version = (ROOT / "VERSION").read_text().strip()
    st.caption(
        "The dirham is pegged to the US dollar, so USD stays flat. "
        f"Source: Frankfurter. Version {version}."
    )


main()
