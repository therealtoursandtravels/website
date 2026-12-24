/* The Real Tours and Travels – coupons & reward points in the payment box (visa / passport pages) */
(function(){
  var W = window;
  function inr(n){ return '₹' + Math.round(n).toLocaleString('en-IN'); }
  function $(id){ return document.getElementById(id); }
  W.rttDisc = { coupon: null, points: 0, ref: null, service: null };

  W.rttApplyDisc = function(){
    var a = $('pt_amt'); if (!a) return;
    var base = +a.dataset.base || 0, d = W.rttDisc, off = 0, lines = [];
    if (d.coupon) { d.coupon.discount = Math.min(d.coupon.discount, base); off += d.coupon.discount; lines.push('Coupon ' + d.coupon.code + ' −' + inr(d.coupon.discount)); }
    if (d.points) { d.points = Math.max(0, Math.min(d.points, Math.floor(base * 0.10), Math.floor(base - off - 1))); if (d.points) { off += d.points; lines.push('Reward points −' + inr(d.points)); } }
    var fin = Math.max(1, base - off);
    a.textContent = inr(fin); a.dataset.final = fin;
    var l = $('pt_disc_lines'); if (l) l.innerHTML = lines.length ? ('<s>' + inr(base) + '</s> · ' + lines.join(' · ')) : '';
    var wa = $('pt_wa');
    if (wa && d.ref) {
      var t = 'Hi The Real Tours and Travels, I have paid ' + inr(fin) + ' for reference ' + d.ref +
        (d.coupon ? ' (coupon ' + d.coupon.code + ')' : '') + (d.points ? ' (' + d.points + ' reward points used)' : '') + '. Sending the payment screenshot.';
      wa.href = 'https://wa.me/919843121212?text=' + encodeURIComponent(t);
    }
    if (W.rttAmtChanged) W.rttAmtChanged();
  };

  // Show the coupon / points box once the application has a reference number
  W.rttDiscBox = function(ref, service){
    var box = $('pt_disc'); if (!box) return;
    if (W.rttDisc.ref !== ref) { W.rttDisc.coupon = null; W.rttDisc.points = 0; if ($('pt_cmsg')) $('pt_cmsg').textContent = ''; if ($('pt_cin')) $('pt_cin').value = ''; W.rttApplyDisc(); }
    W.rttDisc.ref = ref; W.rttDisc.service = service || null;
    box.hidden = false;
    var cIn = $('pt_cin'), cBtn = $('pt_cbtn'), cMsg = $('pt_cmsg'), pW = $('pt_pts'), pMsg = $('pt_pmsg');
    if (!box.dataset.wired) {
      box.dataset.wired = 1;
      cBtn.addEventListener('click', function(){
        var code = (cIn.value || '').trim().toUpperCase(); if (!code) { cMsg.textContent = 'Enter a coupon code.'; return; }
        var base = +($('pt_amt').dataset.base || 0); cMsg.className = 'pdmsg'; cMsg.textContent = 'Checking…';
        W.rttClient().then(function(c){
            return c.auth.getSession().then(function(s){
              // coupons are for registered customers – the server checks this again
              if (!s.data.session) return null;
              W.RTT_TOKEN = s.data.session.access_token;
              return c.rpc('coupon_check', { c: code, amount: base, service: W.rttDisc.service });
            });
          })
          .then(function(r){
            if (!r) { W.rttDisc.coupon = null; W.rttApplyDisc(); cMsg.className = 'pdmsg err'; cMsg.innerHTML = 'Please <a href="/account/" target="_blank" rel="noopener">log in or register</a> to use a coupon. Then come back to this page and tap Apply again.'; return; }
            var d = r && r.data;
            if (!d || !d.ok) { W.rttDisc.coupon = null; cMsg.className = 'pdmsg err'; cMsg.textContent = (d && d.msg) || 'This code is not valid.'; }
            else { W.rttDisc.coupon = { code: d.code, discount: +d.discount }; cMsg.className = 'pdmsg ok'; cMsg.textContent = '✅ ' + d.title + ' – you save ' + inr(d.discount); }
            W.rttApplyDisc();
          }).catch(function(){ cMsg.className = 'pdmsg err'; cMsg.textContent = 'Could not check the code. Please try again.'; });
      });
    }
    // reward points – only for logged-in customers
    pW.hidden = true;
    W.rttClient().then(function(c){
      return c.auth.getSession().then(function(s){
        if (!s.data.session) { pW.hidden = false; pW.innerHTML = '🎁 <a href="/account/">Log in</a> to use your reward points (new members get 100 points).'; return; }
        return c.rpc('reward_balance').then(function(r){
          var bal = +(r && r.data) || 0, base = +($('pt_amt').dataset.base || 0), use = Math.min(bal, Math.floor(base * 0.10));
          pW.hidden = false;
          if (W.rttDisc.points) { pW.innerHTML = '🎁 ' + W.rttDisc.points + ' reward points will be used when you pay.'; return; }
          if (use <= 0) { pW.innerHTML = '🎁 You have ' + bal + ' reward points.' + (bal ? ' Points can pay up to 10% of a booking.' : ''); return; }
          pW.innerHTML = '🎁 You have <b>' + bal + '</b> reward points. <button type="button" class="btn outline" id="pt_pbtn">Use ' + use + ' points (−' + inr(use) + ')</button><span class="pdmsg" id="pt_pmsg"></span>';
          // Points are only reserved here – they are deducted when the payment succeeds, so nothing is lost if the customer doesn't pay.
          $('pt_pbtn').addEventListener('click', function(){
            W.rttDisc.points = use; W.rttApplyDisc();
            pW.innerHTML = '🎁 <b>' + W.rttDisc.points + ' reward points</b> will be used when you pay (−' + inr(W.rttDisc.points) + '). <button type="button" class="btn outline" id="pt_prm">Don\'t use points</button>';
            $('pt_prm').addEventListener('click', function(){ W.rttDisc.points = 0; W.rttApplyDisc(); W.rttDiscBox(W.rttDisc.ref, W.rttDisc.service); });
          });
        });
      });
    }).catch(function(){});
  };
})();
