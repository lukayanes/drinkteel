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

  // ProductVariant ID for the pouch (sold one at a time; people pick how many)
  variants: {
    "1": "gid://shopify/ProductVariant/46367174787095"
  },

  // OPTIONAL — Selling Plan ID per pack for a pre-order / deposit plan.
  // Blank = charge the full pre-order amount at checkout.
  sellingPlans: { "1": "" },

  apiVersion: "2026-04"
};

/* ============================================================
   teel. preorders
   ------------------------------------------------------------
   open: false = nobody can order from the site; the buttons go to
   the "Join the preorder list" signup. Before setting it to
   true, also set the pouch's stock to 1,000 and turn "Sell when out of
   stock" back on in Shopify, and do the README's Preorders list.

   ships: when Batch #1 ships, worded to follow "Ships". Shown
   everywhere on the page and at checkout. Change it in terms.html
   too. Opened Dec 18 2026 with "in February 2027" (founders' call).
   ============================================================ */
window.TEEL_PREORDER = {
  open: true,
  ships: "in February 2027",
  month: "February 2027",   // the short form, on the Ships stamps
  founders: 1000   // how many pouches the founders bar counts to
};

/* ============================================================
   teel. timed sale
   ------------------------------------------------------------
   While it runs (until `ends`, a UTC time) the site shows `price`
   with a countdown, then goes back to the regular price by itself.
   Shopify charges it through the automatic discount with the same
   name and the same end time (Discounts > Christmas flash sale,
   $10.00 off each pouch). Change both together. null = no sale.
   ============================================================ */
window.TEEL_SALE = {
  name: "Christmas flash sale",
  tag: "Christmas sale",
  price: 15.99,
  regular: 25.99,
  ends: "2026-12-26T04:59:00Z",   // Dec 25, 11:59 PM Eastern
  endsLabel: "tonight at midnight ET",
  theme: "christmas"   // red + green while it runs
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

/* ============================================================
   teel. accounts (account.html)
   ------------------------------------------------------------
   Shopify emails people a 6-digit code to sign in. The client ID
   is public. It comes from Shopify > Headless > My Store Headless
   > Customer Account API, where drinkteel.com is also listed as
   an allowed address. Change the domain there if it ever changes.
   Sign-in lives at account.drinkteel.com (Shopify > Domains, target
   Customer Accounts); the Shopify store itself is shop.drinkteel.com.
   ============================================================ */
window.TEEL_ACCOUNT = {
  clientId: "db6f8b50-4c2a-435c-95cb-a6696aee336b",
  auth: "https://account.drinkteel.com/authentication",
  api: "https://account.drinkteel.com/customer/api/2026-10/graphql",
  profile: "https://account.drinkteel.com/profile"
};
