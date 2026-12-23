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
small{color:#667}</style></head><body><main>
<header>{{i.BRAND}}</header>
<div class="sum">{{plan.name}} plan<b>&#8377;{{plan.price}}</b></div>
<div class="sheet">
<h3>Choose plan</h3><div class="box">{% for k,p in i.PLANS.items() %}
<a class="row {{'on' if k==key}}" href="?plan={{k}}"><span>{{p.name}}</span><span>&#8377;{{p.price}}</span></a>{% endfor %}</div>
<h3>Pay by UPI</h3><div class="box">
<div class="qr"><img src="{{qr}}" alt="UPI QR code"><br><small>Scan with any UPI app<br>{{i.UPI_ID}}</small></div>
<a class="row" href="{{upi}}"><span>Open UPI app</span><span>&rsaquo;</span></a></div>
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
    text = f"I paid Rs.{plan['price']} for the {plan['name']} plan. Screenshot attached."
    tg = f"https://t.me/{info.ADMIN_USERNAME}?text={quote(text)}"
    return render_template_string(PAGE, i=info, key=key, plan=plan, upi=upi, tg=tg,
                                  qr=segno.make(upi).svg_data_uri(scale=6, border=2))
