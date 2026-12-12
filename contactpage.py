# Contact page – "Get in touch" section (premium card layout)

def _i(path, fill=False):
    a = 'fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" {a}>{path}</svg>'

IC = {
    "phone": _i('<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>'),
    "wa": _i('<path d="M3.5 20.5 5 16a8.5 8.5 0 1 1 3.2 3.1z"/><path d="M9 8.6c0 3 2.4 5.9 5.7 6.4l1-1.2-1.8-.9-.8.8c-1-.4-2-1.4-2.4-2.4l.8-.8-.9-1.8-1.2 1"/>'),
    "mail": _i('<rect x="2.5" y="4.5" width="19" height="15" rx="2.5"/><path d="m3 6.5 9 6.5 9-6.5"/>'),
    "ig": _i('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".6" fill="currentColor"/>'),
    "pin": _i('<path d="M12 21s-7-6.1-7-11.5A7 7 0 0 1 19 9.5C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>'),
    "clock": _i('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    "nav": _i('<path d="m3 11 18-8-8 18-2-8z"/>'),
    "copy": _i('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>'),
    "arrow": _i('<path d="M5 12h14M13 6l6 6-6 6"/>'),
}

CSS = """
/* ---------- Contact page ---------- */
.ct{background:linear-gradient(180deg,#fff 0%,#fbf8f6 100%);padding:64px 0 72px}
.ct .wrap{max-width:1180px;background:none!important;border:0!important;box-shadow:none!important}
.ct-head{text-align:center;max-width:620px;margin:0 auto 40px}
.ct-head .kicker{display:inline-flex;align-items:center;gap:10px;font:600 12px 'Jost',sans-serif;letter-spacing:2.4px;text-transform:uppercase;color:#8f1d24}
.ct-head .kicker::before,.ct-head .kicker::after{content:"";width:28px;height:1px;background:#d9c3c4}
.ct-head h2{font:600 clamp(28px,4vw,40px)/1.15 'Playfair Display',Georgia,serif;color:#1f1a1b;margin:10px 0 10px;letter-spacing:-.2px}
.ct-head p{margin:0;color:#6e6264;font-size:16px;line-height:1.6}
.ct-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.ct-card{position:relative;display:flex;flex-direction:column;gap:6px;padding:22px 20px 20px;background:#fff;border:1px solid #efe6e4;border-radius:18px;text-decoration:none;color:inherit;box-shadow:0 1px 2px rgba(60,30,32,.03);transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease;min-width:0}
.ct-card:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(60,30,32,.08);border-color:#e3d2d3}
.ct-ic{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:#f7eded;color:#8f1d24;margin-bottom:8px}
.ct-card.wa .ct-ic{background:#eaf6ee;color:#1f8a4c}
.ct-lbl{font:600 11.5px 'Jost',sans-serif;letter-spacing:1.6px;text-transform:uppercase;color:#9a8c8d}
.ct-val{font:500 17px/1.35 'Jost',sans-serif;color:#1f1a1b;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ct-val.sm{font-size:15px;white-space:normal;overflow-wrap:anywhere;text-overflow:clip}
.ct-sub{font-size:13.5px;color:#8a7d7e;line-height:1.45}
.ct-go{position:absolute;right:18px;top:24px;color:#cdb7b8;transition:color .2s,transform .2s}.ct-go svg{width:18px;height:18px}
.ct-card:hover .ct-go{color:#8f1d24;transform:translateX(3px)}
.ct-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:16px;margin-top:16px}
.ct-panel{background:#fff;border:1px solid #efe6e4;border-radius:18px;padding:26px 26px 24px;min-width:0}
.ct-panel h3{font:600 21px/1.25 'Playfair Display',Georgia,serif;color:#1f1a1b;margin:0 0 4px}
.ct-panel .ct-note{margin:0 0 18px;font-size:14.5px;color:#7a6e70;line-height:1.55}
.ct-addr{display:flex;gap:14px;align-items:flex-start;padding:16px 0;border-top:1px solid #f3ecea}
.ct-addr:first-of-type{border-top:0;padding-top:4px}
.ct-addr .ct-ic{flex:none;margin:0;width:40px;height:40px;border-radius:11px}
.ct-addr b{display:block;font:600 11.5px 'Jost',sans-serif;letter-spacing:1.6px;text-transform:uppercase;color:#9a8c8d;margin-bottom:3px}
.ct-addr div>span{display:block;font-size:15.5px;line-height:1.55;color:#2a2425}
.ct-addr small{display:block;margin-top:6px;font-size:12.5px;color:#9a8c8d;letter-spacing:.3px}
.ct-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.ct-btn{white-space:nowrap;display:inline-flex;align-items:center;gap:8px;padding:11px 20px;border-radius:999px;font:600 14.5px 'Jost',sans-serif;text-decoration:none;border:1px solid #8f1d24;color:#8f1d24;background:#fff;transition:background .2s,color .2s;cursor:pointer}
.ct-btn svg{width:17px;height:17px}
.ct-btn.fill{background:#8f1d24;color:#fff}.ct-btn.fill:hover{background:#761820}.ct-btn:not(.fill):hover{background:#f8eeee}
.ct-dept{margin-top:20px;padding-top:20px;border-top:1px solid #f3ecea}
.ct-dept label{display:block;font:600 11.5px 'Jost',sans-serif;letter-spacing:1.6px;text-transform:uppercase;color:#9a8c8d;margin-bottom:8px}
.ct-sel{position:relative}
.ct-sel select{width:100%;appearance:none;-webkit-appearance:none;border:1px solid #e6dada;border-radius:12px;background:#fdfbfb;padding:13px 42px 13px 14px;font:500 15px 'Jost',sans-serif;color:#2a2425;cursor:pointer;text-overflow:ellipsis}
.ct-sel select:focus{outline:2px solid #e9cfd1;border-color:#8f1d24}
.ct-sel::after{content:"";position:absolute;right:16px;top:50%;width:8px;height:8px;margin-top:-6px;border-right:1.6px solid #8f1d24;border-bottom:1.6px solid #8f1d24;transform:rotate(45deg);pointer-events:none}
.ct-out{display:flex;align-items:center;gap:10px;margin-top:10px;padding:10px 10px 10px 14px;background:#f9f3f3;border-radius:12px}
.ct-out[hidden]{display:none}
.ct-out a{flex:1;min-width:0;font-weight:500;font-size:14.5px;color:#8f1d24;text-decoration:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ct-out button{flex:none;display:inline-flex;align-items:center;gap:6px;border:0;background:#fff;color:#5d5153;border-radius:999px;padding:7px 12px;font:600 13px 'Jost',sans-serif;cursor:pointer;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.ct-out button svg{width:15px;height:15px}
.ct-map{position:relative;border-radius:18px;overflow:hidden;border:1px solid #efe6e4;min-height:420px;background:#f3eeec}
.ct-map iframe{position:absolute;inset:0;width:100%;height:100%;border:0;filter:saturate(.85)}
.ct-foot{margin-top:22px;text-align:center;font-size:14.5px}
.ct-foot a{color:#8f1d24;text-decoration:none;font-weight:500;display:inline-flex;align-items:center;gap:6px}
.ct-foot a svg{width:16px;height:16px}
@media(max-width:1020px){.ct-cards{grid-template-columns:repeat(2,minmax(0,1fr))}.ct-row{grid-template-columns:1fr}.ct-map{min-height:320px}}
@media(max-width:560px){
 .ct{padding:40px 0 48px}.ct-head{margin-bottom:26px}.ct-head p{font-size:15px}
 .ct-cards{grid-template-columns:1fr;gap:10px}
 .ct-card{flex-direction:row;align-items:center;gap:14px;padding:14px 16px;border-radius:16px}
 .ct-card .ct-ic{margin:0;flex:none;width:42px;height:42px}
 .ct-card>div{min-width:0;flex:1}
 .ct-val{font-size:16px}.ct-val.sm{font-size:14.5px}
 .ct-sub{display:none}
 .ct-go{position:static;flex:none}
 .ct-panel{padding:20px 18px}
 .ct-btn{flex:1;justify-content:center;padding:11px 12px;font-size:14px}
 .ct-map{min-height:260px}
}
"""

def section(E, PHONE, PHONE_RAW, WA, IG, MAPS, ADDR, GST, EMAILS, DEPT_LABELS):
    opts = ''.join(f'<option value="{EMAILS[k]}">{lbl}</option>' for k, lbl in DEPT_LABELS)
    card = lambda cls, href, ic, lbl, val, sub, ext=False, sm=False: (
        f'<a class="ct-card {cls}" href="{href}"' + (' target="_blank" rel="noopener"' if ext else '') + '>'
        f'<span class="ct-ic">{IC[ic]}</span><div><span class="ct-lbl">{lbl}</span>'
        f'<div class="ct-val{" sm" if sm else ""}">{val}</div><div class="ct-sub">{sub}</div></div>'
        f'<span class="ct-go">{IC["arrow"]}</span></a>')
    return f"""
<section class="ct"><div class="wrap">
<div class="ct-head"><span class="kicker">At your service 24/7</span><h2>Get in touch</h2>
<p>Speak to a travel expert by phone or WhatsApp, write to us, or visit our office.</p></div>
<div class="ct-cards">
{card("", "tel:"+PHONE_RAW, "phone", "Call us", PHONE, "Any time, all year round")}
{card("wa", WA, "wa", "WhatsApp", PHONE, "Quick replies from our team", True)}
{card("", "mailto:"+E, "mail", "Email", E.replace("@","@<wbr>"), "We reply within a few hours", sm=True)}
{card("", IG, "ig", "Instagram", "@therealtoursandtravels", "Offers, trips &amp; travel ideas", True, sm=True)}
</div>
<div class="ct-row">
<div class="ct-panel">
<h3>Visit our office</h3><p class="ct-note">Meet us in person to plan your holiday, visa or yatra.</p>
<div class="ct-addr"><span class="ct-ic">{IC["pin"]}</span><div><b>Address</b><span>{ADDR[0]},<br>{ADDR[1]},<br>{ADDR[2]}</span><small>GSTIN {GST}</small></div></div>
<div class="ct-addr"><span class="ct-ic">{IC["clock"]}</span><div><b>Availability</b><span>Open 24 hours, 7 days a week</span></div></div>
<div class="ct-btns"><a class="ct-btn fill" href="{MAPS}" target="_blank" rel="noopener">{IC["nav"]} Get directions</a><a class="ct-btn" href="tel:{PHONE_RAW}">{IC["phone"]} Call now</a></div>
<div class="ct-dept"><label for="deptsel">Email the right team</label>
<div class="ct-sel"><select id="deptsel"><option value="">Choose the reason for your email</option>{opts}</select></div>
<div class="ct-out" id="deptout" hidden><a id="deptmail" href="#"></a><button type="button" id="deptcopy">{IC["copy"]}<span>Copy</span></button></div></div>
<script>(function(){{const s=document.getElementById('deptsel'),o=document.getElementById('deptout'),a=document.getElementById('deptmail'),c=document.getElementById('deptcopy'),t=c.querySelector('span');s.addEventListener('change',()=>{{o.hidden=!s.value;a.textContent=s.value;a.href='mailto:'+s.value+'?subject='+encodeURIComponent(s.options[s.selectedIndex].text);t.textContent='Copy';}});c.addEventListener('click',()=>{{navigator.clipboard&&navigator.clipboard.writeText(s.value).then(()=>{{t.textContent='Copied';}});}});}})();</script>
</div>
<div class="ct-map"><iframe loading="lazy" title="Map to The Real Tours and Travels, Mulund West" src="https://www.google.com/maps?cid=6174258107225017089&amp;output=embed"></iframe></div>
</div>
<p class="ct-foot"><a href="../travel-agent-mulund-west-mumbai/">Areas we serve in Mumbai &amp; Thane {IC["arrow"]}</a></p>
</div></section>"""
