# teel. — single-product site (Shopify pre-order)

A headless storefront for **teel.** (Lemon Ginger gut-health drink mix). It's a static
site — `index.html` + `assets/` — styled in the teel. brand world and modeled on the
organised.co single-product layout. The **Pre-order** buttons create a Shopify cart via
the Storefront API and send the customer to the real Shopify checkout.

- **Domain:** drinkteel.com (registered on GoDaddy)
- **Mode:** founding-batch **pre-order / deposit** (ships at launch)
- **No build step.** Any static host works.

Until you fill in `assets/config.js`, the Pre-order buttons fall back to the email list,
so the page previews cleanly before Shopify is connected.

---

## 1. Shopify setup

### a) Product + variants
In Shopify admin → **Products**, create **teel. Lemon Ginger daily blend** with three
variants (option name e.g. "Pack"):

| Pack | Variant | Suggested price |
|------|---------|-----------------|
| 1 pouch  | 5 servings  | $18 |
| 2 pouches | 10 servings | $32 |
| 3 pouches | 15 servings | $45 |

### b) Pre-orders / deposit
Pick one:
- **Full amount now, ship later:** turn on *Inventory → Continue selling when out of
  stock* (or a pre-order app) so customers can buy before stock lands.
- **Deposit now, balance at ship:** use a **Selling Plan** (Shopify's native deferred /
  partial-payment "purchase option") or a pre-order/deposit app. Each plan has a Selling
  Plan ID — put it in `config.js → sellingPlans` for that pack.

### c) Storefront API token (public)
Easiest: add the **Headless** sales channel (or Hydrogen) → it issues a **public
Storefront API token** with the right permissions. (Alternatively: Settings → Apps →
Develop apps → create an app → enable Storefront API → install → copy the token.)
This token is meant to live in the browser — safe to commit. **Never** put an Admin API
token in `config.js`.

### d) Get the variant IDs (GID form)
Open a variant in admin; the URL ends in a number, e.g.
`.../variants/44111111111111`. The GID is
`gid://shopify/ProductVariant/44111111111111`. Do this for each pack.

### e) Fill in `assets/config.js`
```js
window.TEEL_SHOPIFY = {
  domain: "your-store.myshopify.com",
  storefrontToken: "your_public_storefront_token",
  variants: {
    "1": "gid://shopify/ProductVariant/<1-pouch>",
    "2": "gid://shopify/ProductVariant/<2-pouch>",
    "3": "gid://shopify/ProductVariant/<3-pouch>"
  },
  sellingPlans: { "1": "", "2": "", "3": "" }, // optional deposit plans
  apiVersion: "2024-10"
};
```

---

## 2. Deploy to drinkteel.com (GoDaddy domain)

The simplest, most reliable path is a static host + point GoDaddy's DNS at it.

**Option A — Netlify / Vercel / Cloudflare Pages (recommended)**
1. Create a site and upload this folder (Netlify lets you drag-and-drop it).
2. Add `drinkteel.com` as a custom domain in the host's dashboard.
3. In **GoDaddy → Domains → drinkteel.com → DNS**, add the records the host shows you —
   usually a `CNAME` for `www` → the host, and either an `A` record for the root or
   GoDaddy **Forwarding** from root to `www`. HTTPS is issued automatically.

**Option B — GoDaddy Web Hosting (cPanel)**
Upload `index.html` and `assets/` to the `public_html` folder via the cPanel File
Manager or FTP. (GoDaddy's drag-and-drop *Website Builder* can't host custom HTML — you
need the cPanel "Web Hosting" product.)

**Email:** `hello@drinkteel.com` can be set up under GoDaddy email/Microsoft 365.

> Note: Shopify checkout opens on your Shopify/checkout domain — that's expected and
> normal for a headless storefront.

---

## 3. Test
Open the deployed site, pick a pack, hit **Pre-order**. You should land on Shopify
checkout with the right pack (and deposit plan, if set). If a button instead jumps to the
email section, `config.js` isn't filled in for that pack yet.

## 4. At launch
- Switch the product from pre-order to regular selling (remove the deposit plan / turn
  off "continue selling when out of stock").
- Update the pre-order wording in `index.html` (announcement bar, Pre-order box note,
  the "How do pre-orders work?" FAQ) to normal buy copy.

---

## Files
- `index.html` — the whole page (brand tokens, layout, copy, UI script).
- `assets/config.js` — **your Shopify keys** (edit this).
- `assets/shopify.js` — Storefront API cart → checkout.
- `assets/favicon.svg` — tab icon.

Brand palette: Teal `#1F6384` · Cream `#F3EBD3` · Lemon `#F2D43D` · Deep `#2A5674`.
Fonts: Young Serif (display) + Montserrat (body).
