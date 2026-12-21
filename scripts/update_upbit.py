"""계산기용 upbit.json 생성: 업비트 공시 BTC 일평균가액 + 빗썸·코인원 공개 API로 같은 공식(KST 0~24시 거래대금÷거래량) 계산.
사용: python3 -I update_upbit.py <출력경로>
출력: {"start","end","v":업비트[], "b":빗썸[], "c":코인원[]}  (start부터 하루씩, 값 없으면 null)"""
import sys, json, datetime as dt, urllib.request, tempfile, os, time
import openpyxl
KST = dt.timezone(dt.timedelta(hours=9))
UA = {"User-Agent": "btc-gift-calc/1.0"}
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(2)
    raise err

out = sys.argv[1]
START = "2021-12-01"
yesterday = (dt.datetime.now(KST).date() - dt.timedelta(days=1)).isoformat()

# 업비트 공식 공시
xl = os.path.join(tempfile.mkdtemp(), "upbit.xlsx")
urllib.request.urlretrieve("https://uptax-notice.s3.ap-northeast-2.amazonaws.com/daily-average-prices.xlsx", xl)
wb = openpyxl.load_workbook(xl, read_only=True)
up = {}
for t in wb.sheetnames:
    for r in wb[t].iter_rows(values_only=True):
        if r and r[0] == "BTC":
            up[t] = round(float(r[1]), 2); break

# 빗썸: KST 일봉의 누적 거래대금/거래량
bt, to = {}, None
while True:
    url = "https://api.bithumb.com/v1/candles/days?market=KRW-BTC&count=200" + ("&to=" + to.replace(" ", "%20") if to else "")
    rows = get(url)
    if not isinstance(rows, list) or not rows: break
    for c in rows:
        d = c["candle_date_time_kst"][:10]
        if c["candle_acc_trade_volume"]: bt[d] = round(c["candle_acc_trade_price"] / c["candle_acc_trade_volume"], 2)
    last = rows[-1]["candle_date_time_kst"]
    if last[:10] <= START: break
    to = last.replace("T", " ")
    time.sleep(0.2)

# 코인원: 1시간봉을 KST 날짜별로 합산
agg, ts = {}, int(time.time() * 1000)
stop = int(dt.datetime.fromisoformat(START).replace(tzinfo=KST).timestamp() * 1000)
while ts > stop:
    j = get(f"https://api.coinone.co.kr/public/v2/chart/KRW/BTC?interval=1h&size=500&timestamp={ts}")
    ch = j.get("chart") or []
    if not ch: break
    for c in ch:
        d = dt.datetime.fromtimestamp(c["timestamp"] / 1000, KST).date().isoformat()
        q, v = agg.get(d, (0.0, 0.0))
        agg[d] = (q + float(c["quote_volume"]), v + float(c["target_volume"]))
    nxt = min(c["timestamp"] for c in ch) - 1
    if nxt >= ts: break
    ts = nxt
    time.sleep(0.2)
co = {d: round(q / v, 2) for d, (q, v) in agg.items() if v > 0}

end = max(up)
s, e = dt.date.fromisoformat(START), dt.date.fromisoformat(end)
V, B, C, x = [], [], [], s
while x <= e:
    k = x.isoformat(); V.append(up.get(k)); B.append(bt.get(k)); C.append(co.get(k)); x += dt.timedelta(days=1)
json.dump({"start": START, "end": end, "v": V, "b": B, "c": C}, open(out, "w"), separators=(",", ":"))
n = lambda a: sum(1 for z in a if z is not None)
print("ok", START, end, "upbit", n(V), "bithumb", n(B), "coinone", n(C))
