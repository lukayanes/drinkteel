/* ============================================================
   teel. — Shopify Storefront API checkout
   ------------------------------------------------------------
   Creates a cart for the selected pack (+ optional pre-order /
   deposit selling plan) and sends the customer to the real
   Shopify checkout. No build step, no dependencies.

   Works on any real host (your domain, Netlify, Vercel, etc.).
   It will NOT work inside the claude.ai preview sandbox
   (cross-origin requests are blocked there) — in that case it
   falls back to the email list so the page still demos cleanly.
   ============================================================ */
(function () {
  var cfg = window.TEEL_SHOPIFY || {};

  function endpoint() {
    return "https://" + cfg.domain + "/api/" + (cfg.apiVersion || "2026-04") + "/graphql.json";
  }

  async function createCartFromLines(items, info) {
    info = info || {};
    var lines = items.map(function (it) {
      var l = { merchandiseId: cfg.variants[it.key], quantity: it.quantity };
      var plan = cfg.sellingPlans && cfg.sellingPlans[it.key];
      if (plan) l.sellingPlanId = plan;
      if (info.ships) l.attributes = [{ key: "Preorder", value: "Ships " + info.ships }];
      return l;
    }).filter(function (l) { return l.merchandiseId && l.quantity > 0; });
    if (!lines.length) return;
    // Saved on the order in Shopify. A Shopify Flow turns these into customer tags (see README, Referrals).
    var attributes = [];
    if (info.code) attributes.push({ key: "Referral code", value: info.code });
    if (info.by) attributes.push({ key: "Referred by", value: info.by });

    // A creator code typed on the site goes to checkout already applied.
    var discountCodes = info.discount ? [info.discount] : [];
    if (info.discount) attributes.push({ key: "Creator code", value: info.discount });

    var query =
      "mutation cartCreate($lines:[CartLineInput!]!,$attributes:[AttributeInput!],$codes:[String!]){" +
      "cartCreate(input:{lines:$lines,attributes:$attributes,discountCodes:$codes}){" +
      "cart{checkoutUrl} userErrors{field message}}}";

    var res = await fetch(endpoint(), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Shopify-Storefront-Access-Token": cfg.storefrontToken
      },
      body: JSON.stringify({ query: query, variables: { lines: lines, attributes: attributes, codes: discountCodes } })
    });

    if (!res.ok) throw new Error("Shopify request failed (" + res.status + ")");
    var json = await res.json();
    var data = json && json.data && json.data.cartCreate;
    var url = data && data.cart && data.cart.checkoutUrl;
    if (url) { window.location.href = url; return; }
    var err = data && data.userErrors && data.userErrors[0];
    throw new Error((err && err.message) || "Could not start checkout.");
  }

  // Asks Shopify what a creator code takes off (a test cart of 1 and of 2 pouches; nothing is bought).
  // Returns { ok, perPouch, flat } in dollars. Works for any code made in Shopify, no list on the site.
  async function checkCode(code) {
    async function totalFor(qty, codes) {
      var res = await fetch(endpoint(), { method: "POST",
        headers: { "Content-Type": "application/json", "X-Shopify-Storefront-Access-Token": cfg.storefrontToken },
        body: JSON.stringify({ query: "mutation($l:[CartLineInput!]!,$c:[String!]){cartCreate(input:{lines:$l,discountCodes:$c}){cart{discountCodes{code applicable} cost{subtotalAmount{amount} totalAmount{amount}}}}}",
          variables: { l: [{ merchandiseId: cfg.variants["1"], quantity: qty }], c: codes } }) });
      var cart = ((((await res.json()).data || {}).cartCreate) || {}).cart;
      if (!cart) throw new Error("no cart");
      var dc = (cart.discountCodes || [])[0];
      return { applicable: !!(dc && dc.applicable), total: parseFloat(cart.cost.totalAmount.amount) };
    }
    var r = await Promise.all([totalFor(1, [code]), totalFor(2, [code]), totalFor(1, []), totalFor(2, [])]);
    var off1 = Math.round((r[2].total - r[0].total) * 100) / 100, off2 = Math.round((r[3].total - r[1].total) * 100) / 100;
    if (!r[0].applicable || off1 <= 0) return { ok: false };
    // $X off each pouch: 2 pouches save twice as much. Otherwise it's a flat amount per order.
    return Math.abs(off2 - 2 * off1) < 0.02 ? { ok: true, perPouch: off1, flat: 0 } : { ok: true, perPouch: 0, flat: off1 };
  }

  window.TeelShop = {
    checkCode: checkCode,
    // Pouches left in stock. The founders bar shows 1,000 minus this. Needs "unauthenticated_read_product_inventory"
    // turned on for the Headless storefront, and stock set to 1,000 when preorders open (see README).
    stock: async function () {
      var res = await fetch(endpoint(), { method: "POST",
        headers: { "Content-Type": "application/json", "X-Shopify-Storefront-Access-Token": cfg.storefrontToken },
        body: JSON.stringify({ query: "query($id:ID!){node(id:$id){... on ProductVariant{quantityAvailable}}}", variables: { id: cfg.variants["1"] } }) });
      var v = ((await res.json()).data || {}).node;
      return v && typeof v.quantityAvailable === "number" ? v.quantityAvailable : null;
    },
    // Called by the cart drawer with the full set of lines:
    //   [{ key: "1", quantity: n }]
    checkoutLines: function (items, info) {
      if ((window.TEEL_PREORDER || {}).open !== true) { window.location.hash = "#updates"; return; }
      items = (items || []).filter(function (it) { return it && it.quantity > 0; });
      if (!items.length) return;
      var ready = cfg.domain && cfg.storefrontToken && cfg.variants &&
        items.every(function (it) { return cfg.variants[it.key]; });
      if (!ready) { window.location.hash = "#updates"; return; }
      createCartFromLines(items, info).catch(function (e) {
        console.error(e);
        alert("Sorry, we couldn't reach checkout just now. Please try again in a moment.");
      });
    }
  };
})();
