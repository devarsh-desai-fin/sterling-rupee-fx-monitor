"""Download raw series from FRED (public CSV endpoint) and compile the monthly GBP/INR dataset."""
import pandas as pd, io, subprocess, os
SERIES = {
 "EXINUS":"usd_spot_inr_per_usd",       # monthly avg INR per USD
 "EXUSUK":"usd_per_gbp",                # monthly avg USD per GBP
 "INDCPIALLMINMEI":"cpi_india",         # India CPI all items (OECD via FRED), 2015=100
 "GBRCPIALLMINMEI":"cpi_uk",            # UK CPI all items (OECD via FRED), 2015=100
 "IRSTCI01INM156N":"short_rate_india",  # India immediate (call money) rate, % p.a.
 "IRSTCI01GBM156N":"short_rate_uk",     # UK central bank (Bank of England) rate, % p.a.
 "INDIRLTLT01STM":"long_rate_india",    # India 10y govt bond yield, % p.a.
 "IRLTLT01GBM156N":"long_rate_uk",      # UK 10y govt bond yield, % p.a. (OECD via FRED)
}
os.makedirs("data/raw",exist_ok=True)
frames=[]
for sid,name in SERIES.items():
    url=f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
    txt=subprocess.run(["curl","-s","-m","60",url],capture_output=True,text=True).stdout
    open(f"data/raw/{sid}.csv","w").write(txt)
    d=pd.read_csv(io.StringIO(txt),parse_dates=["observation_date"]).set_index("observation_date")
    d.columns=[name]; d[name]=pd.to_numeric(d[name],errors="coerce")
    frames.append(d)
df=pd.concat(frames,axis=1).sort_index()
df=df[df.index>="1999-01-01"]
df["spot_inr_per_gbp"]=df.usd_spot_inr_per_usd*df.usd_per_gbp   # derived: INR per GBP = INR/USD x USD/GBP
df["infl_india_yoy"]=(df.cpi_india/df.cpi_india.shift(12)-1)*100
df["infl_uk_yoy"]=(df.cpi_uk/df.cpi_uk.shift(12)-1)*100
df["infl_diff"]=df.infl_india_yoy-df.infl_uk_yoy
df["short_diff"]=df.short_rate_india-df.short_rate_uk
df["long_diff"]=df.long_rate_india-df.long_rate_uk
df["spot_yoy_pct"]=(df.spot_inr_per_gbp/df.spot_inr_per_gbp.shift(12)-1)*100
df.index.name="date"
df.to_csv("data/gbp_inr_dataset.csv",float_format="%.6f")
print(df.tail(3).T); print(df.apply(lambda s:s.last_valid_index()))
