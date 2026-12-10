import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="NSE Heatmap Mobile", layout="centered", page_icon="🔥")
st_autorefresh(interval=180000, key="auto") # auto-refresh every 3 mins

IST = timezone(timedelta(hours=5, minutes=30))
st.title("🔥 NSE Sector Leader")
st.caption("Auto Live | Same NSE Price | For info only, not advice")

# 10 Sectors + Top 10 stocks each
SECTORS = {
 "NIFTY BANK": {"ticker":"^NSEBANK","stocks":["HDFCBANK.NS","ICICIBANK.NS","SBIN.NS","KOTAKBANK.NS","AXISBANK.NS","INDUSINDBK.NS","BANKBARODA.NS","PNB.NS","FEDERALBNK.NS","AUBANK.NS"]},
 "NIFTY IT": {"ticker":"^CNXIT","stocks":["TCS.NS","INFY.NS","HCLTECH.NS","WIPRO.NS","TECHM.NS","LTIM.NS","PERSISTENT.NS","COFORGE.NS","MPHASIS.NS","LTTS.NS"]},
 "NIFTY AUTO": {"ticker":"^CNXAUTO","stocks":["TATAMOTORS.NS","M&M.NS","MARUTI.NS","BAJAJ-AUTO.NS","EICHERMOT.NS","HEROMOTOCO.NS","TVSMOTOR.NS","ASHOKLEY.NS","BHARATFORG.NS","EXIDEIND.NS"]},
 "NIFTY FMCG": {"ticker":"^CNXFMCG","stocks":["ITC.NS","HINDUNILVR.NS","NESTLEIND.NS","BRITANNIA.NS","DABUR.NS","GODREJCP.NS","TATACONSUM.NS","VBL.NS","COLPAL.NS","MARICO.NS"]},
 "NIFTY PHARMA": {"ticker":"^CNXPHARMA","stocks":["SUNPHARMA.NS","CIPLA.NS","DRREDDY.NS","DIVISLAB.NS","LUPIN.NS","AUROPHARMA.NS","ZYDUSLIFE.NS","ALKEM.NS","TORNTPHARM.NS","BIOCON.NS"]},
 "NIFTY METAL": {"ticker":"^CNXMETAL","stocks":["TATASTEEL.NS","JSWSTEEL.NS","HINDALCO.NS","VEDL.NS","COALINDIA.NS","HINDZINC.NS","NMDC.NS","SAIL.NS","NATIONALUM.NS","JINDALSTEL.NS"]},
 "NIFTY ENERGY": {"ticker":"^CNXENERGY","stocks":["RELIANCE.NS","ONGC.NS","NTPC.NS","POWERGRID.NS","BPCL.NS","IOC.NS","GAIL.NS","TATAPOWER.NS","ADANIGREEN.NS","HINDPETRO.NS"]},
 "NIFTY PSU BANK": {"ticker":"^CNXPSUBANK","stocks":["SBIN.NS","BANKBARODA.NS","PNB.NS","CANBK.NS","UNIONBANK.NS","INDIANB.NS","BANKINDIA.NS","MAHABANK.NS","CENTRALBK.NS","IOB.NS"]},
 "NIFTY REALTY": {"ticker":"^CNXREALTY","stocks":["DLF.NS","GODREJPROP.NS","PRESTIGE.NS","OBEROIRLTY.NS","BRIGADE.NS","SOBHA.NS","PHOENIXLTD.NS","ANANTRAJ.NS","NBCC.NS","MACROTECH.NS"]},
 "NIFTY INFRA": {"ticker":"^CNXINFRA","stocks":["LT.NS","ULTRACEMCO.NS","GRASIM.NS","ADANIPORTS.NS","NTPC.NS","POWERGRID.NS","ONGC.NS","RELIANCE.NS","BHARTIARTL.NS","TATAPOWER.NS"]},
}

@st.cache_data(ttl=180)
def get_live():
    sector_tickers = [v["ticker"] for v in SECTORS.values()]
    stock_tickers = list(set(sum([v["stocks"] for v in SECTORS.values()], [])))
    all_t = sector_tickers + stock_tickers
    data = yf.download(all_t, period="5d", interval="1d", progress=False, auto_adjust=False, threads=True)
    closes = data['Close']
    vols = data['Volume']
    rows_sec, rows_stk = [], []
    for sec, info in SECTORS.items():
        t = info["ticker"]
        try:
            c = closes[t].dropna()
            chg = (c.iloc[-1]-c.iloc[-2])/c.iloc[-2]*100
            rows_sec.append({"sector":sec,"pChange":round(float(chg),2),"price":round(float(c.iloc[-1]),2)})
        except: pass
        for s in info["stocks"]:
            try:
                c = closes[s].dropna()
                chg = (c.iloc[-1]-c.iloc[-2])/c.iloc[-2]*100
                v = float(vols[s].dropna().iloc[-1]) if s in vols else 1
                rows_stk.append({"symbol":s.replace(".NS",""),"sector":sec,"pChange":round(float(chg),2),"price":round(float(c.iloc[-1]),2),"vol":v})
            except: pass
    sec_df = pd.DataFrame(rows_sec).sort_values("pChange",ascending=False)
    stk_df = pd.DataFrame(rows_stk)
    return sec_df, stk_df

try:
    with st.spinner("Fetching live..."):
        sec_df, stk_df = get_live()
    now = datetime.now(IST).strftime("%d %b %I:%M %p IST")
    st.write(f"Updated: {now} | Market: 9:15-15:30")
    leader = sec_df.iloc[0]
    laggard = sec_df.iloc[-1]
    st.success(f"🏆 LEADING: **{leader['sector']} {leader['pChange']}%**")
    st.error(f"📉 LAGGARD: {laggard['sector']} {laggard['pChange']}%")

    st.subheader("1. Sector Heatmap - Today")
    fig1 = px.treemap(sec_df, path=['sector'], values=[1]*len(sec_df),
        color='pChange', color_continuous_scale='RdYlGn', color_continuous_midpoint=0,
        custom_data=['sector','pChange'])
    fig1.update_traces(texttemplate="%{label}<br>%{customdata[1]}%", textfont_size=15)
    fig1.update_layout(height=450, margin=dict(t=10,l=10,r=10,b=10))
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("2. Which Stocks Leading?")
    sel = st.selectbox("Choose Sector", sec_df['sector'].tolist(), index=0)
    top = stk_df[stk_df['sector']==sel].sort_values("pChange",ascending=False).head(10)

    st.markdown(f"⭐ **Top in {sel}:**")
    fig2 = px.treemap(top, path=['symbol'], values='vol',
        color='pChange', color_continuous_scale='RdYlGn', color_continuous_midpoint=0)
    fig2.update_traces(texttemplate="%{label}<br>%{color:.2f}%")
    fig2.update_layout(height=400, margin=dict(t=10,l=10,r=10,b=10))
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(top[['symbol','price','pChange']].style.background_gradient(subset=['pChange'],cmap='RdYlGn',vmin=-2,vmax=2), use_container_width=True, hide_index=True)

    if st.button("🔄 Refresh Now"):
        st.cache_data.clear()
        st.rerun()

except Exception as e:
    st.error("Market closed / No data on weekend. Shows last close on Mon-Fri 9:15+")
