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

  function configured(packKey) {
    return !!(cfg.domain && cfg.storefrontToken && cfg.variants && cfg.variants[packKey]);
  }

  function endpoint() {
    return "https://" + cfg.domain + "/api/" + (cfg.apiVersion || "2024-10") + "/graphql.json";
  }

  async function createCartAndGo(packKey) {
    var line = { merchandiseId: cfg.variants[packKey], quantity: 1 };
    var plan = cfg.sellingPlans && cfg.sellingPlans[packKey];
    if (plan) line.sellingPlanId = plan;

    var query =
      "mutation cartCreate($lines:[CartLineInput!]!){" +
      "cartCreate(input:{lines:$lines}){" +
      "cart{checkoutUrl} userErrors{field message}}}";

    var res = await fetch(endpoint(), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Shopify-Storefront-Access-Token": cfg.storefrontToken
      },
      body: JSON.stringify({ query: query, variables: { lines: [line] } })
    });

    if (!res.ok) throw new Error("Shopify request failed (" + res.status + ")");
    var json = await res.json();
    var data = json && json.data && json.data.cartCreate;
    var url = data && data.cart && data.cart.checkoutUrl;
    if (url) { window.location.href = url; return; }
    var err = data && data.userErrors && data.userErrors[0];
    throw new Error((err && err.message) || "Could not start checkout.");
  }

  window.TeelShop = {
    configured: configured,
    // Called by the Pre-order buttons with the selected pack ("1" | "2" | "3")
    checkout: function (packKey) {
      packKey = String(packKey || "2");
      if (!configured(packKey)) {
        // Design-preview / not-yet-connected fallback
        window.location.hash = "#waitlist";
        return;
      }
      createCartAndGo(packKey).catch(function (e) {
        console.error(e);
        alert("Sorry — we couldn't reach checkout just now. Please try again in a moment.");
      });
    }
  };
})();
