/* The Real Tours and Travels – secure online payment.
   The amount is worked out by our server (Supabase function `payments`) from the booking itself and the
   published price list. The Razorpay window opens with that exact amount – the customer cannot type or change it. */
(function(){
  var W = window;
  var SB = 'https://byvytpxqqgjschknqpms.supabase.co';
  var KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJ5dnl0cHhxcWdqc2Noa25xcG1zIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTQ5MzM0NDMsImV4cCI6MjExMDUwOTQ0M30.AyJHMAk3jHQM7GahMLLxxWYT0-mr5SUnzrhAm0J2ZGA';
  var WA = 'https://wa.me/919843121212?text=';
  function inr(n){ return '₹' + Math.round(+n || 0).toLocaleString('en-IN'); }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(x){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[x]; }); }

  function call(body){
    return fetch(SB + '/functions/v1/payments', {
      method: 'POST',
      headers: { apikey: KEY, Authorization: 'Bearer ' + (W.RTT_TOKEN || KEY), 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    }).then(function(r){
      return r.json().catch(function(){ return {}; }).then(function(j){
        if (!r.ok || j.error) throw new Error(j.error || 'The payment could not be started. Please try again.');
        return j;
      });
    }, function(){ throw new Error('No internet connection. Please check your connection and try again.'); });
  }
  W.rttPayCall = call;

  var loading = null;
  function loadCheckout(){
    if (W.Razorpay) return Promise.resolve();
    return loading || (loading = new Promise(function(ok, no){
      var s = document.createElement('script');
      s.src = 'https://checkout.razorpay.com/v1/checkout.js';
      s.onload = ok;
      s.onerror = function(){ loading = null; no(new Error('The payment window could not load. Please check your internet and try again.')); };
      document.head.appendChild(s);
    }));
  }

  function notify(v){
    try {
      fetch('https://formsubmit.co/ajax/enquiry@therealtoursandtravels.com', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ _subject: '💳 Payment received ' + inr(v.amount) + ' – ' + v.ref, message: (v.description || '') + '\nAmount: ' + inr(v.amount) + '\nReference: ' + v.ref + '\nRazorpay payment ID: ' + v.payment_id, _template: 'table', _captcha: 'false', source: location.href }) }).catch(function(){});
    } catch (_) {}
  }

  /* opts: { btn, msg, kind: 'visa'|'passport'|'car', ref, option, booklet, extra: {gstin, company, state}, done(v) } */
  W.rttPay = function(opts){
    var btn = opts.btn, msg = opts.msg, label = btn.innerHTML;
    if (btn.disabled) return;
    btn.disabled = true; btn.innerHTML = 'Opening secure payment…';
    msg.className = 'pdmsg'; msg.textContent = '';
    var d = W.rttDisc || {};
    var body = { action: 'create', kind: opts.kind, ref: opts.ref, option: opts.option, booklet: opts.booklet,
                 coupon: d.coupon ? d.coupon.code : null, use_points: !!d.points };
    if (opts.extra) for (var k in opts.extra) body[k] = opts.extra[k];
    function reset(){ btn.disabled = false; btn.innerHTML = label; }
    function fail(e){
      reset(); msg.className = 'pdmsg err';
      msg.innerHTML = esc(e.message) + ' <a href="' + WA + encodeURIComponent('Hi The Real Tours and Travels, I need help paying for reference ' + opts.ref + '.') + '" target="_blank" rel="noopener">WhatsApp us</a>';
    }
    Promise.all([call(body), loadCheckout()]).then(function(r){
      var o = r[0], paid = false;
      var rz = new W.Razorpay({
        key: o.key, order_id: o.order_id, amount: o.amount, currency: o.currency || 'INR',
        name: 'The Real Tours and Travels', description: String(o.description || '').slice(0, 250),
        image: location.origin + '/img/icon-192.png', prefill: o.prefill || {}, notes: { ref: o.ref },
        theme: { color: '#9b3a3f' }, retry: { enabled: true },
        modal: { confirm_close: true, ondismiss: function(){ if (paid) return; reset(); msg.className = 'pdmsg'; msg.textContent = 'Payment window closed – nothing was charged. Tap the button when you are ready.'; } },
        handler: function(res){
          paid = true; btn.innerHTML = 'Confirming your payment…';
          call({ action: 'verify', order_id: res.razorpay_order_id, payment_id: res.razorpay_payment_id, signature: res.razorpay_signature })
            .then(function(v){ notify(v); if (W.rttDisc) { W.rttDisc.points = 0; W.rttDisc.coupon = null; } btn.hidden = true; msg.textContent = ''; opts.done && opts.done(v, o); })
            .catch(function(e){ fail(new Error(e.message + ' (Payment ID ' + res.razorpay_payment_id + ' – please share it with us.)')); });
        }
      });
      rz.on('payment.failed', function(f){
        msg.className = 'pdmsg err';
        msg.textContent = 'That payment did not go through' + (f && f.error && f.error.description ? ' (' + f.error.description + ')' : '') + '. You can try again with another method.';
      });
      btn.innerHTML = 'Complete the payment in the window…';
      rz.open();
    }).catch(fail);
  };

  W.rttPaidHtml = function(v, after){
    return '<div class="paidok" role="status"><b>✅ Payment received – ' + inr(v.amount) + '</b><br>Reference <b>' + esc(v.ref) + '</b> · Payment ID ' + esc(v.payment_id) +
      '<br>' + (after || 'Our team will contact you shortly.') + ' <a href="' + WA + encodeURIComponent('Hi The Real Tours and Travels, I have paid ' + inr(v.amount) + ' online for reference ' + v.ref + ' (payment ID ' + v.payment_id + ').') + '" target="_blank" rel="noopener">WhatsApp us</a> for any help.</div>';
  };
})();
