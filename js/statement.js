/* Printable statements, receipts and Excel (CSV) downloads for the customer account and the agent portal.
   rttDoc.open() must be called straight from a click; fill it later with w.fill({...}). */
(function (W) {
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (x) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[x]; }); }
  function inr(n) { n = Number(n || 0); return (n < 0 ? '-' : '') + '₹' + Math.abs(n).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function day(d) { return d ? new Date(String(d).length === 10 ? d + 'T00:00:00' : d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : ''; }
  var CSS = 'body{font:14px/1.5 Arial,Helvetica,sans-serif;color:#222;max-width:860px;margin:22px auto;padding:0 18px}.h{display:flex;gap:16px;align-items:center;border-bottom:2px solid #8d2f36;padding-bottom:12px}.h img{width:84px;height:84px}.h b{font-size:20px;display:block;color:#8d2f36}.h small{display:block;color:#555}h1{font-size:21px;margin:18px 0 6px}.to{color:#444;margin:0 0 14px}h2{font-size:15px;margin:20px 0 6px}.x{overflow-x:auto}table{width:100%;border-collapse:collapse}th,td{border:1px solid #ddd;padding:7px 9px;text-align:left;vertical-align:top}th{background:#f7efee}.n{text-align:right;white-space:nowrap}tfoot td{font-weight:bold;background:#fbf7f6}tr{break-inside:avoid}.f{color:#666;font-size:12px;border-top:1px solid #ddd;padding-top:10px;margin-top:22px}button{margin-top:14px;padding:11px 20px;font-size:15px;background:#8d2f36;color:#fff;border:0;border-radius:8px;cursor:pointer}@media print{button{display:none}body{margin:0;max-width:none}.x{overflow:visible}@page{margin:14mm}}';
  function table(s) {
    var num = s.num || [], cell = function (t, v, i) { return '<' + t + (num.indexOf(i) >= 0 ? ' class="n"' : '') + '>' + esc(v) + '</' + t + '>'; };
    return '<h2>' + esc(s.title) + '</h2>' + (s.rows.length || s.foot ? '<div class="x"><table><thead><tr>' + s.cols.map(function (c, i) { return cell('th', c, i); }).join('') + '</tr></thead><tbody>' + (s.rows.length ? s.rows.map(function (r) { return '<tr>' + r.map(function (v, i) { return cell('td', v, i); }).join('') + '</tr>'; }).join('') : '<tr><td colspan="' + s.cols.length + '">Nothing in this period.</td></tr>') + '</tbody>' + (s.foot ? '<tfoot>' + s.foot.map(function (r) { return '<tr>' + r.map(function (v, i) { return cell('td', v, i); }).join('') + '</tr>'; }).join('') + '</tfoot>' : '') + '</table></div>' : '<p>Nothing in this period.</p>');
  }
  // the logo is read in advance and placed inside the document, so it always prints
  var LOGO = W.location.origin + '/img/logo-permanent.png';
  fetch('/img/logo-permanent.png').then(function (r) { return r.ok ? r.blob() : Promise.reject(); }).then(function (b) { var f = new FileReader(); f.onload = function () { LOGO = f.result; }; f.readAsDataURL(b); }).catch(function () {});
  W.rttDoc = {
    esc: esc, inr: inr, day: day,
    open: function () {
      var w = W.open('', '_blank'); if (!w) return null;
      w.document.write('<p style="font:16px Arial;padding:30px">Preparing your document…</p>');
      return { close: function () { w.close(); }, fill: function (d) {
        w.document.open();
        w.document.write('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + esc(d.title) + ' - The Real Tours and Travels</title><style>' + CSS + '</style></head><body><div class="h"><img src="' + LOGO + '" alt=""><div><b>The Real Tours and Travels</b><small>204, B10, Rachana Building, Govardhan Nagar, LBS Marg, Mulund West, Mumbai 400080</small><small>+91 98431 21212 · enquiry@therealtoursandtravels.com · www.therealtoursandtravels.com</small><small>GSTIN 27AMUPK4723E1ZU</small></div></div><h1>' + esc(d.title) + '</h1><p class="to">' + d.lines.filter(Boolean).map(esc).join('<br>') + '</p>' + d.sections.map(table).join('') + '<p class="f">' + esc(d.note || '') + ' Printed on ' + esc(day(new Date())) + '.</p><button onclick="print()">Print / Save as PDF</button></body></html>');
        w.document.close();
      } };
    },
    csv: function (name, rows) {
      var q = function (v) { v = String(v == null ? '' : v); if (/^[=+@\t\r]/.test(v) || (/^-/.test(v) && isNaN(v))) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; };
      var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + rows.map(function (r) { return r.map(q).join(','); }).join('\r\n')], { type: 'text/csv' })); a.download = name; document.body.appendChild(a); a.click(); a.remove();
    },
    period: function (f, t) { return 'Period: ' + (f ? day(f) + ' to ' : 'all dates up to ') + (t ? day(t) : day(new Date())); },
    // is a time stamp inside the chosen dates, in the visitor's own time zone
    inside: function (at, f, t) { var d = new Date(at); return (!f || d >= new Date(f + 'T00:00:00')) && (!t || d <= new Date(t + 'T23:59:59.999')); }
  };
})(window);
