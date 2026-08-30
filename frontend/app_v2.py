import hashlib
from io import BytesIO
import pandas as pd
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8001"
st.set_page_config(page_title="AI Data Intelligence", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
.block-container{max-width:1500px;padding-top:1.5rem;padding-bottom:3rem}
.hero{padding:.4rem 0 1rem}.hero h1{font-size:3rem;font-weight:850;margin:0}.hero p{font-size:1.05rem;opacity:.65}
div[data-testid="stMetric"]{padding:1rem;border-radius:15px;border:1px solid rgba(128,128,128,.25);background:rgba(128,128,128,.05)}
.card{padding:1rem 1.2rem;border-radius:14px;border:1px solid rgba(128,128,128,.25);background:rgba(128,128,128,.045);margin-bottom:.75rem}
.answer{padding:1.1rem 1.2rem;border-radius:14px;border:1px solid rgba(128,128,128,.25);background:rgba(128,128,128,.07);margin:.6rem 0 1rem}
.footer{text-align:center;opacity:.45;padding:2rem 0 1rem}
</style>
""", unsafe_allow_html=True)

def money(v):
    return f"₹{float(v):,.0f}"

def short_money(v):
    v=float(v)
    if abs(v)>=1_000_000:return f"₹{v/1_000_000:.2f}M"
    if abs(v)>=1_000:return f"₹{v/1_000:.1f}K"
    return money(v)

def message(x):
    return str(x.get("message", "")) if isinstance(x,dict) else str(x)

def backend_ok():
    try:return requests.get(f"{API_URL}/health",timeout=2).status_code==200
    except Exception:return False

def analyze(raw,name):
    try:
        r=requests.post(f"{API_URL}/analyze",files={"file":(name,raw,"text/csv")},timeout=120)
        return (r.json(),None) if r.status_code==200 else (None,f"API Error {r.status_code}: {r.text}")
    except requests.exceptions.ConnectionError:return None,"FastAPI backend is not reachable."
    except requests.exceptions.Timeout:return None,"Analysis timed out."
    except Exception as e:return None,str(e)

def metrics(df):
    rev=pd.to_numeric(df.get("revenue",0),errors="coerce").fillna(0).sum()
    prof=pd.to_numeric(df.get("profit",0),errors="coerce").fillna(0).sum()
    qty=pd.to_numeric(df.get("quantity",0),errors="coerce").fillna(0).sum()
    n=len(df); margin=prof/rev*100 if rev else 0
    return dict(revenue=rev,profit=prof,quantity=qty,orders=n,margin=margin,avg_order=rev/n if n else 0,avg_profit=prof/n if n else 0,avg_price=rev/qty if qty else 0)

def monthly_anomalies(df):
    if not {'order_date','revenue'}<=set(df.columns): return []
    x=df.copy(); x['order_date']=pd.to_datetime(x['order_date'],errors='coerce'); x['revenue']=pd.to_numeric(x['revenue'],errors='coerce'); x=x.dropna(subset=['order_date','revenue'])
    if len(x)==0:return []
    m=x.groupby(x.order_date.dt.to_period('M')).revenue.sum().reset_index(); m['growth']=m.revenue.pct_change()*100
    out=[]
    for _,r in m.iloc[1:].iterrows():
        if r.growth>=50: out.append(('up',r.order_date.strftime('%B %Y'),r.growth,r.revenue))
        elif r.growth<=-30: out.append(('down',r.order_date.strftime('%B %Y'),r.growth,r.revenue))
    return out

def ask(q,df):
    q=q.lower().strip(); m=metrics(df)
    if not q:return "Type a question about revenue, profit, products, regions, discounts, margins or trends."
    p=r=None
    if 'product' in df.columns and len(df):
        p=df.groupby('product').agg(revenue=('revenue','sum'),profit=('profit','sum'),quantity=('quantity','sum')); p['margin']=p.profit.div(p.revenue.replace(0,pd.NA))*100
    if 'region' in df.columns and len(df):
        r=df.groupby('region').agg(revenue=('revenue','sum'),profit=('profit','sum')); r['margin']=r.profit.div(r.revenue.replace(0,pd.NA))*100
    if any(k in q for k in ['most profitable product','highest profit product','best product by profit']):
        x=p.profit.idxmax(); return f"**{x}** is the most profitable product, with **{money(p.loc[x,'profit'])}** profit and a **{p.loc[x,'margin']:.2f}%** margin."
    if any(k in q for k in ['highest revenue product','top revenue product','best selling product']):
        x=p.revenue.idxmax(); return f"**{x}** leads product revenue at **{money(p.loc[x,'revenue'])}**."
    if any(k in q for k in ['highest margin product','best margin product']):
        x=p.margin.idxmax(); return f"**{x}** has the highest product margin at **{p.loc[x,'margin']:.2f}%**."
    if any(k in q for k in ['most profitable region','highest profit region','best region']):
        x=r.profit.idxmax(); return f"**{x}** is the most profitable region, generating **{money(r.loc[x,'profit'])}** profit with a **{r.loc[x,'margin']:.2f}%** margin."
    if any(k in q for k in ['highest revenue region','top region revenue']):
        x=r.revenue.idxmax(); return f"**{x}** leads regional revenue at **{money(r.loc[x,'revenue'])}**."
    if 'discount' in q:
        if {'discount','profit'}<=set(df.columns):
            c=pd.to_numeric(df.discount,errors='coerce').corr(pd.to_numeric(df.profit,errors='coerce'))
            return f"Discount and profit have a **{'negative' if c<0 else 'positive'}** relationship (correlation **{c:.2f}**). Correlation does not prove causation."
    if any(k in q for k in ['margin','profit margin']):return f"Current profit margin is **{m['margin']:.2f}%**."
    if 'revenue' in q:return f"Current filtered revenue is **{money(m['revenue'])}** across **{m['orders']:,} orders**."
    if 'profit' in q:return f"Current filtered profit is **{money(m['profit'])}**, with a **{m['margin']:.2f}%** margin."
    if any(k in q for k in ['units','quantity']):return f"Current filtered quantity is **{m['quantity']:,.0f} units**."
    if any(k in q for k in ['trend','monthly','strongest month']):
        if {'order_date','revenue'}<=set(df.columns):
            x=df.copy(); x.order_date=pd.to_datetime(x.order_date,errors='coerce'); x=x.dropna(subset=['order_date']); mm=x.groupby(x.order_date.dt.to_period('M')).revenue.sum(); z=mm.idxmax(); return f"The strongest revenue month is **{z.strftime('%B %Y')}** at **{money(mm.loc[z])}**."
    return "Try: *Which product has the highest profit?*, *Which region has the highest revenue?*, *What is the profit margin?*, or *How are discounts related to profit?*"

with st.sidebar:
    st.title("📊 AI Data Intelligence")
    st.caption("Business Intelligence • v2")
    st.divider()
    page=st.radio("Navigate",["🏠 Executive Dashboard","📋 Dataset","🧹 Data Quality","🛍️ Product Performance","🌎 Regional Performance","📈 Trends","🔍 Patterns & Anomalies","💡 AI Insights","🎯 Recommendations"],label_visibility="collapsed")
    st.divider(); st.markdown("### Backend")
    st.success("FastAPI Connected") if backend_ok() else st.warning("FastAPI Offline — local analytics available")
    st.caption(API_URL)

st.markdown('<div class="hero"><h1>📊 AI Data Intelligence</h1><p>Turn raw business data into clear insights, trends and decisions.</p></div>',unsafe_allow_html=True)
upload=st.file_uploader("📁 Upload your CSV dataset",type=['csv'])
if not upload:
    st.info("👆 Upload a CSV file to begin.")
    st.markdown("### New in v2\n\n- 🎛️ Global filters\n- 💬 Ask Your Data\n- 🚨 Revenue anomaly detection\n- 🏆 Revenue/profit/margin leaders\n- 📤 Filtered CSV export\n- 🧹 Transparent data-quality scoring")
    st.stop()
raw=upload.getvalue(); h=hashlib.md5(raw).hexdigest()
try: df=pd.read_csv(BytesIO(raw))
except Exception as e: st.error(str(e)); st.stop()
for c in ['quantity','unit_price','discount','cost','revenue','profit']:
    if c in df: df[c]=pd.to_numeric(df[c],errors='coerce')
if 'order_date' in df: df['order_date']=pd.to_datetime(df['order_date'],errors='coerce')
if st.session_state.get('hash')!=h and backend_ok():
    with st.spinner('🤖 Generating backend analysis...'):
        res,err=analyze(raw,upload.name)
    if res is not None: st.session_state.hash=h; st.session_state.result=res
    elif err: st.warning(err)
a=st.session_state.get('result',{}).get('analysis',{}); patterns=a.get('patterns',[]); insights=a.get('insights',[]); recommendations=a.get('recommendations',[])

st.markdown("### 🎛️ Analysis Filters")
cols=st.columns(4); f=df.copy()
if 'order_date' in df and df.order_date.notna().any():
    lo,hi=df.order_date.min().date(),df.order_date.max().date(); dr=cols[0].date_input('Date range',(lo,hi),min_value=lo,max_value=hi)
    if isinstance(dr,tuple) and len(dr)==2:f=f[f.order_date.dt.date.between(dr[0],dr[1])]
if 'region' in df:
    x=cols[1].selectbox('Region',['All']+sorted(df.region.dropna().astype(str).unique()));
    if x!='All':f=f[f.region.astype(str)==x]
if 'product' in df:
    x=cols[2].selectbox('Product',['All']+sorted(df.product.dropna().astype(str).unique()));
    if x!='All':f=f[f.product.astype(str)==x]
if 'category' in df:
    x=cols[3].selectbox('Category',['All']+sorted(df.category.dropna().astype(str).unique()));
    if x!='All':f=f[f.category.astype(str)==x]
st.caption(f"Showing {len(f):,} of {len(df):,} rows")
m=metrics(f)

if page=='🏠 Executive Dashboard':
    st.markdown('### 🏠 Executive Dashboard')
    c=st.columns(4); c[0].metric('💰 Revenue',short_money(m['revenue'])); c[1].metric('📈 Profit',short_money(m['profit'])); c[2].metric('📊 Profit Margin',f"{m['margin']:.2f}%"); c[3].metric('📦 Units Sold',f"{m['quantity']:,.0f}")
    c=st.columns(4); c[0].metric('🧾 Orders',f"{m['orders']:,}"); c[1].metric('💵 Avg Revenue / Order',money(m['avg_order'])); c[2].metric('💰 Avg Profit / Order',money(m['avg_profit'])); c[3].metric('🏷️ Avg Selling Price',money(m['avg_price']))
    st.divider(); l,r=st.columns(2)
    with l: st.subheader('Revenue vs Profit'); st.bar_chart(pd.Series({'Revenue':m['revenue'],'Profit':m['profit']}))
    with r:
        st.subheader('🏆 Performance Leaders')
        if 'product' in f and len(f):
            p=f.groupby('product').agg(Revenue=('revenue','sum'),Profit=('profit','sum')); p['Margin']=p.Profit.div(p.Revenue.replace(0,pd.NA))*100
            x=p.Revenue.idxmax(); y=p.Profit.idxmax(); z=p.Margin.idxmax(); st.metric('Revenue Leader',str(x),money(p.loc[x,'Revenue'])); st.metric('Profit Leader',str(y),money(p.loc[y,'Profit'])); st.metric('Margin Leader',str(z),f"{p.loc[z,'Margin']:.2f}%")
    st.divider(); st.subheader('🚨 Business Alerts')
    alerts=monthly_anomalies(f)
    if alerts:
        for k,mo,g,rev in alerts: st.success(f"🚀 **{mo}** revenue increased **{g:.1f}%** to **{money(rev)}**.") if k=='up' else st.warning(f"⚠️ **{mo}** revenue decreased **{abs(g):.1f}%** to **{money(rev)}**.")
    else: st.info('No large monthly revenue movements detected.')
    st.divider(); st.subheader('💬 Ask Your Data'); q=st.text_input('Ask a business question',placeholder='Which product has the highest profit?');
    if q: st.markdown(f'<div class="answer"><b>Answer</b><br><br>{ask(q,f)}</div>',unsafe_allow_html=True)

elif page=='📋 Dataset':
    st.markdown('### 📋 Dataset Overview'); c=st.columns(4); c[0].metric('Rows',f'{len(f):,}'); c[1].metric('Columns',f'{len(f.columns):,}'); c[2].metric('Missing Values',f'{int(f.isna().sum().sum()):,}'); c[3].metric('File Size',f'{upload.size/1024:.1f} KB')
    st.dataframe(f,use_container_width=True,height=500,hide_index=True); st.download_button('📤 Download filtered CSV',f.to_csv(index=False).encode(),file_name='ai_data_intelligence_filtered.csv',mime='text/csv')
    info=pd.DataFrame({'Column':f.columns,'Data Type':[str(f[c].dtype) for c in f.columns],'Missing Values':[int(f[c].isna().sum()) for c in f.columns],'Unique Values':[int(f[c].nunique()) for c in f.columns]}); st.dataframe(info,use_container_width=True,hide_index=True)

elif page=='🧹 Data Quality':
    st.markdown('### 🧹 Data Quality & Structure'); missing=int(f.isna().sum().sum()); dup=int(f.duplicated().sum()); cells=f.shape[0]*f.shape[1]; complete=(cells-missing)/cells*100 if cells else 100; dup_rate=dup/len(f)*100 if len(f) else 0; score=max(0,min(100,complete-dup_rate)); c=st.columns(4); c[0].metric('Quality Score',f'{score:.1f}%'); c[1].metric('Completeness',f'{complete:.1f}%'); c[2].metric('Duplicate Rows',dup); c[3].metric('Duplicate Rate',f'{dup_rate:.1f}%'); st.caption('Quality Score = completeness − duplicate-row rate.'); st.success('🟢 Excellent data quality.') if score>=95 else st.warning('🟡 Good data quality.') if score>=80 else st.error('🔴 Data quality needs attention.');
    info=pd.DataFrame({'Column':f.columns,'Data Type':[str(f[c].dtype) for c in f.columns],'Missing Values':[int(f[c].isna().sum()) for c in f.columns],'Unique Values':[int(f[c].nunique()) for c in f.columns]}); st.dataframe(info,use_container_width=True,hide_index=True)

elif page=='🛍️ Product Performance':
    st.markdown('### 🛍️ Product Performance')
    if 'product' not in f: st.info('No product column detected.')
    else:
        p=f.groupby('product').agg(Revenue=('revenue','sum'),Profit=('profit','sum'),Units=('quantity','sum')); p['Margin']=p.Profit.div(p.Revenue.replace(0,pd.NA))*100; l,r=st.columns(2); l.subheader('Revenue by Product'); l.bar_chart(p.Revenue.sort_values(ascending=False)); r.subheader('Profit by Product'); r.bar_chart(p.Profit.sort_values(ascending=False)); st.dataframe(p.sort_values('Revenue',ascending=False).style.format({'Revenue':'₹{:,.0f}','Profit':'₹{:,.0f}','Units':'{:,.0f}','Margin':'{:.2f}%'}),use_container_width=True)

elif page=='🌎 Regional Performance':
    st.markdown('### 🌎 Regional Performance')
    if 'region' not in f: st.info('No region column detected.')
    else:
        r=f.groupby('region').agg(Revenue=('revenue','sum'),Profit=('profit','sum'),Units=('quantity','sum')); r['Margin']=r.Profit.div(r.Revenue.replace(0,pd.NA))*100; l,x=st.columns(2); l.subheader('Revenue by Region'); l.bar_chart(r.Revenue.sort_values(ascending=False)); x.subheader('Profit by Region'); x.bar_chart(r.Profit.sort_values(ascending=False)); st.dataframe(r.sort_values('Revenue',ascending=False).style.format({'Revenue':'₹{:,.0f}','Profit':'₹{:,.0f}','Units':'{:,.0f}','Margin':'{:.2f}%'}),use_container_width=True)

elif page=='📈 Trends':
    st.markdown('### 📈 Trend Analysis')
    if {'order_date','revenue'}<=set(f.columns):
        x=f.dropna(subset=['order_date']); mm=x.groupby(x.order_date.dt.to_period('M')).agg(Revenue=('revenue','sum'),Profit=('profit','sum'),Quantity=('quantity','sum')).reset_index(); mm['Month']=mm.order_date.dt.to_timestamp(); mm['Revenue Growth']=mm.Revenue.pct_change()*100; mm['Profit Growth']=mm.Profit.pct_change()*100; c=st.columns(2); best=mm.loc[mm.Revenue.idxmax()]; worst=mm.loc[mm.Revenue.idxmin()]; c[0].metric('🏆 Best Revenue Month',best.Month.strftime('%B %Y'),money(best.Revenue)); c[1].metric('📉 Lowest Revenue Month',worst.Month.strftime('%B %Y'),money(worst.Revenue)); st.line_chart(mm.set_index('Month').Revenue); d=mm[['Month','Revenue','Profit','Quantity','Revenue Growth','Profit Growth']].copy(); d.Month=d.Month.dt.strftime('%B %Y'); st.dataframe(d.style.format({'Revenue':'₹{:,.0f}','Profit':'₹{:,.0f}','Quantity':'{:,.0f}','Revenue Growth':'{:.2f}%','Profit Growth':'{:.2f}%'}),use_container_width=True,hide_index=True)
    else: st.info('Date and revenue columns are required.')

elif page=='🔍 Patterns & Anomalies':
    st.markdown('### 🔍 Patterns & Anomalies'); alerts=monthly_anomalies(f)
    for k,mo,g,rev in alerts: st.markdown(f'<div class="card">{"🚀" if k=="up" else "⚠️"} <b>{mo}</b><br><br>Revenue {"increased" if k=="up" else "decreased"} <b>{abs(g):.1f}%</b> to <b>{money(rev)}</b>.</div>',unsafe_allow_html=True)
    if not alerts: st.info('No large monthly movements detected.')
    if patterns:
        st.divider(); st.subheader('Backend Detected Patterns')
        for i,x in enumerate(patterns,1): st.markdown(f'<div class="card">🔎 <b>Pattern {i}</b><br><br>{message(x)}</div>',unsafe_allow_html=True)

elif page=='💡 AI Insights':
    st.markdown('### 💡 AI Insights')
    if insights:
        for i,x in enumerate(insights,1): st.markdown(f'<div class="card">💡 <b>Insight {i}</b><br><br>{message(x)}</div>',unsafe_allow_html=True)
    else: st.info('No backend AI insights available. Start FastAPI and re-upload the dataset.')
    st.divider(); st.subheader('💬 Ask Your Data'); q=st.text_input('Ask about the current filters',placeholder='Which region is most profitable?');
    if q: st.markdown(f'<div class="answer"><b>Answer</b><br><br>{ask(q,f)}</div>',unsafe_allow_html=True)

elif page=='🎯 Recommendations':
    st.markdown('### 🎯 Recommendations')
    for i,x in enumerate(recommendations,1): st.markdown(f'<div class="card">🎯 <b>Recommendation {i}</b><br><br>{message(x)}</div>',unsafe_allow_html=True)
    if m['margin']<15: st.warning(f'Profit margin is {m["margin"]:.2f}%. Review pricing, discounts and costs.')
    elif m['margin']<25: st.info(f'Profit margin is {m["margin"]:.2f}%. Monitor pricing and cost efficiency.')
    else: st.success(f'Profit margin is {m["margin"]:.2f}%. Overall profitability is strong.')
    if {'discount','profit'}<=set(f.columns):
        corr=pd.to_numeric(f.discount,errors='coerce').corr(pd.to_numeric(f.profit,errors='coerce'))
        if pd.notna(corr) and corr<-.2: st.warning(f'Discounts have a negative profit relationship in the filtered data (correlation {corr:.2f}). Review discount strategy.')

st.divider(); st.markdown('<div class="footer">AI Data Intelligence • Business Intelligence & Decision Support</div>',unsafe_allow_html=True)
