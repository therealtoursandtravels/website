/* Agent-branded (white-label) travel documents: e-tickets, hotel vouchers, holiday vouchers…
   window.rttAgentDoc(agent, doc, booking) opens a printable page carrying ONLY the agent's branding. */
(function (W) {
  var SB = 'https://byvytpxqqgjschknqpms.supabase.co';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (x) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[x]; }); }
  var TITLES = { ticket: 'E-Ticket', hotel: 'Hotel Voucher', holiday: 'Holiday Voucher', visa: 'Visa Document', cruise: 'Cruise Voucher', transfer: 'Transfer Voucher', insurance: 'Travel Insurance', other: 'Travel Document' };
  W.rttAgentLogoUrl = function (path) { return path ? SB + '/storage/v1/object/public/agent-logos/' + path.split('/').map(encodeURIComponent).join('/') : ''; };
  W.rttAgentHeader = function (a) {
    var logo = a.logo_path ? '<img src="' + W.rttAgentLogoUrl(a.logo_path) + '" alt="' + esc(a.company) + ' logo" style="max-width:110px;max-height:90px;object-fit:contain">' : '';
    var regs = [a.has_gst && a.gstin ? 'GSTIN ' + esc(a.gstin) : '', a.has_iata && a.iata ? 'IATA ' + esc(a.iata) : '', a.other_reg ? esc(a.other_reg) : ''].filter(Boolean).join(' · ');
    var contact = [a.phone ? esc(a.phone) : '', a.email ? esc(a.email) : '', a.website ? esc(a.website) : ''].filter(Boolean).join(' · ');
    return '<div class="ah">' + logo + '<div><b>' + esc(a.company) + '</b>' + (a.brand_tagline ? '<em>' + esc(a.brand_tagline) + '</em>' : '') +
      (a.address || a.city ? '<small>' + esc([a.address, a.city].filter(Boolean).join(', ')) + '</small>' : '') + (contact ? '<small>' + contact + '</small>' : '') + (regs ? '<small>' + regs + '</small>' : '') + '</div></div>';
  };
  W.rttAgentDoc = function (a, d, b) {
    var w = W.open('', '_blank'); if (!w) { alert('Please allow pop-ups to open the document.'); return; }
    var rows = String(d.details || '').split(/\n/).map(function (l) { return l.trim(); }).filter(Boolean).map(function (l) {
      var i = l.indexOf(':'); return i > 0 && i < 40 ? '<tr><td>' + esc(l.slice(0, i)) + '</td><td>' + esc(l.slice(i + 1).trim()) + '</td></tr>' : '<tr><td colspan="2">' + esc(l) + '</td></tr>';
    }).join('');
    var pax = String(d.passengers || '').split(/\n|,/).map(function (x) { return x.trim(); }).filter(Boolean);
    w.document.write('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + esc((TITLES[d.doc_type] || 'Document') + ' ' + (d.ref_no || '')) + ' – ' + esc(a.company) + '</title><style>' +
      'body{font:14.5px/1.5 Arial,Helvetica,sans-serif;color:#222;max-width:760px;margin:24px auto;padding:0 18px}' +
      '.ah{display:flex;gap:16px;align-items:center;border-bottom:2px solid #444;padding-bottom:12px}.ah b{font-size:21px;display:block}.ah em{display:block;color:#555;font-style:italic}.ah small{display:block;color:#555}' +
      'h1{font-size:20px;margin:18px 0 4px;letter-spacing:.04em;text-transform:uppercase}.meta{color:#555;margin:0 0 12px}' +
      'table{width:100%;border-collapse:collapse;margin:10px 0 16px}td{border:1px solid #ddd;padding:7px 10px;vertical-align:top}td:first-child{background:#f6f6f6;font-weight:bold;width:34%}td[colspan]{background:#fff;font-weight:normal}' +
      'h2{font-size:15px;margin:16px 0 6px}ol{margin:0;padding-left:20px}.f{color:#666;font-size:12px;border-top:1px solid #ddd;padding-top:10px;margin-top:20px}button{margin-top:14px;padding:9px 18px;font-size:14px;cursor:pointer}@media print{button{display:none}body{margin:0}}' +
      '</style></head><body>' + W.rttAgentHeader(a) +
      '<h1>' + esc(TITLES[d.doc_type] || 'Travel Document') + '</h1><p class="meta">' + esc(d.title) + (d.ref_no ? ' · Ref / PNR: <b>' + esc(d.ref_no) + '</b>' : '') + ' · Issued ' + new Date(d.created_at || Date.now()).toLocaleDateString('en-IN', { dateStyle: 'medium' }) + '</p>' +
      (pax.length ? '<h2>Traveller(s)</h2><ol>' + pax.map(function (p) { return '<li>' + esc(p) + '</li>'; }).join('') + '</ol>' : '') +
      (rows ? '<h2>Details</h2><table>' + rows + '</table>' : '') +
      '<p class="f">Issued by ' + esc(a.company) + (a.phone ? ' · ' + esc(a.phone) : '') + (a.email ? ' · ' + esc(a.email) : '') + '. Please carry this document and a valid photo ID while travelling.</p>' +
      '<button onclick="print()">Print / Save as PDF</button></body></html>');
    w.document.close();
  };
})(window);
