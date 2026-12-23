import os, sys
from urllib.parse import urlencode, quote
from flask import Flask, request, render_template_string
import segno

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import info

app = Flask(__name__)

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{i.BRAND}} - Pay</title><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#1f5fe0;color:#111}
main{max-width:460px;margin:auto}header{padding:20px 16px;color:#fff;font-size:22px;font-weight:700}
.sum{background:#eaf1ff;margin:0 16px 16px;padding:18px;border-radius:14px}.sum b{display:block;font-size:30px}
.sheet{background:#fff;border-radius:22px 22px 0 0;padding:20px 16px;min-height:70vh}
.box{border:1px solid #e3e6ee;border-radius:14px;overflow:hidden;margin-bottom:16px}
a.row{display:flex;justify-content:space-between;padding:16px;border-bottom:1px solid #e3e6ee;color:#111;text-decoration:none}
a.row:last-child{border:0}a.on{background:#eaf1ff;font-weight:700}
.qr{text-align:center;padding:16px}.qr img{width:230px;max-width:100%}
a.btn{display:block;text-align:center;background:#0a1024;color:#fff;padding:16px;border-radius:10px;text-decoration:none}
small{color:#667}
body{background:linear-gradient(160deg,#3b82f6,#1e3a8a) fixed}
header{display:flex;gap:12px;align-items:center}
.logo{width:48px;height:48px;border-radius:14px;background:linear-gradient(145deg,#fff,#c7d7ff);color:#1e3a8a;display:grid;place-items:center;box-shadow:0 6px 0 #16307a,0 12px 20px #0005}
.sum{transform:perspective(700px) rotateX(8deg);box-shadow:0 8px 0 #b9ccf5,0 20px 30px #0005}
.box{box-shadow:0 6px 0 #dbe1ee,0 14px 24px #1e3a8a22}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:18px}
.app{display:flex;align-items:center;gap:10px;padding:14px 12px;border-radius:14px;background:linear-gradient(#fff,#f1f4fb);border:1px solid #e3e6ee;box-shadow:0 6px 0 #c9d1e4,0 10px 16px #0002;color:#111;text-decoration:none;font-weight:600;transition:.08s}
.app i{width:30px;height:30px;flex:none;border-radius:50%;display:grid;place-items:center;color:#fff;font-style:normal;box-shadow:inset 0 -3px 5px #0004}
.app:active,a.btn:active{transform:translateY(5px);box-shadow:0 1px 0 #c9d1e4}
a.btn{box-shadow:0 6px 0 #000,0 12px 20px #0004}
</style></head><body><main>
<header><span class="logo">{{i.BRAND[0]}}</span>{{i.BRAND}}</header>
<div class="sum">{{plan.name}} plan<b>&#8377;{{plan.price}}</b></div>
<div class="sheet">
<h3>Choose plan</h3><div class="box">{% for k,p in i.PLANS.items() %}
<a class="row {{'on' if k==key}}" href="?plan={{k}}"><span>{{p.name}}</span><span>&#8377;{{p.price}}</span></a>{% endfor %}</div>
<h3>Pay with</h3><div class="grid">{% for name,color,link in apps %}
<a class="app" href="{{link}}"><i style="background:{{color}}">{{name[0]}}</i>{{name}}</a>{% endfor %}</div>
<div class="box">
<div class="qr"><img src="{{qr}}" alt="UPI QR code"><br><small>Scan with any UPI app<br>{{i.UPI_ID}}</small></div></div>
<a class="btn" href="{{tg}}">I've paid - send screenshot</a>
<p><small>Your plan is activated after the payment is checked.</small></p>
</div></main></body></html>"""

@app.get("/")
def home():
    key = request.args.get("plan")
    if key not in info.PLANS:
        key = next(iter(info.PLANS))
    plan = info.PLANS[key]
    upi = "upi://pay?" + urlencode({
        "pa": info.UPI_ID, "pn": info.PAYEE_NAME, "am": plan["price"],
        "cu": "INR", "tn": f"{plan['name']} plan"}, quote_via=quote, safe="@")
    query = upi.split("?", 1)[1]
    apps = [("Google Pay", "#1a73e8", "tez://upi/pay?" + query),
            ("PhonePe", "#5f259f", "phonepe://pay?" + query),
            ("Paytm", "#00a8e8", "paytmmp://pay?" + query),
            ("Other UPI", "#0a1024", upi)]
    text = f"I paid Rs.{plan['price']} for the {plan['name']} plan. Screenshot attached."
    tg = f"https://t.me/{info.ADMIN_USERNAME}?text={quote(text)}"
    return render_template_string(PAGE, i=info, key=key, plan=plan, apps=apps, tg=tg,
                                  qr=segno.make(upi).svg_data_uri(scale=6, border=2))
    
