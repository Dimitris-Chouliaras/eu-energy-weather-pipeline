import os
import pandas as pd
import plotly.express as px
import psycopg
import streamlit as st
from dotenv import load_dotenv

from src.translations import TEXT

load_dotenv()

st.set_page_config(
    page_title="EU Energy & Weather Analytics",
    page_icon="⚡",
    layout="wide",
)

COUNTRY_COLORS = {
    "GR": "#1E88E5",  # Blue
    "DE": "#FFB300",  # Amber
    "FR": "#E53935",  # Red
}

ROLE_COLORS = {
    "demand_hub": "#7E57C2",
    "solar_hub": "#FB8C00",
    "wind_hub": "#26A69A",
}

SOURCE_COLS = {
    "solar_mw": "Solar",
    "wind_mw": "Wind",
    "hydro_mw": "Hydro",
    "nuclear_mw": "Nuclear",
    "gas_mw": "Fossil Gas",
    "other_generation_mw": "Other",
}


def get_secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)


def run_query(query: str) -> pd.DataFrame:
    with psycopg.connect(
        host=get_secret("NEON_HOST"),
        port=int(get_secret("NEON_PORT", "5432")),
        dbname=get_secret("NEON_DB"),
        user=get_secret("NEON_USER"),
        password=get_secret("NEON_PASSWORD"),
        sslmode="require",
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
    return pd.DataFrame(rows, columns=cols)


def style_fig(fig, height: int = 450, hover_unified: bool = True):
    """Ενιαίο, ξεκούραστο styling με οριζόντια λεζάντα πάνω από το γράφημα."""
    fig.update_layout(
        height=height,
        hovermode="x unified" if hover_unified else "closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=None),
        margin=dict(l=10, r=10, t=40, b=10),
    )
    return fig


@st.cache_data(ttl=3600)
def load_energy_data() -> pd.DataFrame:
    df = run_query("""
        SELECT *
        FROM gold.fct_energy_weather_hourly
        ORDER BY hour_utc, country;
    """)
    df["hour_utc"] = pd.to_datetime(df["hour_utc"], utc=True)
    numeric_cols = [
        "avg_price_eur_mwh", "rolling_24h_avg_price_eur_mwh",
        "total_generation_mw", "renewable_mw", "fossil_mw", "nuclear_mw",
        "other_generation_mw", "solar_mw", "wind_mw", "hydro_mw", "gas_mw",
        "load_mw", "net_cross_border_mw", "renewable_share_pct",
        "clean_energy_share_pct", "demand_temp_c",
        "solar_hub_radiation_wm2", "wind_hub_speed_100m_ms",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@st.cache_data(ttl=3600)
def load_weather_hubs() -> pd.DataFrame:
    df = run_query("""
        SELECT
            w.country, l.country_name, w.location, w.location_role,
            l.role_description, l.latitude, l.longitude, w.hour_utc,
            w.temp_c, w.wind_speed_100m_ms, w.solar_radiation_wm2, w.cloud_cover_pct
        FROM gold.fct_weather_by_city w
        JOIN gold.dim_locations l ON w.location_key = l.location_key;
    """)
    df["hour_utc"] = pd.to_datetime(df["hour_utc"], utc=True)
    for col in ["latitude", "longitude", "temp_c", "wind_speed_100m_ms", "solar_radiation_wm2", "cloud_cover_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# --- Sidebar: Γλώσσα & Φίλτρα ---
lang = st.sidebar.radio("🌐 Language", ["EN", "EL", "DE", "FR"], horizontal=True)
t = TEXT[lang]

st.title(t["title"])
st.caption(t["caption"])

df = load_energy_data()
if df.empty:
    st.warning(t["no_data"])
    st.stop()

st.sidebar.header(t["filters"])

available_countries = sorted(df["country"].unique().tolist())
selected_countries = st.sidebar.multiselect(t["countries"], available_countries, default=available_countries)

min_date = df["hour_utc"].min().date()
max_date = df["hour_utc"].max().date()
date_range = st.sidebar.date_input(t["date_range"], value=(min_date, max_date), min_value=min_date, max_value=max_date)


st.caption(t["data_status"].format(start=min_date, end=max_date)) # Useful hint about data coverage and update frequency
st.caption(t["utc_hint"])

res_idx = st.sidebar.radio(t["resolution"], [0, 1], format_func=lambda i: t["res_options"][i], horizontal=True)
is_daily = (res_idx == 0)

day_idx = st.sidebar.radio(t["day_type"], [0, 1, 2], format_func=lambda i: t["day_options"][i], index=0)

if not selected_countries:
    st.info(t["select_country_warn"])
    st.stop()

if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        start_d, end_d = date_range
    elif len(date_range) == 1:
        start_d = end_d = date_range[0]
    else:
        start_d, end_d = min_date, max_date
elif date_range is not None:
    start_d = end_d = date_range
else:
    start_d, end_d = min_date, max_date

mask = (
    df["country"].isin(selected_countries)
    & (df["hour_utc"].dt.date >= start_d)
    & (df["hour_utc"].dt.date <= end_d)
)
if day_idx == 1:
    mask &= ~df["is_weekend"]
elif day_idx == 2:
    mask &= df["is_weekend"]

filtered = df.loc[mask].copy()
if filtered.empty:
    st.warning(t["no_filtered_data"])
    st.stop()

# Προετοιμασία time-series DataFrame (Daily Avg vs Hourly)
if is_daily:
    ts_df = (
        filtered.groupby(["country", "date_utc"], as_index=False)
        .agg(
            avg_price_eur_mwh=("avg_price_eur_mwh", "mean"),
            renewable_share_pct=("renewable_share_pct", "mean"),
            net_cross_border_mw=("net_cross_border_mw", "mean"),
            solar_mw=("solar_mw", "mean"),
            wind_mw=("wind_mw", "mean"),
            hydro_mw=("hydro_mw", "mean"),
            nuclear_mw=("nuclear_mw", "mean"),
            gas_mw=("gas_mw", "mean"),
            other_generation_mw=("other_generation_mw", "mean"),
        )
        .rename(columns={"date_utc": "time_axis"})
    )
else:
    ts_df = filtered.rename(columns={"hour_utc": "time_axis"})

# --- 5 KPIs ---
def fmt_breakdown(series: pd.Series, fmt: str) -> str:
    return " · ".join(f"{c}: {fmt.format(v)}" for c, v in series.items() if pd.notna(v))

c1, c2, c3, c4, c5 = st.columns(5)

avg_price = filtered["avg_price_eur_mwh"].mean()
neg_hours = int(filtered["is_negative_price"].fillna(False).sum())
avg_ren = filtered["renewable_share_pct"].mean()
avg_clean = filtered["clean_energy_share_pct"].mean()
avg_temp = filtered["demand_temp_c"].mean()

show_breakdown = len(selected_countries) > 1
by_c = filtered.groupby("country")

with c1:
    st.metric(
        t["kpi_avg_price"],
        f"{avg_price:.2f} €/MWh" if pd.notna(avg_price) else "N/A",
        help=t["help_avg_price"],
    )
    if show_breakdown:
        st.caption(fmt_breakdown(by_c["avg_price_eur_mwh"].mean(), "{:.1f}€"))

with c2:
    st.metric(
        t["kpi_neg_hours"],
        f"{neg_hours}",
        help=t["help_neg_hours"],
    )
    if show_breakdown:
        neg_by_c = by_c["is_negative_price"].apply(lambda s: int(s.fillna(False).sum()))
        st.caption(fmt_breakdown(neg_by_c, "{:d}h"))

with c3:
    st.metric(
        t["kpi_ren_share"],
        f"{avg_ren:.1f}%" if pd.notna(avg_ren) else "N/A",
        help=t["help_ren_share"],
    )
    if show_breakdown:
        st.caption(fmt_breakdown(by_c["renewable_share_pct"].mean(), "{:.0f}%"))

with c4:
    st.metric(
        t["kpi_clean_share"],
        f"{avg_clean:.1f}%" if pd.notna(avg_clean) else "N/A",
        help=t["help_clean_share"],
    )
    if show_breakdown:
        st.caption(fmt_breakdown(by_c["clean_energy_share_pct"].mean(), "{:.0f}%"))

with c5:
    st.metric(
        t["kpi_avg_temp"],
        f"{avg_temp:.1f} °C" if pd.notna(avg_temp) else "N/A",
        help=t["help_avg_temp"],
    )
    if show_breakdown:
        st.caption(fmt_breakdown(by_c["demand_temp_c"].mean(), "{:.1f}°"))


with st.expander(t["guide_title"], expanded=False):
    st.markdown(t["guide_body"])



# --- 4 Tabs (1 καθαρό γράφημα τη φορά) ---
tab1, tab2, tab3, tab4 = st.tabs(t["tabs"])

# ==================== TAB 1: ΤΙΜΕΣ ====================
with tab1:
    p_view = st.radio(t["view_select"], [0, 1, 2], format_func=lambda i: t["price_views"][i], horizontal=True, key="p_view")

    if p_view == 0:
        fig = px.line(
            ts_df, x="time_axis", y="avg_price_eur_mwh", color="country",
            color_discrete_map=COUNTRY_COLORS, markers=is_daily,
            labels={"time_axis": t["lbl_time"], "avg_price_eur_mwh": t["lbl_price"], "country": t["lbl_country"]},
        )
        st.plotly_chart(style_fig(fig), use_container_width=True)

    elif p_view == 1:
        hourly_profile = filtered.groupby(["country", "hour_of_day_utc"], as_index=False)["avg_price_eur_mwh"].mean()
        fig = px.line(
            hourly_profile, x="hour_of_day_utc", y="avg_price_eur_mwh", color="country",
            color_discrete_map=COUNTRY_COLORS, markers=True,
            labels={"hour_of_day_utc": t["lbl_hour_day"], "avg_price_eur_mwh": t["lbl_avg_price"], "country": t["lbl_country"]},
        )
        fig.update_xaxes(dtick=2)
        st.plotly_chart(style_fig(fig), use_container_width=True)

    else:
        fig = px.box(
            filtered, x="country", y="avg_price_eur_mwh", color="country",
            color_discrete_map=COUNTRY_COLORS,
            labels={"country": t["lbl_country"], "avg_price_eur_mwh": t["lbl_price"]},
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig, hover_unified=False), use_container_width=True)

# ==================== TAB 2: ΕΝΕΡΓΕΙΑΚΟ ΜΕΙΓΜΑ ====================
with tab2:
    m_view = st.radio(t["view_select"], [0, 1, 2, 3], format_func=lambda i: t["mix_views"][i], horizontal=True, key="m_view")

    if m_view == 0:
        fig = px.line(
            ts_df, x="time_axis", y="renewable_share_pct", color="country",
            color_discrete_map=COUNTRY_COLORS, markers=is_daily,
            labels={"time_axis": t["lbl_time"], "renewable_share_pct": t["lbl_ren_pct"], "country": t["lbl_country"]},
        )
        st.plotly_chart(style_fig(fig), use_container_width=True)

    elif m_view == 1:
        mix_totals = filtered.groupby("country")[list(SOURCE_COLS.keys())].sum().fillna(0)
        mix_pct = (mix_totals.div(mix_totals.sum(axis=1), axis=0) * 100).reset_index().melt(
            id_vars=["country"], var_name="source", value_name="share_pct"
        )
        mix_pct["source"] = mix_pct["source"].map(SOURCE_COLS)
        fig = px.bar(
            mix_pct, x="country", y="share_pct", color="source",
            labels={"country": t["lbl_country"], "share_pct": t["lbl_share_pct"], "source": t["lbl_source"]},
        )
        fig.update_layout(barmode="stack")
        st.plotly_chart(style_fig(fig, hover_unified=False), use_container_width=True)

    elif m_view == 2:
        mix_country = st.selectbox(t["mix_country_select"], selected_countries)
        c_df = ts_df[ts_df["country"] == mix_country]
        melted = c_df.melt(id_vars=["time_axis"], value_vars=list(SOURCE_COLS.keys()), var_name="source", value_name="mw")
        melted["source"] = melted["source"].map(SOURCE_COLS)
        melted["mw"] = melted["mw"].fillna(0)
        fig = px.area(
            melted, x="time_axis", y="mw", color="source",
            labels={"time_axis": t["lbl_time"], "mw": t["lbl_mw"], "source": t["lbl_source"]},
        )
        st.plotly_chart(style_fig(fig), use_container_width=True)

    else:
        fig = px.line(
            ts_df, x="time_axis", y="net_cross_border_mw", color="country",
            color_discrete_map=COUNTRY_COLORS, markers=is_daily,
            labels={"time_axis": t["lbl_time"], "net_cross_border_mw": t["lbl_trade_mw"], "country": t["lbl_country"]},
        )
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(style_fig(fig), use_container_width=True)

# ==================== TAB 3: ΚΑΙΡΟΣ & ΕΠΙΔΡΑΣΗ ====================
with tab3:
    w_view = st.radio(t["view_select"], [0, 1, 2], format_func=lambda i: t["weather_views"][i], horizontal=True, key="w_view")

    if w_view == 0:
        fig = px.scatter(
            filtered, x="wind_hub_speed_100m_ms", y="wind_mw", color="country",
            color_discrete_map=COUNTRY_COLORS, opacity=0.55,
            labels={"wind_hub_speed_100m_ms": t["lbl_wind_ms"], "wind_mw": t["lbl_wind_mw"], "country": t["lbl_country"]},
        )
    elif w_view == 1:
        fig = px.scatter(
            filtered, x="solar_hub_radiation_wm2", y="solar_mw", color="country",
            color_discrete_map=COUNTRY_COLORS, opacity=0.55,
            labels={"solar_hub_radiation_wm2": t["lbl_rad"], "solar_mw": t["lbl_solar_mw"], "country": t["lbl_country"]},
        )
    else:
        fig = px.scatter(
            filtered, x="renewable_share_pct", y="avg_price_eur_mwh", color="country",
            color_discrete_map=COUNTRY_COLORS, opacity=0.55,
            labels={"renewable_share_pct": t["lbl_ren_pct"], "avg_price_eur_mwh": t["lbl_price"], "country": t["lbl_country"]},
        )
    st.plotly_chart(style_fig(fig, hover_unified=False), use_container_width=True)

# ==================== TAB 4: ΧΑΡΤΗΣ WEATHER HUBS ====================
with tab4:
    st.subheader(t["map_title"])
    hubs_df = load_weather_hubs()
    hubs_mask = (
        hubs_df["country"].isin(selected_countries)
        & (hubs_df["hour_utc"].dt.date >= start_d)
        & (hubs_df["hour_utc"].dt.date <= end_d)
    )
    hubs_summary = (
        hubs_df.loc[hubs_mask]
        .groupby(
            ["country", "country_name", "location", "location_role", "role_description", "latitude", "longitude"],
            as_index=False,
        )
        .agg(
            avg_temp_c=("temp_c", "mean"),
            avg_wind_ms=("wind_speed_100m_ms", "mean"),
            avg_radiation_wm2=("solar_radiation_wm2", "mean"),
            avg_cloud_pct=("cloud_cover_pct", "mean"),
        )
        .round(2)
    )

    fig_map = px.scatter_geo(
        hubs_summary, lat="latitude", lon="longitude",
        color="location_role", color_discrete_map=ROLE_COLORS,
        hover_name="location",
        hover_data={
            "country_name": True, "role_description": True,
            "avg_temp_c": True, "avg_wind_ms": True, "avg_radiation_wm2": True,
            "latitude": False, "longitude": False,
        },
        scope="europe",
        labels={"location_role": t["lbl_role"], "avg_temp_c": t["lbl_temp"]},
    )
    fig_map.update_traces(marker=dict(size=14, line=dict(width=1.5, color="white")))
    fig_map.update_geos(fitbounds="locations", showcountries=True, countrycolor="lightgray")
    st.plotly_chart(style_fig(fig_map, height=460, hover_unified=False), use_container_width=True)

    with st.expander(t["exp_map_table"]):
        st.dataframe(
            hubs_summary[["country", "location", "location_role", "avg_temp_c", "avg_wind_ms", "avg_radiation_wm2", "avg_cloud_pct"]],
            use_container_width=True, hide_index=True,
        )

# --- Προεπισκόπηση πίνακα ---
with st.expander(t["exp_raw"]):
    st.dataframe(filtered.head(100), use_container_width=True)