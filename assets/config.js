/* ============================================================
   teel. — Shopify connection settings
   ------------------------------------------------------------
   The Storefront API token is PUBLIC/publishable (safe in the
   browser). Do NOT put an Admin API token here.

   To change later, edit this file (or edit it right in GoDaddy's
   cPanel File Manager: public_html/assets/config.js).
   ============================================================ */
window.TEEL_SHOPIFY = {
  // Shopify store domain (the *.myshopify.com one; works even with the drinkteel.com custom domain)
  domain: "whd8ic-a4.myshopify.com",

  // Storefront API access token (Headless channel, public access token)
  storefrontToken: "c728298b213758ef98d3067f00f938d9",

  // ProductVariant ID for each pack size
  variants: {
    "1": "gid://shopify/ProductVariant/46367174787095",   // 1 pouch
    "2": "gid://shopify/ProductVariant/46367174819863",   // 2 pouches
    "3": "gid://shopify/ProductVariant/46367174852631"    // 3 pouches
  },

  // OPTIONAL — Selling Plan ID per pack for a pre-order / deposit plan.
  // Blank = charge the full pre-order amount at checkout.
  sellingPlans: {
    "1": "",
    "2": "",
    "3": ""
  },

  apiVersion: "2026-04"
};

/* ============================================================
   teel. preorders
   ------------------------------------------------------------
   open: false = nobody can order from the site; the buttons go to
   the "tell me when preorders open" signup. Before setting it to
   true, also turn "Sell when out of stock" back on for all three
   packs in Shopify, and do the README's Preorders list.

   ships: when Batch #1 ships, worded to follow "Ships". Shown
   everywhere on the page and at checkout. Use a real date the
   copacker has confirmed, e.g. "by April 15, 2027". Change it
   in terms.html too.
   ============================================================ */
window.TEEL_PREORDER = {
  open: false,
  ships: "early next year"
};

/* ============================================================
   teel. wait list -> Google Sheet ("teel. wait list signups")
   ------------------------------------------------------------
   Paste the Apps Script Web app URL here (it ends in /exec).
   Setup steps are at the top of google-sheet/Code.gs.
   While this is blank, the forms show the thank-you message
   but nothing is saved.
   ============================================================ */
window.TEEL_WAITLIST = {
  url: "https://script.google.com/macros/s/AKfycbwid3g89JCmqwi15jPRgj3Doujo2jzIKqZ2NNl4ZEZGEbby9mHUJmJoQHVumps_ofSz2w/exec"
};
