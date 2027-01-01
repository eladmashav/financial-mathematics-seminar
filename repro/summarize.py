import sys, glob, os, pandas as pd, json
for scen in sys.argv[1:]:
    d = sorted(glob.glob(f"logs/{scen}/2*/"))[-1]
    m = pd.read_csv(d+"data/market_data.csv")
    a = pd.read_csv(d+"data/agent_data.csv")
    print(f"=== {scen}")
    print("price :", [round(x,2) for x in m.price])
    print("volume:", list(m.total_volume), " trades:", list(m.num_trades))
    last = a[a['round']==a['round'].max()]
    cols=['agent_id','agent_type','cash','available_shares','committed_shares','total_shares','committed_cash','dividend_cash','total_value']
    print(last[cols].to_string(index=False))
    v = d+"validation_errors.csv"
    if os.path.exists(v):
        ve = pd.read_csv(v); print("validation_errors rows:", len(ve))
        if len(ve): print(ve.head(4).to_string()[:900])
