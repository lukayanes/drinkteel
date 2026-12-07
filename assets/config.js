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

  apiVersion: "2024-10"
};
