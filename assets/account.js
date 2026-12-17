/* ============================================================
   teel. account page
   ------------------------------------------------------------
   Sign-in is Shopify's: it emails a 6-digit code, then sends the
   person back here (OAuth with PKCE, no server and no secret).
   Orders, name and buddy tags come from Shopify. How many people
   joined the list with a link comes from the wait-list sheet.
   Settings: TEEL_ACCOUNT in config.js.
   localhost only: ?demo=orders or ?demo=new shows made-up data.
   ============================================================ */
(function () {
  var cfg = window.TEEL_ACCOUNT, pre = window.TEEL_PREORDER || {}, KEY = 'teel_session', TRY = 'teel_signin';
  var BACK = location.origin + '/account.html', LOCAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  function $(id) { return document.getElementById(id); }
  function read(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
  function save(k, v) { try { v ? localStorage.setItem(k, JSON.stringify(v)) : localStorage.removeItem(k); } catch (e) {} }
  function show(id) { ['vIn', 'vWait', 'vMe'].forEach(function (v) { $(v).hidden = v !== id; }); $('out').hidden = !read(KEY) && id !== 'vMe'; $('home').hidden = !$('out').hidden; }
  function wait(msg, again) { $('waitMsg').textContent = msg; $('retry').hidden = !again; show('vWait'); }
  function signedOut(msg) { save(KEY, null); show('vIn'); $('inErr').textContent = msg || ''; }

  /* ---------- sign in ---------- */
  function b64(bytes) { return btoa(String.fromCharCode.apply(null, new Uint8Array(bytes))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function rand() { return b64(crypto.getRandomValues(new Uint8Array(32))); }
  async function signIn(email) {
    var t = { verifier: rand(), state: rand(), nonce: rand(), at: Date.now() };
    save(TRY, t);
    var hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t.verifier));
    location.href = cfg.auth + '/oauth/authorize?' + new URLSearchParams({
      client_id: cfg.clientId, response_type: 'code', scope: 'openid email customer-account-api:full', redirect_uri: BACK,
      state: t.state, nonce: t.nonce, code_challenge: b64(hash), code_challenge_method: 'S256', login_hint: email,
      login_hint_mode: 'submit' });   /* straight to "Enter code", past Shopify's page with the Shop app button */
  }
  async function token(body) {
    body.client_id = cfg.clientId;
    var res = await fetch(cfg.auth + '/oauth/token', { method: 'POST', body: new URLSearchParams(body) });
    if (res.status >= 500 || res.status === 429) throw new Error('busy');
    var d = await res.json().catch(function () { return {}; });
    if (!res.ok || !d.access_token) { var e = new Error('signed out'); e.out = true; throw e; }
    var old = read(KEY) || {};
    var s = { access: d.access_token, refresh: d.refresh_token || old.refresh || '', id: d.id_token || old.id || '', until: Date.now() + (d.expires_in || 3600) * 1000 };
    return { session: s, id: d.id_token };
  }
  function nonceOf(id) { try { return JSON.parse(atob(id.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).nonce; } catch (e) { return null; } }
  async function comeBack(q) {
    var t = read(TRY); save(TRY, null);
    history.replaceState(null, '', location.pathname);                /* drop the one-time code from the address bar */
    if (q.get('error') || !t || q.get('state') !== t.state || Date.now() - t.at > 36e5) return signedOut("That sign-in didn't go through. Please try again.");
    wait('Signing you in...');
    var r = await token({ grant_type: 'authorization_code', redirect_uri: BACK, code: q.get('code'), code_verifier: t.verifier });
    if (nonceOf(r.id) !== t.nonce) return signedOut("That sign-in didn't go through. Please try again.");
    save(KEY, r.session);
    return load();
  }
  async function fresh(force) {
    var s = read(KEY); if (!s) return null;
    if (!force && s.until > Date.now() + 6e4) return s;
    if (!s.refresh) { var e = new Error('signed out'); e.out = true; throw e; }
    s = (await token({ grant_type: 'refresh_token', refresh_token: s.refresh })).session;
    save(KEY, s);
    return s;
  }

  /* ---------- their details, from Shopify ---------- */
  var QUERY = '{customer{firstName tags emailAddress{emailAddress} orders(first:25,sortKey:PROCESSED_AT,reverse:true){nodes{' +
    'name processedAt cancelledAt fulfillmentStatus statusPageUrl totalPrice{amount currencyCode}' +
    ' lineItems(first:10){nodes{name quantity}}' +
    ' fulfillments(first:5){nodes{latestShipmentStatus trackingInformation{number url}}}}}}}';
  async function ask(again) {
    var s = await fresh(again);
    if (!s) { var e = new Error('signed out'); e.out = true; throw e; }
    var res = await fetch(cfg.api, { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: s.access }, body: JSON.stringify({ query: QUERY }) });
    if (res.status === 401 && !again) return ask(true);
    if (res.status === 401) { var x = new Error('signed out'); x.out = true; throw x; }
    var d = await res.json();
    if (d.errors && window.console) console.warn('teel account:', d.errors);
    if (!d.data || !d.data.customer) throw new Error('no data');
    return d.data.customer;
  }
  async function load() {
    wait('Loading your account...');
    try { draw(await ask()); }
    catch (e) { e.out ? signedOut('Your sign-in ended. Sign in again to see your account.') : wait("We couldn't load your account just now.", true); }
  }

  /* ---------- draw it ---------- */
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function link(text, url) { var a = el('a', '', text); a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; }
  function safe(url) { return /^https:\/\//i.test(url || '') ? url : ''; }
  function ships() { return (pre.ships || '').trim(); }
  function status(o) {
    if (o.cancelledAt) return 'Canceled';
    var last = ((o.fulfillments || {}).nodes || []).map(function (f) { return f.latestShipmentStatus; }).filter(Boolean).pop();
    if (last === 'DELIVERED') return 'Delivered';
    if (last === 'OUT_FOR_DELIVERY') return 'Out for delivery';
    if (last === 'DELAYED' || last === 'ATTEMPTED_DELIVERY' || last === 'FAILURE') return 'Delivery delayed. Check your tracking.';
    if (o.fulfillmentStatus === 'FULFILLED') return 'On its way';
    if (o.fulfillmentStatus === 'PARTIALLY_FULFILLED') return 'Part of it is on its way';
    return ships() ? 'Preordered. Ships ' + ships() + '.' : 'Getting it ready';
  }
  function order(o) {
    var box = el('article', 'ord'), top = el('div', 'ord-top'), ul = el('ul'), bot = el('div', 'ord-bot'), links = el('span');
    top.append(el('b', '', 'Order ' + o.name), el('span', '', new Date(o.processedAt).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })));
    ((o.lineItems || {}).nodes || []).forEach(function (l) {
      var li = el('li'), img = el('img'); img.src = 'assets/pouch-front.png'; img.alt = '';
      li.append(img, el('span', '', l.quantity + ' × ' + l.name)); ul.append(li);
    });
    var t = ((o.fulfillments || {}).nodes || []).map(function (f) { return safe(((f.trackingInformation || [])[0] || {}).url); }).filter(Boolean)[0];
    if (t && !o.cancelledAt) links.append(link('Track it', t));
    if (safe(o.statusPageUrl)) links.append(link('Order details', o.statusPageUrl));
    var total = o.totalPrice ? new Intl.NumberFormat('en-US', { style: 'currency', currency: o.totalPrice.currencyCode }).format(o.totalPrice.amount) : '';
    bot.append(el('b', '', total), links);
    box.append(top, el('p', 'ord-st', status(o)), ul, bot);
    return box;
  }
  function draw(c) {
    var tags = c.tags || [], open = pre.open === true;
    function has(t) { return tags.indexOf(t) >= 0; }
    function tail(re) { var t = tags.filter(function (x) { return re.test(x); })[0]; return t ? t.replace(re, '') : ''; }
    $('hi').textContent = 'Hey' + (c.firstName ? ', ' + c.firstName : '') + '.';
    $('meEmail').textContent = (c.emailAddress || {}).emailAddress || '';
    $('meEdit').href = cfg.profile;

    var list = ((c.orders || {}).nodes) || [], box = $('orders'); box.textContent = '';
    if (list.length) list.forEach(function (o) { box.append(order(o)); });
    else {
      var none = el('div', 'ac-none'), a = el('a', 'btn', open ? 'Preorder' : 'See the pouch'); a.href = './#reserve';
      none.append(el('h3', '', 'No orders yet.'), el('p', '', open ? "Once you preorder, it'll show up here." : "Preorders open soon. Once you order, it'll show up here."), a);
      box.append(none);
    }
    var earned = has('25-off-earned');
    $('life').hidden = !earned && !has('25-off-eligible') && !has('founding-list');
    $('lifeP').textContent = earned ? "It's yours, on every order after your first." : 'Preorder one of the first 1,000 pouches to lock it in.';

    var code = tail(/^ref-(?=[A-HJ-NP-Z2-9]{6}$)/), n = parseInt(tail(/^referrals-(?=\d+$)/), 10) || 0;
    $('budOn').hidden = !code; $('budOff').hidden = !!code;
    if (open) { $('budOff').firstElementChild.textContent = "You don't have a link yet. You'll get one when you preorder."; $('getLink').textContent = 'Preorder'; $('getLink').href = './#reserve'; }
    if (code) buddies(code, n, tags);
    show('vMe');
  }
  var myLink = '';
  function buddies(code, n, tags) {
    myLink = 'https://drinkteel.com/?ref=' + code;
    $('link').textContent = 'drinkteel.com/?ref=' + code;
    $('nPre').textContent = n;
    var goal = n < 1 ? 1 : n < 5 ? 5 : 15, left = goal - n;
    $('bar').style.width = Math.min(100, n / goal * 100) + '%';
    $('next').textContent = n >= 15 ? 'You earned all three.' : pre.open !== true && !n ? 'Rewards start when preorders open.' : left + ' more preorder' + (left > 1 ? 's' : '') + ' to your next reward.';
    [].forEach.call($('tiers').children, function (li) { var got = tags.indexOf(li.getAttribute('data-tag')) >= 0; li.classList.toggle('got', got); li.querySelector('em').textContent = got ? 'Earned' : ''; });
    /* the sheet knows how many people joined the list with this link: it only ever sends back a number */
    $('nJoin').textContent = '...';
    if (demo) { $('nJoin').textContent = demo === 'new' ? 0 : 9; return; }
    fetch(((window.TEEL_WAITLIST || {}).url || '') + '?joined=' + code).then(function (r) { return r.json(); })
      .then(function (d) { if (!d || !d.ok) throw 0; $('nJoin').textContent = d.joined; })
      .catch(function () { $('nJoin').parentNode.hidden = true; $('nJoin').parentNode.parentNode.style.gridTemplateColumns = '1fr'; });
  }

  /* ---------- buttons ---------- */
  $('inForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var v = $('inEmail').value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) { $('inErr').textContent = v ? "That email doesn't look right." : 'Add your email.'; $('inEmail').focus(); return; }
    $('inErr').textContent = ''; $('inBtn').disabled = true; $('inBtn').textContent = 'Sending...';
    signIn(v).catch(function () { reset(); $('inErr').textContent = 'Something went wrong. Please try again.'; });
  });
  function reset() { $('inBtn').disabled = false; $('inBtn').textContent = 'Email me a code'; }
  window.addEventListener('pageshow', function (e) { if (e.persisted) reset(); });
  $('retry').addEventListener('click', load);
  $('out').addEventListener('click', function () {
    var s = read(KEY); save(KEY, null);
    if (!s || !s.id) return signedOut();
    location.href = cfg.auth + '/logout?' + new URLSearchParams({ id_token_hint: s.id, post_logout_redirect_uri: BACK });
  });
  function copied(btn, msg) { var was = btn.getAttribute('data-l') || btn.textContent; btn.setAttribute('data-l', was); btn.textContent = msg; clearTimeout(btn._t); btn._t = setTimeout(function () { btn.textContent = was; }, 2200); }
  function copy(btn) { navigator.clipboard.writeText(myLink).then(function () { copied(btn, 'Copied!'); }, function () { copied(btn, 'Copy failed'); }); }
  $('copy').addEventListener('click', function () { copy(this); });
  $('share').addEventListener('click', function () {
    if (navigator.share) navigator.share({ title: 'teel.', text: 'teel. is a gut health drink for men. Use my link:', url: myLink }).catch(function () {});
    else copy(this);
  });

  /* ---------- start ---------- */
  var q = new URLSearchParams(location.search), demo = LOCAL ? q.get('demo') : null;
  if (demo) {
    draw(demo === 'new' ? { firstName: 'Sam', tags: ['wait-list', '25-off-eligible', 'ref-ABC234'], emailAddress: { emailAddress: 'sam@example.com' }, orders: { nodes: [] } }
      : demo === 'nolink' ? { tags: [], emailAddress: { emailAddress: 'sam@example.com' } }
      : { firstName: 'Sam', tags: ['25-off-earned', 'ref-ABC234', 'referrer', 'referrals-6', 'referral-1-giveaway', 'referral-5-free-pouch'], emailAddress: { emailAddress: 'sam@example.com' }, orders: { nodes: [
        { name: '#1042', processedAt: '2027-01-12T15:00:00Z', fulfillmentStatus: 'UNFULFILLED', statusPageUrl: 'https://example.com', totalPrice: { amount: '77.97', currencyCode: 'USD' }, lineItems: { nodes: [{ name: 'Lemon Ginger', quantity: 3 }] } },
        { name: '#1007', processedAt: '2027-01-03T15:00:00Z', fulfillmentStatus: 'FULFILLED', statusPageUrl: 'https://example.com', totalPrice: { amount: '25.99', currencyCode: 'USD' }, lineItems: { nodes: [{ name: 'Lemon Ginger', quantity: 1 }] }, fulfillments: { nodes: [{ latestShipmentStatus: 'DELIVERED', trackingInformation: [{ number: '1Z', url: 'https://example.com/t' }] }] } }] } });
  }
  else if (q.get('code') || q.get('error')) comeBack(q).catch(function () { signedOut("That sign-in didn't go through. Please try again."); });
  else if (read(KEY)) load();
  else signedOut();
})();
