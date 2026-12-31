/* Agent portal tools, loaded only after an agent logs in: booking cards, client price and markup, ticket options,
   change / cancel / group requests, travel calendar, sales report, saved clients, settings, notices.
   Everything in agent_prefs is private to the agent: the office cannot read their markup or client prices. */
(function (W) {
  W.rttAgentTools = function (x) {
    var c = x.c, E = x.E, inr = x.inr, $ = function (s) { return document.querySelector(s); }, $$ = function (s) { return [].slice.call(document.querySelectorAll(s)); };
    var P = { markup: {}, ticket: { price: 'no', gst: true, agency: true, contact: '' }, low: 0, prices: {}, people: [], gst: [] }, RQ = [], ready = false, tab = 'all', mon = new Date();
    var SV = { flight: 'Flights', hotel: 'Hotels', holiday: 'Holidays', visa: 'Visa', cruise: 'Cruise', transfer: 'Transfers', other: 'Other' };
    var KIND = { cancel: 'Cancel booking', change: 'Change booking', refund: 'Refund question', group: 'Group fare', help: 'Help' };
    var ST = { new: 'Sent to our team', working: 'Being worked on', quoted: 'Reply received', done: 'Completed', declined: 'Not possible' };
    var num = function (v) { return Number(v || 0); }, ref = function (b) { return 'AB-' + b.id.slice(0, 6).toUpperCase(); }, cap = function (s) { s = String(s || ''); return s.charAt(0).toUpperCase() + s.slice(1); };
    var pad = function (n) { return (n < 10 ? '0' : '') + n; }, iso = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
    var A = x.A, BK = x.BK, docs = function (b) { return x.D()[b.id] || []; }, day = W.rttDoc.day;
    var note = function (el, t, bad) { el = typeof el === 'string' ? $(el) : el; el.className = 'pdmsg' + (bad ? ' err' : ' ok'); el.textContent = t; };
    var id = function () { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); };

    async function save(el, ok) {
      var r = await c.from('agent_prefs').upsert({ agent_id: A().user_id, data: P, updated_at: new Date().toISOString() });
      if (!r.error) rep(); if (el) note(el, r.error ? 'Could not save. Please check your internet and try again.' : ok || 'Saved.', r.error); return !r.error;
    }
    /* price the agent charges the client: his own figure first, otherwise our net rate plus his markup */
    function sell(b) {
      if (P.prices[b.id] != null) return num(P.prices[b.id]);
      if (!num(b.net_amount)) return 0;
      var m = P.markup[b.service]; if (!m || !num(m.v)) return num(b.net_amount);
      return Math.round(m.k === 'flat' ? num(b.net_amount) + num(m.v) : num(b.net_amount) * (1 + num(m.v) / 100));
    }
    function stage(b) {
      if (b.status === 'cancelled') return -1;
      var t = b.travel_date && b.travel_date < iso(new Date()), paid = b.status === 'confirmed' || b.status === 'completed';
      return b.status === 'completed' || (paid && t) ? 4 : paid ? (docs(b).length ? 3 : 2) : 1;
    }
    var past = function (b) { return stage(b) === 4; };
    var TAB = { all: function () { return true; }, pending: function (b) { return stage(b) === 1; }, upcoming: function (b) { return stage(b) > 1 && !past(b); }, done: past, cancelled: function (b) { return b.status === 'cancelled'; } };

    /* ---------- bookings ---------- */
    function match(b) {
      var q = $('#bh_q').value.trim().toLowerCase(); if (!q) return true;
      return [ref(b), b.client_name, b.details, SV[b.service], b.travel_date && day(b.travel_date)].concat(docs(b).map(function (d) { return [d.ref_no, d.passengers, d.title].join(' '); })).join(' ').toLowerCase().indexOf(q) >= 0;
    }
    function inDates(b) {
      var f = $('#bh_f').value, t = $('#bh_t').value; if (!f && !t) return true;
      if ($('#bh_d').value === 'travel') return !!b.travel_date && (!f || b.travel_date >= f) && (!t || b.travel_date <= t);
      return W.rttDoc.inside(b.created_at, f, t);
    }
    function list() { return BK().filter(function (b) { return inDates(b) && match(b) && TAB[tab](b); }); }
    function steps(b) {
      var s = stage(b); if (s < 0) return '<p class="at-x">Cancelled' + (b.refund_amount != null ? ' · refund ' + inr(b.refund_amount) : '') + '</p>';
      return '<ol class="at-st">' + ['Request received', 'Confirmed', 'Ticket ready', 'Travelled'].map(function (n, i) { return '<li class="' + (i < s ? 'on' : '') + '">' + n + '</li>'; }).join('') + '</ol>';
    }
    function draw() {
      var all = BK().filter(function (b) { return inDates(b) && match(b); });
      $$('#bh_s button').forEach(function (b) { var n = all.filter(TAB[b.dataset.k]).length; b.classList.toggle('on', b.dataset.k === tab); b.querySelector('i').textContent = n; });
      var L = list();
      if (tab === 'upcoming') L.sort(function (a, b) { return String(a.travel_date || '9').localeCompare(String(b.travel_date || '9')); });
      $('#ag_bk').innerHTML = L.length ? L.slice(0, 200).map(card).join('') : '<p class="meta">' + (BK().length ? 'No booking matches. Clear the search or dates to see all.' : 'No bookings yet. Send your first request from New booking.') + '</p>';
    }
    function card(b) {
      var net = num(b.net_amount), s = sell(b), dd = docs(b), live = b.status !== 'cancelled', open = RQ.filter(function (r) { return r.booking_id === b.id && (r.status === 'new' || r.status === 'working'); });
      return '<article class="at-c" data-b="' + b.id + '"><header><div><b>' + E(b.client_name || SV[b.service]) + '</b><small>' + ref(b) + ' · ' + E(SV[b.service]) + (b.pax ? ' · ' + b.pax + ' travellers' : '') + '</small></div><div class="at-r"><b>' + (b.travel_date ? day(b.travel_date) : 'Date not set') + '</b><small>Booked ' + day(b.created_at) + '</small></div></header>' +
        '<p class="at-d">' + E(b.details).slice(0, 260) + '</p>' + steps(b) +
        (net && live ? '<dl class="at-m"><div><dt>Your cost</dt><dd>' + inr(net) + '</dd></div><div><dt>Client pays</dt><dd>' + inr(s) + (live ? ' <button type="button" data-do="price">Change</button>' : '') + '</dd></div><div><dt>Your profit</dt><dd class="' + (s < net ? 'neg' : 'pos') + '">' + inr(s - net) + (num(b.commission_amount) ? '<small> + ' + inr(b.commission_amount) + ' commission</small>' : '') + '</dd></div></dl>' : '') +
        (open.length ? '<p class="at-o">' + open.map(function (r) { return KIND[r.kind] + ': ' + ST[r.status]; }).join(' · ') + '</p>' : '') +
        '<div class="at-b">' + dd.map(function (d) { return '<button type="button" class="btn gold" data-do="doc" data-d="' + d.id + '">' + E(d.title).slice(0, 34) + '</button>'; }).join('') +
        (net && live ? '<button type="button" class="btn outline" data-do="bill">Client bill</button><button type="button" class="btn outline" data-do="cost">Our bill to you</button>' : '') +
        (b.refund_amount != null ? '<button type="button" class="btn outline" data-do="refund">Refund note</button>' : '') +
        (live && !past(b) ? '<button type="button" class="btn outline" data-do="req">Change or cancel</button>' : '<button type="button" class="btn outline" data-do="req">Ask us</button>') + '</div><div class="at-e" hidden></div></article>';
    }
    function panel(card, html) { var p = card.querySelector('.at-e'); $$('.at-e').forEach(function (e) { if (e !== p) { e.hidden = true; e.innerHTML = ''; } }); p.innerHTML = html; p.hidden = false; p.scrollIntoView({ block: 'nearest' }); return p; }
    var sel = function (v, cur, t) { return '<option value="' + v + '"' + (v === cur ? ' selected' : '') + '>' + t + '</option>'; };

    $('#ag_bk').addEventListener('click', function (e) {
      var t = e.target.closest('[data-do]'); if (!t) return;
      var cd = t.closest('[data-b]'), b = BK().find(function (y) { return y.id === cd.dataset.b; }), k = t.dataset.do, p;
      if (k === 'close') { p = cd.querySelector('.at-e'); p.hidden = true; p.innerHTML = ''; return; }
      if (k === 'price') {
        p = panel(cd, '<form class="ag-form"><label>What does your client pay? (₹)<input name="v" type="number" min="0" step="1" inputmode="numeric" value="' + sell(b) + '"></label><p class="meta">Only you can see this. Leave it empty to use your markup from Settings.</p><div class="at-b"><button class="btn gold">Save price</button><button type="button" class="btn outline" data-do="close">Close</button></div><p class="pdmsg"></p></form>');
        p.querySelector('form').onsubmit = async function (ev) { ev.preventDefault(); var v = this.v.value; if (v === '') delete P.prices[b.id]; else P.prices[b.id] = Math.max(0, num(v)); if (await save(this.querySelector('.pdmsg'))) draw(); };
        p.querySelector('input').select(); return;
      }
      if (k === 'doc') return docPanel(cd, b, docs(b).find(function (d) { return d.id === t.dataset.d; }));
      if (k === 'bill') return bill(b, cd);
      if (k === 'cost' || k === 'refund') return ours(b, k === 'refund');
      if (k === 'req') return askPanel(cd, b);
    });

    function docText(b, d, o) {
      return [(o.agency ? A().company + '\n' : '') + d.title, d.ref_no ? 'PNR / Ref: ' + d.ref_no : '', d.passengers ? 'Travellers: ' + String(d.passengers).replace(/\s*\n\s*/g, ', ') : '', d.details || '', o.price !== 'no' ? 'Total: ' + inr(sell(b)) : '', 'Please carry a valid photo ID.', o.contact ? 'Contact: ' + o.contact : ''].filter(Boolean).join('\n\n');
    }
    function docPanel(cd, b, d) {
      var t = P.ticket, p = panel(cd, '<form class="ag-form"><b>' + E(d.title) + '</b><fieldset class="at-op"><legend>Show on the ticket</legend><label><input type="checkbox" name="price"' + (t.price !== 'no' ? ' checked' : '') + (num(b.net_amount) ? '' : ' disabled') + '> Price for client (' + inr(sell(b)) + ')</label><label><input type="checkbox" name="agency"' + (t.agency !== false ? ' checked' : '') + '> Your agency name and logo</label><label><input type="checkbox" name="gst"' + (t.gst !== false ? ' checked' : '') + '> Your GST and registration numbers</label></fieldset><label>Contact number on the ticket<input name="contact" maxlength="30" value="' + E(t.contact || A().phone || '') + '"></label><div class="at-b"><button class="btn gold">Open and print</button><button type="button" class="btn outline" data-s="wa">Send on WhatsApp</button><button type="button" class="btn outline" data-s="em">Send by email</button><button type="button" class="btn outline" data-do="close">Close</button></div><p class="meta">WhatsApp and email send the ticket details as text. To send the PDF, open it, choose Save as PDF and attach it.</p></form>');
      var f = p.querySelector('form'), o = function () { return { price: f.price.checked ? inr(sell(b)) : 'no', agency: f.agency.checked, gst: f.gst.checked, contact: f.contact.value.trim() }; };
      f.onsubmit = function (e) { e.preventDefault(); W.rttAgentDoc(A(), d, b, o()); };
      p.querySelector('[data-s=wa]').onclick = function () { W.open('https://wa.me/?text=' + encodeURIComponent(docText(b, d, o())), '_blank', 'noopener'); };
      p.querySelector('[data-s=em]').onclick = function () { location.href = 'mailto:?subject=' + encodeURIComponent(d.title + (d.ref_no ? ' - ' + d.ref_no : '')) + '&body=' + encodeURIComponent(docText(b, d, o())); };
    }
    function bill(b, cd) {
      var g = P.gst, p = panel(cd, '<form class="ag-form"><b>Bill for your client</b><div class="ag-row"><label>Bill to<input name="to" maxlength="120" value="' + E(b.client_name || '') + '"></label><label>Client GST (optional)<input name="gst" maxlength="15" list="at_gl"><datalist id="at_gl">' + g.map(function (y) { return '<option value="' + E(y.no) + '">' + E(y.name) + '</option>'; }).join('') + '</datalist></label></div><label>Amount received from client (₹)<input name="got" type="number" min="0" step="1" value="' + sell(b) + '"></label><div class="at-b"><button class="btn gold">Open and print</button><button type="button" class="btn outline" data-do="close">Close</button></div></form>');
      p.querySelector('form').onsubmit = function (e) {
        e.preventDefault(); var tot = sell(b), got = num(this.got.value), gs = this.gst.value.trim().toUpperCase(), nm = g.find(function (y) { return y.no === gs; });
        W.rttAgentPage(A(), 'Booking bill', '<p class="meta">' + ref(b) + ' · ' + day(iso(new Date())) + '</p><h2>Bill to</h2><p>' + E(this.to.value || 'Client') + (gs ? '<br>' + (nm ? E(nm.name) + ' · ' : '') + 'GSTIN ' + E(gs) : '') + '</p><h2>Booking</h2><table><tr><td>Service</td><td>' + E(SV[b.service]) + '</td></tr><tr><td>Details</td><td>' + E(b.details) + '</td></tr>' + (b.travel_date ? '<tr><td>Travel date</td><td>' + day(b.travel_date) + '</td></tr>' : '') + (b.pax ? '<tr><td>Travellers</td><td>' + b.pax + '</td></tr>' : '') + '<tr><td>Total</td><td><b>' + inr(tot) + '</b></td></tr><tr><td>Received</td><td>' + inr(got) + '</td></tr><tr><td>Balance</td><td><b>' + inr(Math.max(0, tot - got)) + '</b></td></tr></table><p class="f">This is a booking bill, not a GST tax invoice.</p>');
      };
    }
    function ours(b, refund) {
      var w = W.rttDoc.open(); if (!w) return note('#bh_m', 'Please allow pop-ups for this website, then try again.', 1); var i = W.rttDoc.inr, a = A();
      var rows = refund ? [['Booking amount', i(b.net_amount)], ['Kept as cancellation charges', i(num(b.net_amount) - num(b.refund_amount))]] : [[SV[b.service] + ': ' + String(b.details || '').slice(0, 300), i(b.net_amount)]];
      w.fill({ title: refund ? 'Refund note' : 'Booking bill', lines: [a.company + ' (' + a.agent_code + ')', a.has_gst && a.gstin ? 'GSTIN ' + a.gstin : '', a.phone, 'Booking ' + ref(b) + (b.travel_date ? ' · travel ' + day(b.travel_date) : ''), refund ? 'Cancelled on ' + day(b.cancelled_at || b.updated_at) : 'Booked on ' + day(b.created_at)].filter(Boolean), sections: [{ title: refund ? 'Refund to your balance' : 'Amount', num: [1], cols: ['Details', 'Amount'], rows: rows, foot: refund ? [['Refunded', i(b.refund_amount)]] : [['Paid from wallet', i(b.paid_cash)], ['Paid from commission', i(b.paid_commission)], ['Total', i(b.net_amount)]] }], note: 'This is a booking record, not a GST tax invoice.' });
    }

    /* ---------- requests ---------- */
    async function send(row, el) {
      row.agent_id = A().user_id; var r = await c.from('agent_requests').insert(row).select('*').single();
      if (r.error) { note(el, /too many/i.test(r.error.message) ? 'You already have 20 open requests. Please wait for our reply or call 9843121212.' : 'Could not send. Please try again or call 9843121212.', 1); return false; }
      x.mail('Agent request: ' + KIND[row.kind] + ' – ' + A().company, 'Agent: ' + A().company + ' (' + A().agent_code + ', ' + A().phone + ')\nRequest: ' + KIND[row.kind] + (row.booking_ref ? '\nBooking: ' + row.booking_ref : '') + '\n' + row.details + '\n\nReply in Admin > Agents > Agent requests.');
      await reqs(); return true;
    }
    function askPanel(cd, b) {
      var live = b.status !== 'cancelled', p = panel(cd, '<form class="ag-form"><label>What do you need?<select name="kind">' + (live ? sel('change', '', 'Change the booking') + sel('cancel', '', 'Cancel the booking') : '') + sel('refund', '', 'Ask about a refund') + sel('help', '', 'Something else') + '</select></label><label>Details<textarea name="details" rows="3" maxlength="1500" required placeholder="For example: new date, names, or which traveller to cancel"></textarea></label><p class="meta">We first tell you the charges and refund. Nothing changes until you agree.</p><div class="at-b"><button class="btn gold">Send request</button><button type="button" class="btn outline" data-do="close">Close</button></div><p class="pdmsg"></p></form>');
      p.querySelector('form').onsubmit = async function (e) { e.preventDefault(); var d = this.details.value.trim(), m = this.querySelector('.pdmsg'), bt = this.querySelector('.gold'); if (d.length < 3) return note(m, 'Please write a few details.', 1); bt.disabled = true; if (await send({ kind: this.kind.value, booking_id: b.id, booking_ref: ref(b), details: d }, m)) { draw(); note('#bh_m', 'Request sent for ' + ref(b) + '. Follow it in the Requests tab.'); } else bt.disabled = false; };
    }
    async function reqs() {
      var r = await c.from('agent_requests').select('*').order('created_at', { ascending: false }).limit(200); RQ = r.data || [];
      $('#rq_l').innerHTML = RQ.length ? RQ.map(function (q) { return '<article class="at-c"><header><div><b>' + KIND[q.kind] + '</b><small>' + (q.booking_ref ? E(q.booking_ref) + ' · ' : '') + day(q.created_at) + '</small></div><span class="at-s ' + q.status + '">' + ST[q.status] + '</span></header><p class="at-d">' + E(q.details) + '</p>' + (q.reply ? '<p class="at-o"><b>Our reply:</b> ' + E(q.reply) + '</p>' : '') + '</article>'; }).join('') : '<p class="meta">No requests yet.</p>';
      var n = RQ.filter(function (q) { return q.status === 'quoted'; }).length; $('.ag-tabs [data-t=req]').innerHTML = 'Group fare (10 or more)' + (n ? ' <i class="at-n">' + n + '</i>' : '');
    }
    $('#rq_f').onsubmit = async function (e) {
      e.preventDefault(); var f = this, m = f.querySelector('.pdmsg'), g = f.kind.value === 'group', v = function (k) { return f[k].value.trim(); };
      if (g && (!v('from') || !v('to') || !v('date'))) return note(m, 'Please fill from, to and travel date.', 1);
      if (g && num(v('pax')) < 10) return note(m, 'A group fare needs 10 or more travellers. For fewer, use Flights.', 1);
      if (!g && v('details').length < 3) return note(m, 'Please write a few details.', 1);
      var d = g ? [v('from') + ' to ' + v('to'), 'Date: ' + day(v('date')) + (v('back') ? ', return ' + day(v('back')) : ''), num(v('pax')) + ' travellers', v('air') ? 'Airline: ' + v('air') : '', num(v('fare')) ? 'Expected fare per person: ' + inr(v('fare')) : '', 'Flexible: ' + (['fd', 'ft', 'fa'].filter(function (k) { return f[k].checked; }).map(function (k) { return { fd: 'date', ft: 'time', fa: 'airline' }[k]; }).join(', ') || 'no'), v('details')].filter(Boolean).join('\n') : v('details');
      var b = f.querySelector('.gold'); b.disabled = true; if (await send({ kind: f.kind.value, details: d }, m)) { f.reset(); f.kind.onchange(); note(m, 'Sent. You will see our reply here.'); } b.disabled = false;
    };
    $('#rq_f').kind.onchange = function () { $('#rq_g').hidden = $('#rq_f').kind.value !== 'group'; }; $('#rq_f').kind.onchange();

    /* ---------- calendar and reports ---------- */
    function cal() {
      var y = mon.getFullYear(), m = mon.getMonth(), first = (new Date(y, m, 1).getDay() + 6) % 7, n = new Date(y, m + 1, 0).getDate(), T = iso(new Date()), by = {}, h = '';
      BK().forEach(function (b) { if (b.travel_date && b.status !== 'cancelled') (by[b.travel_date] = by[b.travel_date] || []).push(b); });
      $('#cl_t').textContent = mon.toLocaleDateString('en-IN', { month: 'long', year: 'numeric' });
      ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].forEach(function (d) { h += '<b>' + d + '</b>'; }); for (var i = 0; i < first; i++) h += '<span></span>';
      for (i = 1; i <= n; i++) { var k = y + '-' + pad(m + 1) + '-' + pad(i), L = by[k] || []; h += '<button type="button" data-k="' + k + '" class="' + (k === T ? 'now' : '') + (L.length ? ' has' : '') + '"' + (L.length ? ' aria-label="' + i + ', ' + L.length + ' travelling"' : ' disabled') + '>' + i + (L.length ? '<i>' + L.length + '</i>' : '') + '</button>'; }
      $('#cl_g').innerHTML = h;
      var show = function (L) { $('#cl_l').innerHTML = L.length ? L.map(function (b) { return '<li><b>' + E(b.client_name || SV[b.service]) + '</b> ' + day(b.travel_date) + ' · ' + E(SV[b.service]) + ' · ' + ref(b) + '</li>'; }).join('') : '<li class="meta">No one is travelling this month.</li>'; };
      show(Object.keys(by).sort().filter(function (k) { return k.slice(0, 7) === y + '-' + pad(m + 1); }).reduce(function (a, k) { return a.concat(by[k]); }, []));
      $$('#cl_g .has').forEach(function (q) { q.onclick = function () { $$('#cl_g .on').forEach(function (z) { z.classList.remove('on'); }); q.classList.add('on'); show(by[q.dataset.k]); }; });
    }
    $('#cl_p').onclick = function () { mon = new Date(mon.getFullYear(), mon.getMonth() - 1, 1); cal(); }; $('#cl_n').onclick = function () { mon = new Date(mon.getFullYear(), mon.getMonth() + 1, 1); cal(); };
    function sales() {
      var f = $('#sr_f').value, t = $('#sr_t').value, g = $('#sr_g').value, M = {};
      BK().filter(function (b) { return num(b.net_amount) && b.status !== 'cancelled' && W.rttDoc.inside(b.created_at, f, t); }).forEach(function (b) {
        var d = new Date(b.created_at), k = g === 'service' ? SV[b.service] : g === 'client' ? b.client_name || 'No name' : g === 'day' ? iso(d) : iso(d).slice(0, 7), r = M[k] = M[k] || [0, 0, 0, 0];
        r[0]++; r[1] += num(b.net_amount); r[2] += sell(b); r[3] += num(b.commission_amount);
      });
      var K = Object.keys(M).sort(g === 'service' || g === 'client' ? function (a, b) { return M[b][2] - M[a][2]; } : function (a, b) { return b.localeCompare(a); });
      return K.map(function (k) { var r = M[k]; return [g === 'day' ? day(k) : g === 'month' ? new Date(k + '-01T00:00:00').toLocaleDateString('en-IN', { month: 'long', year: 'numeric' }) : k, r[0], r[1], r[2], r[2] - r[1], r[3]]; });
    }
    var tot = function (R) { return ['Total'].concat([1, 2, 3, 4, 5].map(function (i) { return R.reduce(function (a, r) { return a + r[i]; }, 0); })); }, HD = ['', 'Bookings', 'Your cost', 'Client paid', 'Profit', 'Commission'];
    function rep() {
      var R = sales(), T = tot(R), cell = function (r, t) { return '<tr>' + r.map(function (v, i) { return '<' + t + '>' + (i > 1 ? inr(v) : E(v)) + '</' + t + '>'; }).join('') + '</tr>'; };
      $('#sr_k').innerHTML = [['Bookings', T[1]], ['Sales', inr(T[3])], ['Profit', inr(T[4])], ['Commission', inr(T[5])]].map(function (q) { return '<div><b>' + q[1] + '</b><span>' + q[0] + '</span></div>'; }).join('');
      $('#sr_b').innerHTML = R.length ? '<thead><tr>' + HD.map(function (h) { return '<th>' + h + '</th>'; }).join('') + '</tr></thead><tbody>' + R.map(function (r) { return cell(r, 'td'); }).join('') + '</tbody><tfoot>' + cell(T, 'th') + '</tfoot>' : '<tbody><tr><td class="meta">No confirmed bookings in these dates.</td></tr></tbody>';
    }
    ['f', 't', 'g'].forEach(function (k) { $('#sr_' + k).onchange = rep; });
    $('#sr_x').onclick = function () { var R = sales(); if (!R.length) return note('#sr_m', 'Nothing in these dates to download.', 1); W.rttDoc.csv('My sales report.csv', [[$('#sr_g').selectedOptions[0].textContent].concat(HD.slice(1))].concat(R, [tot(R)])); note('#sr_m', 'Downloaded.'); };

    /* ---------- saved clients ---------- */
    function ppl() {
      $('#pp_l').innerHTML = P.people.length ? P.people.map(function (q) { return '<li><span><b>' + E(q.name) + '</b><small>' + [q.dob ? 'Born ' + day(q.dob) : '', q.phone, q.note].filter(Boolean).map(E).join(' · ') + '</small></span><button type="button" data-u="' + q.id + '">Book</button><button type="button" data-r="people:' + q.id + '" aria-label="Remove ' + E(q.name) + '">Remove</button></li>'; }).join('') : '<li class="meta">No saved travellers yet.</li>';
      $('#gs_l').innerHTML = P.gst.length ? P.gst.map(function (q) { return '<li><span><b>' + E(q.name) + '</b><small>' + E(q.no) + '</small></span><button type="button" data-r="gst:' + q.id + '" aria-label="Remove ' + E(q.name) + '">Remove</button></li>'; }).join('') : '<li class="meta">No saved GST numbers yet.</li>';
      $('#at_names').innerHTML = P.people.map(function (q) { return '<option value="' + E(q.name) + '">'; }).join('');
    }
    $('.ag-pane[data-p=cli]').addEventListener('click', async function (e) {
      var r = e.target.closest('[data-r]'), u = e.target.closest('[data-u]');
      if (u) { var q = P.people.find(function (y) { return y.id === u.dataset.u; }); $('#ag_book').client_name.value = q.name; $('.ag-tabs [data-t=book]').click(); return; }
      if (!r) return; if (!r.dataset.ok) { r.dataset.ok = 1; r.textContent = 'Press again'; return; }
      var k = r.dataset.r.split(':'), old = P[k[0]]; P[k[0]] = old.filter(function (y) { return y.id !== k[1]; }); if (!await save('#pp_m', 'Removed.')) P[k[0]] = old; ppl();
    });
    $('#pp_f').onsubmit = async function (e) { e.preventDefault(); var n = this.nm.value.trim(); if (n.length < 2) return note('#pp_m', 'Please enter the name.', 1); if (P.people.length >= 500) return note('#pp_m', 'You can save up to 500 travellers.', 1); P.people.push({ id: id(), name: n, dob: this.dob.value, phone: this.ph.value.trim(), note: this.nt.value.trim() }); P.people.sort(function (a, b) { return a.name.localeCompare(b.name); }); if (await save('#pp_m', 'Traveller saved.')) { this.reset(); ppl(); } };
    $('#gs_f').onsubmit = async function (e) { e.preventDefault(); var n = this.nm.value.trim(), g = this.no.value.trim().toUpperCase(); if (n.length < 2 || !/^[0-9]{2}[A-Z0-9]{13}$/.test(g)) return note('#gs_m', 'Enter the company name and the 15-character GST number.', 1); P.gst = P.gst.filter(function (y) { return y.no !== g; }); P.gst.push({ id: id(), name: n, no: g }); if (await save('#gs_m', 'GST number saved.')) { this.reset(); ppl(); } };

    /* ---------- settings ---------- */
    function sets() {
      $('#mk_l').innerHTML = Object.keys(SV).map(function (k) { var m = P.markup[k] || { k: 'pct', v: '' }; return '<label>' + SV[k] + '<span><input type="number" min="0" step="0.5" inputmode="decimal" name="v_' + k + '" value="' + E(m.v || '') + '" placeholder="0"><select name="k_' + k + '" aria-label="' + SV[k] + ' markup type">' + sel('pct', m.k, '%') + sel('flat', m.k, '₹ per booking') + '</select></span></label>'; }).join('');
      var f = $('#st_f'), t = P.ticket; f.price.checked = t.price !== 'no'; f.agency.checked = t.agency !== false; f.gst.checked = t.gst !== false; f.contact.value = t.contact || ''; f.low.value = P.low || '';
    }
    $('#mk_f').onsubmit = async function (e) { e.preventDefault(); var f = this, bad = ''; Object.keys(SV).forEach(function (k) { var v = num(f['v_' + k].value), t = f['k_' + k].value; if (v < 0 || (t === 'pct' && v > 100)) bad = SV[k]; else P.markup[k] = { k: t, v: v }; }); if (bad) return note('#mk_m', bad + ': enter a markup between 0 and 100%.', 1); if (await save('#mk_m', 'Markup saved. It is added to our net rate on every booking.')) draw(); };
    $('#st_f').onsubmit = async function (e) { e.preventDefault(); P.ticket = { price: this.price.checked ? 'yes' : 'no', agency: this.agency.checked, gst: this.gst.checked, contact: this.contact.value.trim() }; P.low = Math.max(0, num(this.low.value)); if (await save('#st_m', 'Settings saved.')) low(); };
    function low() { var w = x.W(), on = w && P.low > 0 && num(w.cash) < P.low; $('#at_low').hidden = !on; if (on) $('#at_low').firstElementChild.textContent = 'Your wallet has ' + inr(w.cash) + ', below your limit of ' + inr(P.low) + '.'; }
    $('#at_low').querySelector('button').onclick = function () { $('.ag-tabs [data-t=rech]').click(); };

    async function notices() {
      var r = await c.from('agent_notices').select('*').order('created_at', { ascending: false }).limit(5), T = iso(new Date()), L = (r.data || []).filter(function (n) { return !n.until || n.until >= T; });
      $('#at_not').hidden = !L.length; $('#at_not').innerHTML = L.map(function (n) { return '<p><b>' + E(n.title) + '</b> ' + E(n.body || '') + ' <small>' + day(n.created_at) + '</small></p>'; }).join('');
    }
    var t0; $('#bh_q').oninput = function () { clearTimeout(t0); t0 = setTimeout(draw, 150); }; ['#bh_f', '#bh_t', '#bh_d'].forEach(function (s) { $(s).onchange = draw; });
    $$('#bh_s button').forEach(function (b) { b.onclick = function () { tab = b.dataset.k; draw(); }; });

    return { list: list, sell: sell, stage: function (b) { return ['Cancelled', 'Request received', 'Confirmed', 'Ticket ready', 'Travelled'][stage(b) < 0 ? 0 : stage(b)]; },
      refresh: async function () {
        if (!ready) { var r = await c.from('agent_prefs').select('data').eq('agent_id', A().user_id).maybeSingle(); if (r.error) { $('#at_err').hidden = false; } else if (r.data && r.data.data) for (var k in P) if (r.data.data[k] != null) P[k] = r.data.data[k]; ready = !r.error; }
        draw(); cal(); rep(); ppl(); sets(); low(); await Promise.all([reqs(), notices()]); draw();
      } };
  };
})(window);
