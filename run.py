from argparse import ArgumentParser
from collections import deque
from csv import DictWriter,reader
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import correlation
from urllib.request import urlopen
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parent
LIB="https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html"
BASE="https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
URLS={"us":BASE+"F-F_Research_Data_Factors_CSV.zip","ex":BASE+"Developed_ex_US_3_Factors_CSV.zip"}
START,END="199101","202512"
WINDOW=36
CORR_LIMIT=.65
DD_LIMIT=-.20

def parse(raw):
    with ZipFile(BytesIO(raw)) as z:
        names=[n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(names)!=1:raise ValueError("unexpected French archive")
        lines=z.read(names[0]).decode("latin-1").splitlines()
    d={}
    for r in reader(lines):
        if len(r)!=5 or len(r[0].strip())!=6 or not r[0].strip().isdigit():continue
        m=r[0].strip()
        if not START<=m<=END:continue
        if m in d or not 1<=int(m[4:])<=12:raise ValueError("invalid or duplicate monthly record")
        excess,smb,hml,rf=(float(x)/100 for x in r[1:])
        if any(not -.9<v<1 for v in (excess,smb,hml,rf)):raise ValueError("missing or invalid value")
        d[m]=(excess+rf,smb,hml)
    return d,lines[0].strip()
def q(x):return round(x,6) if x is not None else None
def analyse(a,b):
    months=[f"{y}{m:02}" for y in range(1991,2026) for m in range(1,13)]
    if set(a)!=set(months) or set(b)!=set(months):raise ValueError("incomplete joint history")
    equity=[1.,1.];high=equity.copy()
    zipped=deque(maxlen=WINDOW)
    rows=[]
    for m in months:
        ar,sm,va=a[m];br,_,ex_val=b[m]
        equity=[equity[0]*(1+ar),equity[1]*(1+br)]
        high=[max(equity[0],high[0]),max(equity[1],high[1])]
        dd=[x/p-1 for x,p in zip(equity,high,strict=True)]
        zipped.append((ar,br,sm,va,ex_val))
        if len(zipped)==WINDOW:
            us,ex,size,value,foreign_value=zip(*zipped)
            cc=correlation(value,foreign_value);sv=correlation(size,value);eq=correlation(us,ex)
        else: cc=sv=eq=None
        rows.append(dict(month=m,us_drawdown_pct=q(100*dd[0]),ex_us_drawdown_pct=q(100*dd[1]),rolling_hml_us_ex_us=q(cc),
                         rolling_us_smb_hml=q(sv),rolling_market_us_ex_us=q(eq),both_benchmarks_below_20pct=all(v<=DD_LIMIT for v in dd),
                         cross_region_hml_high=cc is not None and cc>=CORR_LIMIT))
    quarterly=[r for r in rows if r["month"][4:] in ("03","06","09","12")]
    def extrema(k):return min(rows,key=lambda r:r[k])
    periods=runs(rows,"both_benchmarks_below_20pct")
    coupling=runs(rows,"cross_region_hml_high")
    return {"monthly_observations":len(rows),"quarterly":quarterly,"joint_drawdown_episodes":periods,"value_coupling_episodes":coupling,
            "worst":{"us":{k:extrema("us_drawdown_pct")[k] for k in ("month","us_drawdown_pct")},
                    "ex":{k:extrema("ex_us_drawdown_pct")[k] for k in ("month","ex_us_drawdown_pct")}},
            "coupling_alert_months":sum(r["cross_region_hml_high"] for r in rows),"joint_drawdown_alert_months":sum(r["both_benchmarks_below_20pct"] for r in rows)}
def runs(rows,key):
    result=[];current=[]
    def add():
        result.append({"start_month":current[0],"end_month":current[-1],"months":len(current)})
        current.clear()
    for r in rows:
        if r[key]:current.append(r["month"])
        elif current:add()
    if current:add()
    return result
def render(r):
    recent=r["quarterly"][-12:]; cols=list(recent[0])
    tr="".join("<tr>"+"".join(f'<td>{x if x is not None else "—"}</td>' for x in record.values())+"</tr>" for record in recent)
    th="".join(f'<th>{x.replace("_"," ")}</th>' for x in cols)
    hml=r["quarterly"][-1]["rolling_hml_us_ex_us"]
    worst=r["worst"]
    return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Drawdown and factor coupling monitor</title>
<style>body{{background:#eff4f0;color:#183129;font:16px system-ui;margin:0}}main{{max-width:1000px;margin:auto;padding:20px}}section{{background:white;border-radius:14px;padding:17px;margin:15px 0}}td,th{{text-align:left;padding:9px;border-bottom:1px solid #cddbd5}}table{{min-width:640px}}.scroll{{overflow:auto}}</style>
<main><a href="README.md">Project methods</a><h1>Drawdown and factor coupling monitor</h1><p>French data library research benchmarks · 1991–2025 · a return co-movement proxy, not actual crowded positioning</p>
<section><h2>Joint equity drawdown</h2><p>{r["joint_drawdown_alert_months"]} monthly closes saw both benchmark drawdowns reach 20%. Worst US month-end drawdown: {worst["us"]["us_drawdown_pct"]:.1f}% ({worst["us"]["month"]}). Worst developed ex-US: {worst["ex"]["ex_us_drawdown_pct"]:.1f}% ({worst["ex"]["month"]}).</p></section>
<section><h2>Value co-movement proxy</h2><p>US vs developed ex-US value-factor 36-month correlation was {hml:+.2f} at December 2025. {r["coupling_alert_months"]} windows reached the 0.65 review threshold. HML is high book-to-market minus low book-to-market. High historical correlation can reflect shared shocks; it does not show leverage, trading concentration, liquidity, holdings or forced liquidation.</p></section>
<section class=scroll><h2>Recent quarter-end snapshots</h2><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></section>
<section><h2>Analyst hand-off</h2><p>Review dates are generated from data reported per effective month, not release dates. Windows overlap, so repeated signals are not independent observations. Check position-level exposure and liquidity before calling anything a crowding risk. Market proxies are non-tradable, in USD, and monthly drawdowns can omit intra-month troughs.</p><p><a href="quarterly.csv">Derived snapshots</a> · <a href="report.json">Review episodes and data provenance</a> · <a href="{LIB}">Input benchmark provider</a></p></section></main></html>"""
def main():
    p=ArgumentParser();p.add_argument("--cache",type=Path);args=p.parse_args()
    all_raw={}
    for k,u in URLS.items():
        if args.cache:all_raw[k]=(args.cache/f"{k}.zip").read_bytes()
        else:
            with urlopen(u,timeout=45) as f:all_raw[k]=f.read()
    data={k:parse(v) for k,v in all_raw.items()}
    d=analyse(data["us"][0],data["ex"][0]);d["window_months"]=WINDOW
    d["thresholds"]={"joint_drawdown_pct":DD_LIMIT*100,"value_factor_correlation":CORR_LIMIT}
    d["source"]={k:{"url":URLS[k],"sha256":sha256(v).hexdigest(),"description":data[k][1]} for k,v in all_raw.items()}
    (ROOT/"report.json").write_text(json.dumps(d,indent=2)+"\n",encoding="utf-8")
    (ROOT/"index.html").write_text(render(d),encoding="utf-8")
    with (ROOT/"quarterly.csv").open("w",encoding="utf-8",newline="") as f:
        w=DictWriter(f,list(d["quarterly"][0]));w.writeheader();w.writerows(d["quarterly"])
if __name__=="__main__":main()
