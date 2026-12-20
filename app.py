import os
from html import escape
from base64 import b64encode
from pathlib import Path
from datetime import date, datetime, timezone
import time
import re
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import dotenv_values
import langchain_config as api

st.set_page_config(page_title="Nexus Intelligence",layout="wide",initial_sidebar_state="auto")
s = st.session_state
names = ["GROQ_API_KEY","NEWS_API_KEY","GROQ_MODEL"]
if "config" not in s:
    env = dotenv_values(Path(__file__).with_name(".env"))
    def read(k):
        try:
            v = st.secrets.get(k)
        except FileNotFoundError:
            v = None
        v = v or os.getenv(k) or env.get(k) or ""
        return "" if v.startswith("PASTE_") else v
    s.config = list(map(read,names))
    s.config[2] = s.config[2] or api.DEFAULT
    s.history, s.saved, s.cache = [], {}, {}


groq, news, model = s.config
pages = ["Executive Overview","AI News Research","Market & Company Intelligence","News Explorer",
         "News Analytics","AI Insights & Risk Analysis","Saved Research","API Configuration","About & Documentation"]
providers = ("Groq","NewsAPI")
s.setdefault("route",0)
s.setdefault("checks",{})
s.setdefault("results",{})
def go(index):
    s.route = index

def status(j, key, selected):
    if not key:
        return "Key required"
    record = s.checks.get((j,key,selected if j==0 else None))
    if record:
        return record
    return "Untested"

def check(j,key,selected,operation,*args):
    identity = (key,selected if j==0 else None)
    try:
        result = operation(key,*args)
    except api.Problem:
        s.checks[(j,*identity)] = "Failed"
        raise
    s.checks[(j,*identity)] = "Connected"
    return result

PALETTE = ["#42dcff","#829aff","#bc9aff","#47debf","#67b5ff","#9d83ff"]
SURFACE = "#101c36"
st.html("<style>:root{" + "".join(f"--nx{n}:{c};" for n,c in enumerate(PALETTE)) +
        f"--surface:{SURFACE};" + "}</style>")
st.html("""<style>
.stApp,header[data-testid=stHeader]{background:#080f1e;color:#eef4ff;color-scheme:dark}
[data-testid=stSidebar]{background:#0c1527;border-right:1px solid #20304a;color:#eef4ff}
.block-container{max-width:1350px;padding-top:4rem}
h1,h2,h3,p,label,[data-testid=stMetricValue],.stMarkdown{color:inherit}
h1{letter-spacing:-1.3px;font-size:clamp(1.8rem,4vw,2.55rem)}
[data-testid=stCaptionContainer],small{color:#a7b8d3!important}
[data-testid=stVerticalBlockBorderWrapper],[data-testid=stMetric],[data-testid=stLayoutWrapper]:has(>div>div[data-testid=stVerticalBlock][style*="border"]){border-color:#273757!important}
[data-testid=stMetric],.st-key-gpanel,.st-key-npanel,.hero{background:#111d33;border:1px solid #293953;border-radius:16px;padding:1.1rem}
.hero{background:linear-gradient(115deg,#152e49,#112138);margin-bottom:7px}

[data-baseweb=input],[data-baseweb=select]>div,[data-baseweb=base-input],textarea{background:#172641!important;color:#f3f7ff!important;border-color:#415675!important}
input{color:#edf5ff!important;-webkit-text-fill-color:#edf5ff}
button[kind],a[kind]{background:#1c304e;color:#edf5ff;border:1px solid #375071;border-radius:10px;transition:.18s}
button[kind=primary]{background:#60e6c3;color:#06251f;font-weight:700}
button[kind]:hover,a[kind]:hover{border-color:#60e6c3;transform:translateY(-1px);color:#61e5cf;background:#142943}
[data-testid=stSidebar] button[kind]{text-align:left;justify-content:flex-start;padding:6px 10px;font-size:14px}
[data-testid=stSidebar] button[kind=secondary]{background:transparent;border-color:transparent;color:#c4d1e7}
[data-testid=stSidebar] button[kind=primary]{background:#14384a;color:#77efd3;border-color:#246177}
[data-testid=stSidebar] button[kind]:hover{background:#1a304d;color:white}
[data-testid=stSidebar] [data-testid=stVerticalBlock]{gap:5px}
[data-testid=stSidebarUserContent]{padding-top:0}
[data-testid=stSidebar] button[kind]>div{justify-content:flex-start;width:100%}
[data-testid=stSidebar] hr{margin:9px 0}
[data-testid=stSidebar] [data-testid=stSidebarHeader]{height:48px;padding:6px 14px}
.stApp{background:radial-gradient(ellipse at 73% 0,#101c3b 0,transparent 55%),#070e20}
button[kind=primary]{background:#3658de;color:white;border-color:#6382ff;box-shadow:0 3px 14px #294ac533}
button[kind]:hover{border-color:var(--nx0);color:white;box-shadow:0 0 15px #45caff20}
[data-testid=stSidebar] button[kind=primary]{background:linear-gradient(98deg,#204186,#14294b);color:white;border-color:#365892}
[data-testid=stSidebar] button[kind=primary] [data-testid=stIconMaterial]{color:var(--nx0)}
.cards{position:relative;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:6px 0 10px}
.tile{padding:18px;background:linear-gradient(115deg,#14253f,#101c31);border:1px solid #293e5a;border-radius:15px;box-shadow:0 5px 14px #0002}
.tile span{display:block;color:#b5c7df;font-size:14px;font-weight:500}
.tile b{font-size:clamp(23px,2vw,32px);display:block;margin-top:10px;letter-spacing:-.7px;color:#f3f8ff}
.tile em{font-size:14px;font-style:normal;display:flex;justify-content:space-between;margin-top:5px;color:#c6daff;gap:6px;flex-wrap:wrap}
.tile strong{color:#72ead0}.tile .off{color:#f8c881}
@media(max-width:1100px){.cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:540px){.cards{gap:8px}.tile{padding:12px}.tile b{font-size:21px}.tile span,.tile em{font-size:12px}.block-container{padding-inline:14px}}
.cards button.tile{position:relative;text-align:left;cursor:pointer;font:inherit;min-width:0;padding-right:28px;transition:background .25s,border-color .25s,box-shadow .25s,transform .22s}
.tile::after{content:"";position:absolute;right:14px;top:19px;background:var(--tone);height:7px;width:7px;border-radius:50%;box-shadow:0 0 10px var(--tone)}
.tile span{color:#cedeef}.tile b{line-height:1.2}.tile em{font-size:13px}
.cards .tile:is(:hover,[aria-pressed=true]),.nx-box:hover,.nx-box.nx-selected{border-color:color-mix(in srgb,var(--tone) 74%,#183250);box-shadow:0 4px 20px color-mix(in srgb,var(--tone) 11%,transparent);background:linear-gradient(115deg,color-mix(in srgb,var(--tone) 12%,var(--surface)),var(--surface))}
.cards .tile:hover{transform:translateY(-2px)}
.nx-info{font-size:14px;color:#c9d7ef;overflow-wrap:anywhere;line-height:1.6}
.nx-info strong{color:var(--tone);margin-right:10px}
.nx-box{--tone:var(--nx1);background:var(--surface);border:1px solid #273c60;border-radius:15px;padding:15px;transition:border-color .25s,box-shadow .25s;cursor:pointer}
.nx-box:focus-visible,.tile:focus-visible{outline:2px solid var(--nx0);outline-offset:3px}
.nx-box [data-testid=stPlotlyChart]{overflow:hidden;border-radius:12px}
.nx-extra{display:none;color:var(--tone);font-size:13px;margin:0}
.nx-selected .nx-extra{display:block}
.nx-note{color:#beceea;font-size:13px;padding:4px 8px;overflow-wrap:anywhere}
.nx-rail{position:absolute;top:0;left:0;height:3px;width:52px;z-index:3;pointer-events:none;border-radius:6px;background:var(--tone);box-shadow:0 0 12px var(--tone);transition:transform .32s cubic-bezier(.2,.82,.24,1),background .28s,box-shadow .28s}
.nx-rail.vertical{width:3px;height:26px}
@media(max-width:600px){.cards button.tile{padding:12px}.tile::after{right:8px;top:9px;width:5px;height:5px}.tile em{font-size:12px}.tile span{padding-right:5px}}
@media(prefers-reduced-motion:reduce){.nx-rail,.cards button.tile,.nx-box,button[kind]{transition:none!important;transform:none}.cards .tile:hover{transform:none}}
a{color:#76dbff!important}.brand{display:flex;gap:13px;align-items:center;font:bold 21px system-ui;letter-spacing:3px}
.brand span{display:block;font:600 10px system-ui;letter-spacing:2px;color:#89dccc}
</style>""")
brand = """<div class="brand"><svg width="44" height="46" viewBox="0 0 48 48">
<path fill="#669afe" d="M3 13L23 2l21 11v22l-8 5V17l-13-7-12 7v9l-8-5Z"/>
<path fill="#61edcc" d="M3 25l8 5 12 7 6-4L14 23v-9l19 13v12l-10 7L3 35Z"/>
<circle cx="25" cy="18" r="4" fill="white"/></svg><div>NEXUS<span>INTELLIGENCE</span></div></div>"""
# Streamlit sanitizes inline SVG nodes. Embed the same local artwork as an image.
symbol = re.search(r"<svg.*?</svg>",brand,re.S).group()
svg = symbol.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
brand = brand.replace(symbol, '<img alt="" width="44" height="46" src="data:image/svg+xml;base64,'+b64encode(svg.encode()).decode()+'">')
with st.sidebar:
    st.html(brand)
    st.html("<small>AI-Powered News & Market Research</small>")
    st.divider()
    icons = ["dashboard","manage_search","business","newspaper","monitoring","policy","bookmarks","settings","info"]
    for index,label in enumerate(pages):
        st.button(label,key=f"page_{index}",on_click=go,args=(index,),width="stretch",
                  icon=f":material/{icons[index]}:",type="primary" if index==s.route else "secondary")
    st.divider()
    sidebar_status = st.container()
i = s.route
today = datetime.now(timezone.utc).date()
st.html(f'<small style="letter-spacing:2px">NEXUS &nbsp; / &nbsp; RESEARCH DESK &nbsp; &nbsp; {today:%d %b %Y}</small>')
st.title(pages[i],anchor=False)

def setup():
    if s.get("notice"):
        for name in ("secret0","secret1"):
            s[name] = ""
    st.html('<div class="hero"><b>Connect your research workspace</b><br><small>NewsAPI supplies articles. Groq turns their metadata into cited insights. Leave a field blank to keep its existing key.</small></div>')
    values = []
    for j,col in enumerate(st.columns(2)):
        provider = ["Groq","NewsAPI"][j]
        with col, st.container(key=["gpanel","npanel"][j]):
            st.subheader(provider)
            st.html('<div class="nx-extra">'+("Tests model access with a short prompt." if not j else "Tests article retrieval with a market search.")+'</div>')
            if not j:
                st.markdown("Open [Groq Console](https://console.groq.com/keys), sign in or register. Choose **API Keys → Create API Key**. Copy it and paste below.")
            else:
                st.markdown("Register or sign in at [NewsAPI](https://newsapi.org/). Open your dashboard, locate your **API key**, copy it and paste below.")
            st.code(names[j]+"=PASTE_YOUR_"+provider.upper()+"_KEY_HERE",language=None)
            values.append(st.text_input(names[j],type="password",placeholder="Paste key here",key="secret"+str(j)).strip() or s.config[j])
            if not j:
                if "catalog_key" in s and s.catalog_key != values[0]:
                    s.pop("catalog",None)
                    s.pop("catalog_key",None)
                    s.pop("model_picker",None)
                if st.button("Load available models"):
                    try:
                        with st.spinner("Checking Groq model access..."):
                            s.catalog = api.available_models(values[0])
                        s.catalog_key = values[0]
                        s.model_picker = model if model in s.catalog else s.catalog[0]
                    except api.Problem as e:
                        s.pop("catalog",None)
                        st.error(str(e))
                options = s.get("catalog") or list(dict.fromkeys([model,*api.SUGGESTED]))
                choice = st.selectbox("GROQ_MODEL",options,key="model_picker",accept_new_options=True)
                if s.get("catalog"):
                    st.caption("Models listed by Groq. Test the selection before saving.")
                    if model not in options:
                        st.info("The saved model is missing from this list. Test the new selection and save to apply it.")
                else:
                    st.caption("Suggested models only. Load available models to check your account.")
            else:
                st.caption("The connection test makes one news request. Plan limits apply.")
            if st.button("Test "+provider+" Connection"):
                try:
                    if not values[j]:
                        raise api.Problem("Paste a key first.")
                    with st.spinner("Testing "+provider+"..."):
                        if j:
                            check(j,values[j],choice,api.retrieve,"markets")
                        else:
                            check(j,values[j],choice,api.generate,choice)
                    st.success("Connected")
                except api.Problem as e:
                    st.error(str(e))
            state = status(j,values[j],choice)
            draft = values[j]!=s.config[j] or (not j and choice!=model)
            st.caption(("Unsaved settings" if draft else "Current settings")+" / "+state)
    st.caption("Save applies to this session only. For persistent local setup edit .env. Tests use quota.")
    if st.button("Save Configuration",type="primary"):
        if all(values) and choice:
            if values[1]!=news:
                s.cache.clear()
            s.checks = {k:v for k,v in s.checks.items() if k in ((0,values[0],choice),(1,values[1],None))}
            s.config = values+[choice]
            s.notice = True
            st.rerun()
        else:
            st.warning("Both keys and a model are required.")
    if s.pop("notice",False):
        st.success("Configuration saved for this session.")
    if all(s.config):
        st.button("Start research",on_click=go,args=(1,))

def articles(rows):
    for num,a in enumerate(rows,1):
        with st.container(border=True):
            st.caption(f"[{num}]   {a['source']}   /   {a['published']} UTC")
            st.text(a["title"])
            st.text(a["description"])
            st.link_button("Read original ↗",a["url"])

def report(r):
    st.subheader(r["topic"],anchor=False)
    st.caption(r["time"]+"  ·  "+r["model"]+"  ·  Metadata only. Verify claims against the originals.")
    if r["analysis"]:
        for heading,body in r["analysis"].items():
            st.markdown("**"+heading+"**")
            st.text(body)
    else:
        st.warning("No AI report available. Source metadata is still accessible.")
    export = [r["topic"],r["time"],r["model"],"Based on metadata only",*[
        k+"\n"+v for k,v in r["analysis"].items()], "Sources",*[
        f"[{n}] {a['title']} | {a['source']} | {a['published']} UTC\n{a['url']}" for n,a in enumerate(r["rows"],1)]]
    left,right = st.columns(2)
    if left.button("Save research",type="primary"):
        s.saved[r["id"]]=r
        st.success("Saved in this session.")
    right.download_button("Export report","\n\n".join(export),"nexus-report.txt")
    st.subheader("Sources")
    articles(r["rows"])

LANGUAGE_OPTIONS = {
    "🇮🇳 English (India)": "en",
    "🇺🇸 English (United States)": "en",
    "🇬🇧 English (United Kingdom)": "en",
    "🌐 All languages": None,
    "🇸🇦 العربية (Arabic) · Saudi Arabia": "ar",
    "🇨🇳 中文 (Chinese) · China": "zh",
    "🇳🇱 Nederlands (Dutch) · Netherlands": "nl",
    "🇫🇷 Français (French) · France": "fr",
    "🇩🇪 Deutsch (German) · Germany": "de",
    "🇮🇱 עברית (Hebrew) · Israel": "he",
    "🇮🇹 Italiano (Italian) · Italy": "it",
    "🇳🇴 Norsk (Norwegian) · Norway": "no",
    "🇧🇷 Português (Portuguese) · Brazil": "pt",
    "🇵🇹 Português (Portuguese) · Portugal": "pt",
    "🇷🇺 Русский (Russian) · Russia": "ru",
    "🇪🇸 Español (Spanish) · Spain": "es",
    "🇸🇪 Svenska (Swedish) · Sweden": "sv",
    "🇵🇰 اردو (Urdu) · Pakistan": "ud",
}

def search():
    if i==2:
        st.caption("Focus the brief on a company or industry and its business outlook.")
        focus = st.radio("Coverage",["Company","Industry"],horizontal=True)
    else:
        focus = "Equity research"
    if not (groq and news):
        st.info("Connect NewsAPI and Groq to retrieve articles and generate a report.")
        st.button("Configure APIs",on_click=go,args=(7,))
    q = st.text_input("Research topic",key=f"topic_{i}",placeholder="Company, ticker, sector or industry")
    a,b,c = st.columns([2.5,1.3,1])
    language_label = a.selectbox("Language",list(LANGUAGE_OPTIONS),key=f"language_{i}")
    lang = LANGUAGE_OPTIONS[language_label]
    st.caption("NewsAPI filters by language only. Flags indicate regions and do not restrict publisher location.")
    st.caption("Hindi (हिन्दी), Marathi (मराठी) and Japanese (日本語) are unavailable as NewsAPI filters. Try All languages with keywords in the original script.")
    order = b.selectbox("Sort by",["publishedAt","relevancy","popularity"])
    page = c.number_input("Page",1,100,1)
    dates = st.date_input("Publication range · optional",value=[],max_value=date.today())
    if st.button("Run research",type="primary"):
        if len(dates)==1 or not re.search(r"\w",q) or len(q.strip())>500:
            st.warning("Enter a topic and complete or clear the date range.")
            return
        if not (groq and news):
            st.warning("Save both keys in API Configuration first.")
            return
        params = (q.strip(),lang,order,*(dates or (None,None)),page)
        try:
            with st.spinner("Retrieving source metadata…"):
                started = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                if params not in s.cache or time.time()-s.cache[params][0]>300:
                    s.cache[params]=(time.time(),check(1,news,model,api.retrieve,*params))
                rows,stamp = s.cache[params][1]
            r = dict(id=len(s.history),topic=q.strip(),time=stamp,started=started,focus=focus,model=model,rows=rows,analysis={},filters=f"{focus} · {language_label} · {order} · Page {page} · {dates or 'All available dates'}")
            s.history.append(r)
            s.results[focus] = r
            if not rows:
                st.info("No usable articles. Broaden the topic or change the dates.")
                return
            with st.spinner("Checking model access and preparing a cited brief…"):
                r["analysis"] = check(0,groq,model,api.generate,model,rows,focus+": "+q)
        except api.Problem as e:
            st.error(str(e))
            if "rows" not in locals():
                return
    current = s.results.get(focus)
    if current and current["rows"]:
        report(current)
    elif not current:
        st.caption("Run a search to see developments, risks and linked sources.")

def dashboard():
    rows = {a["url"]:a for r in s.history for a in r["rows"]}
    df = pd.DataFrame(list(rows.values()))
    if i==0:
        daily = {a["url"] for r in s.history if r["time"][:10]==today.isoformat() for a in r["rows"]}
        sources = {a["source"] for a in rows.values()} - {"Unknown"}
        latest = max((a["published"][:10] for a in rows.values()),default="—")
        metrics = [("Total News Articles Retrieved",len(rows)),("Unique News Sources",len(sources)),
                   ("Research Queries",len(s.history)),("Today's Retrieved Articles",len(daily)),("Latest Article Date",latest)]
        recent = sorted(rows.values(),key=lambda a:a["published"],reverse=True)
        details = [
            f"{len(rows)} distinct article links across {len(s.history)} completed searches. Repeated URLs count once.",
            " · ".join(sorted(sources)) or "Publishers will appear here after your first search.",
            " · ".join(r["topic"] for r in s.history[-4:][::-1]) or "Run a search to start your query history.",
            f"{len(daily)} distinct articles retrieved on {today} UTC. Cached results retain their original retrieval date.",
            recent[0]["title"] if recent else "The latest published headline will appear here.",
            "Check each provider in API Configuration. Status reflects the last test or request for the saved settings."
        ]
        connections = ""
        for j,name in enumerate(providers):
            state = status(j,s.config[j],model)
            color = "" if state=="Connected" else "off"
            connections += f'<em>{name}<strong class="{color}">{state}</strong></em>'
        metrics.append(("API Connection Status",None))
        cards = ""
        for n,(label,value) in enumerate(metrics):
            body = connections if value is None else f"<b>{value}</b>"
            cards += (f'<button type="button" class="tile" style="--tone:var(--nx{n})" '
                      f'data-note="{escape(details[n])}" aria-pressed="false"><span>{label}</span>{body}</button>')
        st.html(f'<div class="cards">{cards}</div><div class="nx-info" aria-live="polite"></div>')
    else:
        st.caption("Explore publication dates, publisher distribution and coverage across searches.")
        topics = st.multiselect("Compare topics",sorted({r["topic"] for r in s.history}))
        if topics:
            df = pd.DataFrame([a for r in s.history if r["topic"] in topics for a in r["rows"]])
            if len(df):
                df = df.drop_duplicates("url")
    with st.container(horizontal=True):
        st.button("New research",type="primary",on_click=go,args=(1,),icon=":material/search:")
        st.button("Configure APIs",on_click=go,args=(7,),icon=":material/settings:")
    log = pd.DataFrame([{"Topic":r["topic"],"Searched":r.get("started",r["time"]),"Retrieved":r["time"],"Articles":len(r["rows"]),"Search":r["id"]+1} for r in s.history])
    if i==4 and topics and len(log):
        log = log[log.Topic.isin(topics)]
    if len(df):
        df["Day"]=df.published.str[:10]
        with st.spinner("Preparing coverage charts..."):
            charts = [px.line(df.groupby("Day").size().reset_index(name="Articles"),x="Day",y="Articles",markers=True,title="Publication trend"),
                  px.pie(df,names="source",hole=.65,title="Articles by source")]
        if i==4:
            charts += [px.histogram(df,x="source",title="Publisher frequency"),
                       px.scatter(df,x="published",y="source",hover_name="title",title="Publication timeline"),
                       px.bar(log.groupby("Topic",as_index=False).Articles.sum(),x="Topic",y="Articles",title="Topic volume · includes repeats"),
                       px.line(log,x="Search",y="Articles",markers=True,title="Results by search")]
        for n,fig in enumerate(charts):
            if n%2==0:
                sides = st.columns(2)
            tone = PALETTE[n]
            trace = fig.data[0]
            if trace.type=="pie":
                fig.update_traces(marker=dict(colors=PALETTE,line=dict(color=SURFACE,width=3)),
                                  hovertemplate="%{label} · %{value} articles (%{percent})<extra></extra>")
            else:
                fig.update_traces(marker_color=tone,hovertemplate="%{x} · %{y}<extra></extra>")
                if trace.type=="scatter":
                    fig.update_traces(marker_size=9,line_color=tone)
                    if n==3:
                        fig.update_traces(hovertemplate="%{hovertext}<br>%{x} · %{y}<extra></extra>")
                fig.update_xaxes(gridcolor="#20324e",automargin=True)
                fig.update_yaxes(gridcolor="#20324e",automargin=True)
            fig.update_layout(colorway=PALETTE,template="plotly_dark",paper_bgcolor=SURFACE,
                              plot_bgcolor=SURFACE,height=330,margin=dict(l=24,r=22,t=55,b=24),
                              font=dict(color="#cbdaf2"),title_font=dict(size=17,color="#eef5ff"),
                              hoverlabel=dict(bgcolor="#142846",font_color="white",bordercolor=tone),
                              transition_duration=240,clickmode="event",uirevision=f"{i}-{n}")
            with sides[n%2].container(key=f"viz{n}"):
                st.plotly_chart(fig,width="stretch",theme=None,key=f"chart_{i}_{n}")
                st.html(f'<div class="nx-note" aria-live="polite">{len(df)} unique articles · Select a point for details</div>')
        if i==0:
            with st.container(key="recent"):
                st.subheader("Recent news articles")
                st.html(f'<div class="nx-extra">Showing {min(len(recent),3)} of {len(recent)} articles, newest publication first.</div>')
                articles(recent[:3])
    else:
        if i==0:
            st.html('<div class="hero"><b>No articles retrieved yet</b><br><small>Connect your providers and run a search to see publication trends, articles by source and the latest headlines.</small><div class="nx-extra">Use Configure APIs to check access, then select New research.</div></div>')
        else:
            st.info("No coverage for this selection. Search a topic or clear the topic filter to see charts.")
    with st.container(key="activity"):
        st.subheader("Latest research activity")
        st.html(f'<div class="nx-extra">{len(log)} completed searches · Times shown in UTC</div>')
        if len(log):
            st.dataframe(log.iloc[::-1],hide_index=True,width="stretch")
        else:
            st.caption("Your completed queries and result counts will appear here.")

def explorer():
    rows = list({a["url"]:a for r in s.history for a in r["rows"]}.values())
    q = st.text_input("Filter headlines and descriptions").casefold()
    sources = st.multiselect("Publisher",sorted({a["source"] for a in rows}))
    dates = st.date_input("Published between",value=[])
    desc = st.toggle("Newest first",True)
    results = [a for a in rows if q in (a["title"]+" "+a["description"]).casefold()
               and (not sources or a["source"] in sources)
               and (not dates or dates[0]<=date.fromisoformat(a["published"][:10])<=dates[-1])]
    st.caption(f"{len(results)} matches in session coverage")
    if not results:
        st.info("Try a different filter." if rows else "Run your first search to browse and filter articles.")
    articles(sorted(results,key=lambda a:a["published"],reverse=desc))
    st.button("Search more news",on_click=go,args=(1,))

if i==8:
    st.html(brand)
    st.markdown("""### AI-Powered News & Market Research
Research companies and sectors using a Python and Streamlit workspace. [NewsAPI](https://newsapi.org/docs/endpoints/everything) retrieves up to ten results per page. LangChain sends the topic and metadata to [Groq](https://console.groq.com/docs/models) for cited analysis. Plotly visualizes session coverage.

Start in API Configuration, then run AI News Research. Adjust dates and page to explore coverage. Save briefs and download them before closing the session.

Results may be delayed, incomplete or plan-limited. Metadata is cached for five minutes. AI interpretations may be inaccurate. Check original articles before making decisions. No investment advice.""")
    st.button("Open setup",on_click=go,args=(7,))
elif i==7:
    setup()
elif i in (0,4):
    dashboard()
elif i in (1,2):
    search()
elif i==3:
    explorer()
else:
    pool = list(s.saved.values()) if i==6 else [r for r in s.history if r["analysis"]]
    if i==5:
        st.caption("Review cited sentiment, possible impacts and uncertainties from completed AI reports.")
        risks_only = st.toggle("Focus on risks and sentiment",True)
    if i==6:
        st.caption("Saved for this session only. Select a previous search to reopen or save it.")
        if st.toggle("Previous searches"):
            pool=s.history
    if pool:
        item = st.selectbox("Choose research",list(reversed(pool)),format_func=lambda r:f"{r['id']+1} · {r['topic']} · {r['time']}")
        st.caption(item["filters"])
        if i==6 and item["id"] in s.saved and st.button("Delete saved copy"):
            del s.saved[item["id"]]
            st.rerun()
        if i==5 and risks_only:
            item = {**item,"analysis":{k:item["analysis"][k] for k in ("Risks and uncertainties","Sentiment","Further research areas")}}
            for title,body in item["analysis"].items():
                st.subheader(title)
                st.text(body)
            articles(item["rows"])
        else:
            report(item)
    else:
        st.info("No research in this view yet.")
    st.button("New research",on_click=go,args=(1,))


with sidebar_status:
    st.caption(f"Session library · {len(s.saved)} saved")
    for j,name in enumerate(providers):
        st.caption(name+" / "+status(j,s.config[j],s.config[2]))

# Static enhancement only. Provider data stays in escaped markup or Plotly.
# Reuse one observer across Streamlit reruns and keep UI choices in this tab.
st.html("""<script>
(() => {
 const root=document, $=(q,base=root)=>base.querySelector(q);
 const all=(q,base=root)=>Array.from(base.querySelectorAll(q));
 if(window.nexusMotion){window.nexusMotion();return}
 const cache={};
 function choice(key,val){
   try{
     if(val!==undefined) sessionStorage.setItem('nexus.'+key,val);
     return sessionStorage.getItem('nexus.'+key);
   }catch{if(val!==undefined)cache[key]=val;return cache[key]}
 }
 const main='[data-testid=stMainBlockContainer]';
 function rail(host,target,key,color,vertical=false){
   if(!host||!target)return;
   if(getComputedStyle(host).position==='static')host.style.position='relative';
   let bar=$('.nx-'+key,host);
   if(!bar){
     bar=document.createElement('div');
     bar.className='nx-rail nx-'+key+(vertical?' vertical':'');
     bar.setAttribute('aria-hidden','true');
     host.append(bar);
   }
   const a=host.getBoundingClientRect(),b=target.getBoundingClientRect();
   const x=b.left-a.left+host.scrollLeft+(vertical?1:18);
   const y=b.top-a.top+host.scrollTop+(vertical?(b.height-26)/2:0);
   bar.style.setProperty('--tone',color);
   bar.style.transform='translate3d('+x+'px,'+y+'px,0)';
 }
 function cards(index){
   const group=$('.cards'),target=all('.tile',group||root)[index];
   if(!group||!target)return;
   all('.tile',group).forEach(b=>b.setAttribute('aria-pressed',String(b===target)));
   rail(group,target,'metric',target.style.getPropertyValue('--tone'));
   const detail=$('.nx-info');
   if(detail && detail.dataset.index!==String(index)){
     const title=document.createElement('strong');
     title.textContent=$('span',target).textContent;
     detail.style.setProperty('--tone',target.style.getPropertyValue('--tone'));
     detail.replaceChildren(title,document.createTextNode(target.dataset.note||''));
     detail.dataset.index=index;
   }
 }
 function selectBox(box,page){
   if(!box)return;
   all('.nx-box').forEach(b=>b.classList.toggle('nx-selected',b===box));
   rail($(main),box,'section',box.style.getPropertyValue('--tone'));
   choice('box'+page,box.dataset.nx);
   const note=$('.nx-note',box);
   if(note && !note.dataset.point){
      const title=$('.gtitle',box)?.textContent;
      if(title && !note.textContent.startsWith(title))note.textContent=title+' · '+note.textContent;
   }
 }
 function bindPlot(box){
   const plot=$('.js-plotly-plot',box);
   if(!plot||!plot.on||plot.nxBound)return;
   plot.nxBound=true;
   plot.on('plotly_click',event=>{
     const point=event.points?.[0],note=$('.nx-note',box);
     if(!point||!note)return;
     const name=point.label??point.x;
     note.textContent=String(name)+' · '+String(point.value??point.y)+(point.hovertext?' · '+point.hovertext:'');
     note.dataset.point='yes';
     all('.point,.slice path',plot).forEach(el=>{
       const d=el.__data__;
       const idx=d?.i??d?.ptNumber??d?.pointNumber??d?.pts?.[0]?.i;
       if(idx!==undefined){
         el.style.transition='opacity .2s,filter .2s';
         el.style.opacity=idx===point.pointNumber?'1':'.48';
         el.style.filter=idx===point.pointNumber?'drop-shadow(0 0 4px #57deff)':'';
       }
     });
   });
 }
 let pending=false;
 function refresh(){
   pending=false;
   const nav=$('[data-testid=stSidebar] button[kind=primary]');
   const page=nav?.innerText||'';
   if(!page)return;
   rail($('[data-testid=stSidebarUserContent]'),nav,'menu','var(--nx0)',true);
   cards(Number(choice('metric')||0));
   const keys=['viz0','viz1','viz2','viz3','viz4','viz5','recent','activity','gpanel','npanel'];
   const boxes=[];
   keys.forEach((key,n)=>{
     const box=$('.st-key-'+key);
     if(!box)return;
     boxes.push(box);
     if(!box.classList.contains('nx-box')||box.dataset.nx!==key){
       box.dataset.nx=key;
       box.classList.add('nx-box');
       box.style.setProperty('--tone','var(--nx'+(n%6)+')');
       box.tabIndex=0;
       box.setAttribute('role','group');
       box.setAttribute('aria-label',$('h3,.gtitle',box)?.textContent||key);
     }
     bindPlot(box);
   });
   const hero=$('.hero');
   if(hero && !hero.closest('.nx-box')){
     hero.classList.add('nx-box');hero.dataset.nx='welcome';hero.tabIndex=0;
     hero.style.setProperty('--tone','var(--nx0)');
   }
   if(hero)boxes.unshift(hero);
   if(boxes.length)selectBox(boxes.find(b=>b.dataset.nx===choice('box'+page))||boxes[0],page);
   else $('.nx-section')?.remove();
 }
 function schedule(){if(!pending){pending=true;requestAnimationFrame(refresh)}}
 window.nexusMotion=schedule;
 root.addEventListener('click',event=>{
   const tile=event.target.closest('.tile');
   if(tile){const n=all('.cards .tile').indexOf(tile);choice('metric',n);cards(n)}
   const box=event.target.closest('.nx-box');
   if(box){
     selectBox(box,$('[data-testid=stSidebar] button[kind=primary]')?.innerText||'');
     schedule();
   }
 },true);
 root.addEventListener('keydown',event=>{
   if(event.target.matches('.nx-box') && ['Enter',' '].includes(event.key)){
     event.preventDefault();event.target.click();
   }
 });
 new MutationObserver(schedule).observe(root.body,{childList:true,subtree:true,attributes:true,attributeFilter:['kind']});
 new ResizeObserver(schedule).observe(root.body);
 window.addEventListener('resize',schedule);
 root.addEventListener('transitionend',schedule,true);
 schedule();
})();
</script>""",unsafe_allow_javascript=True)
