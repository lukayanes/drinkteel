# teel. — single-product site (Shopify pre-order)

A headless storefront for **teel.** (Lemon Ginger gut-health drink mix). It's a static
site — `index.html` + `assets/` — styled in the teel. brand world and modeled on the
organised.co single-product layout.

Shopping happens entirely on the site: the **Pre-order** buttons add packs to an
**on-site cart drawer** (adjust quantity, mix pack sizes, see the subtotal), and only the
drawer's **Checkout securely** button hands off to Shopify's hosted checkout.

- **Domain:** drinkteel.com (GoDaddy = registrar only)
- **Hosting:** GitHub Pages
- **Mode:** founding-batch **pre-order / deposit** (ships at launch)
- **No build step.** Any static host works.

Until `assets/config.js` is filled in, the Checkout button falls back to the email list,
so the page previews cleanly before Shopify is connected.

> **Why does checkout go to Shopify?** Shopify always hosts the final payment step — this
> is true for every Shopify store, not just headless ones. There's no supported way to
> collect card details on your own page. We keep the whole *shopping* experience on
> drinkteel.com (cart drawer) and brand the Shopify checkout so the handoff feels seamless.

---

## 1. Shopify setup

### a) Product + variants
In Shopify admin → **Products**, create **teel. Lemon Ginger daily blend** with three
variants (option name e.g. "Pack"):

| Pack | Servings | Price |
|------|----------|-------|
| 1 pouch   | 5 servings  | $18 |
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
Add the **Headless** sales channel → it issues a **public Storefront API token**. This
token is meant to live in the browser — safe to commit. **Never** put an Admin API token
in `config.js`.

### d) Variant IDs (GID form)
Open a variant in admin; the URL ends in a number, e.g. `.../variants/44111111111111`.
The GID is `gid://shopify/ProductVariant/44111111111111`. Do this for each pack.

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

> **Current status:** Shopify is connected and verified (store `whd8ic-a4`, all three
> variants wired, a live cart test returned a valid checkout URL).

---

## 2. Make the store live ("Opening soon" fix)

If clicking Checkout lands on a **"This store will be opening soon"** page, the storefront
is still locked. The cart handoff is working — this is a Shopify store-status issue:

1. **Select a plan** — *Settings → Plan*. Checkout stays disabled on the free trial until
   a plan is active.
2. **Turn off password protection** — *Online Store → Preferences → Password protection*
   → uncheck "Restrict access to visitors with the password."
3. **Turn on a payment provider** — *Settings → Payments* (use **test mode** / Bogus
   Gateway to place test orders without charging real money).

---

## 3. Brand the Shopify checkout

So the final payment page looks like teel.: *Settings → Checkout → Customize*.

- **Logo:** upload the teel. wordmark.
- **Colors:**
  - Accent / primary: Teal `#1F6384`
  - Buttons: Lemon `#F2D43D` with dark text
  - Background: Cream `#F3EBD3` or white
- **Corner radius:** rounded, to match the site's pill buttons.
- **Fonts:** a serif for headings + a clean sans for body (Young Serif isn't in Shopify's
  font list, so pick the closest serif).

> The checkout page stays on your `*.myshopify.com` address because drinkteel.com serves
> the GitHub Pages site. That's expected — branding it is what makes the handoff seamless.

---

## 4. Deploy to GitHub Pages + drinkteel.com

1. **Create a repo** on GitHub (e.g. `teel-site`) and upload the contents of this folder
   so `index.html` sits at the repo **root** (with `assets/` beside it). You can
   drag-and-drop the files on github.com, or push with git.
2. **Enable Pages** — repo **Settings → Pages** → *Build and deployment* → Source:
   **Deploy from a branch** → Branch: `main`, folder: `/ (root)` → Save. Your site goes
   live at `https://<username>.github.io/teel-site/`.
3. **Custom domain** — in **Settings → Pages → Custom domain**, enter `drinkteel.com` and
   Save. (This adds a `CNAME` file to the repo — keep it.)
4. **Point GoDaddy DNS** — in *GoDaddy → Domains → drinkteel.com → DNS*:
   - Four **A** records for the root `@` → `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153`
   - One **CNAME** record: `www` → `<username>.github.io`
5. Back in **Settings → Pages**, tick **Enforce HTTPS** once the certificate is issued
   (can take a little while after DNS propagates).

**Email:** `hello@drinkteel.com` can be set up under GoDaddy email / Microsoft 365.

---

## 5. Test
Open the deployed site, pick a pack, hit **Pre-order** → it drops into the cart drawer.
Adjust quantities, then **Checkout securely** → you should land on Shopify checkout with
the right packs. If it jumps to the email section instead, `config.js` isn't filled in; if
it shows "opening soon," finish section 2.

---

## 6. At launch
- Switch the product from pre-order to regular selling (remove the deposit plan / turn off
  "continue selling when out of stock").
- Update the pre-order wording in `index.html` (announcement bar, cart-drawer note, the
  "How do pre-orders work?" FAQ) to normal buy copy.

## 7. Founder section
The "Why we made teel." section is live with the founders' story and group photo
(`assets/founders.jpg`, 4:5 portrait), signed Luka, Aubrey and Brennen.

---

## Files
- `index.html` — the whole page (brand tokens, layout, copy, cart drawer + UI script).
- `assets/config.js` — **your Shopify keys** (edit this).
- `assets/shopify.js` — Storefront API cart → checkout. `TeelShop.checkoutLines(items)`
  builds a multi-line cart from the drawer and redirects; `TeelShop.checkout(pack)` is the
  single-pack helper.
- `assets/favicon.svg` — tab icon.
- `assets/pouch-front.png` — pouch cutout (from the brand guide), used for the small cart thumbnail.
- `assets/photos/` — `pouch-topdown-30.jpg` (the product photo right under the video);
  `ritual-scoop.jpg`, `ritual-pour.jpg`, `ritual-glass.jpg` (the three how-to cards) and
  `ing-lemon-ginger.jpg` (ingredient tile), all square crops of `scoop-30.jpg`, `pour.jpg` and
  the top-down photo. `pour.jpg` still shows the old 5-serving label.
- `assets/founders.jpg` — the founders' group photo.
- `assets/video/`: the hero loop (`hero-8.mp4`, one file for desktop and phone) and its first frame
  (`hero-poster-8.jpg`), plus a blurred backdrop that hides its edges (`hero-scene-5.jpg`). Cut from the photoshoot clip IMG_3183.mov; label lines "5 servings" and
  "Prototype sample" removed. Bump the number in the names when replacing them, because browsers cache.

Page order (modeled on organised.co): floating nav card over the hero video → scrolling
benefits strip (`.marquee`; edit both `<ul class="mq-list">` copies, they must match) →
product + pre-order module (`#product`) → why men → what's in the scoop (tile grid) → how to
take it (dark section, three photo cards) → your first month → founders → FAQ → launch list.
Type: Young Serif (the brand's display face) for headings, Montserrat for everything else. Pouch prices live in the `data-price` / `data-was` attributes of
the pouch pills and in `PACK` in the script; both must match Shopify.

Brand palette: Teal `#1F6384` · Cream `#F3EBD3` · Lemon `#F2D43D` · Deep `#2A5674`.
Fonts: Young Serif for headings (and the wordmark), Montserrat for body copy and buttons.

## Wait list → Google Sheet

Both signup forms (in the buy box and at the bottom of the page) send each signup to the
Google Sheet **"teel. wait list signups"** through a small Apps Script web app.

- `google-sheet/Code.gs` is the script. Setup steps are at the top of that file: paste it into
  the sheet (Extensions > Apps Script), Deploy > New deployment > Web app, Execute as: Me,
  Who has access: Anyone, then copy the Web app URL (ends in `/exec`).
- Put that URL in `assets/config.js` → `window.TEEL_WAITLIST.url`. While it's blank, the forms
  still show the confirmation but nothing is saved.
- After a signup, a "You're in" window opens over the page (with the 25% reminder and the
  Instagram + TikTok links: following along is the best way to keep getting updates), and both
  signup spots turn into a "You're in" card with the same links.
- The window also shows an Instagram post through Instagram's own embed, loaded only after someone
  joins (privacy.html says so). To feature another post, put the code from its link
  (instagram.com/p/CODE/) in `data-post` on `.jm-ig` in index.html. The post must stay public.
- Each row: time, first and last name (both required on the site), email and phone (people give
  at least one; the Instagram column is left over from an earlier version of the form), text consent (Yes/No) and the exact consent wording shown,
  which form, page, referrer, UTM source/medium/campaign, and device.
- A hidden "company" field catches bots; those submissions are dropped.
- Keep the sheet private. Anyone with the script URL can only add rows, not read them.
- **Shopify:** after saving the row, the script adds the person to Shopify as a customer tagged
  `wait-list` and `founding-list` (email consent, plus text consent if they checked the box), or
  tags the existing customer. The result goes in the sheet's Shopify column. It uses a Dev
  Dashboard app (Customers read/write, installed on whd8ic-a4) through the client credentials
  grant; its Client ID/secret live only in the script's Script Properties (SHOPIFY_STORE,
  SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET). Run `testShopify` in the editor to check them.

## Privacy Policy and Terms

`privacy.html` and `terms.html` (styled by `assets/legal.css`) are linked from the footer, under
both signup buttons, and from the text-message consent wording. Both say "Effective December 10,
2026"; update that date whenever the wording changes. They were drafted, not lawyer-reviewed:
add the legal business name and mailing address, and decide on governing law, before launch.

## Preorders (currently CLOSED)

- After editing assets/config.js or shopify.js, change the ?v= date on both script tags in index.html so browsers load the new copy.
- Ordering is off in two places: TEEL_PREORDER.open = false in assets/config.js, and "Sell when out of stock" is off
  for all three packs in Shopify (0 in stock). Turn both on to open.
- The page's HTML is worded for "closed"; data-open attributes hold the wording used when open. When opening, also
  update the share title/picture, the first Preorders line in terms.html, the "Join the preorder list" links on the legal pages, and the start date in rules.html.
- Price: PRICE in index.html ($25.99 a pouch, sold one at a time) must match the "1 pouch" price in Shopify, terms.html and emails/build.py.
- Ship date: TEEL_PREORDER.ships in assets/config.js (whole page + checkout line), and the Preorders section of terms.html.
- Checkout saves "Referral code" (buyer's own) and "Referred by" on each order.

## Founders list (first 1,000 pouches get 25% off for life)

The teel. logo after the order section is the progress bar (`#founders-list`). It shows 1,000 minus the pouch's stock in
Shopify, so the number is always real. The order box has a small copy (#fbMini) fed by the same count. Its number is what's left after the pouches picked with the +/-. Try it locally with `?claimed=420`. At 1,000 the dot lights up and every 25% line
on the page (class `js-offer`) hides by itself. When opening:
1. Shopify > Headless > storefront > Storefront API permissions: turn on `unauthenticated_read_product_inventory`.
2. Set the "1 pouch" stock to exactly 1,000, with "Sell when out of stock" on so orders keep working after 1,000.
3. Flow "Preorder placed": only add the `25-off-earned` tag if the pouch's stock was above 0 before the order.
4. Restock canceled orders, so canceled pouches go back on the list.

## Emails

Shopify emails are the `.liquid` files in google-sheet/emails/, saved in Shopify under Messaging > Templates:
- `welcome.liquid`: live in the Flow "teel. Welcome email (new design)". The old one, "New Workflow", is off.
- `buddies.liquid`: one design for all five; line 4 sets the number (1, 4, 5, 14, 15). Templates "teel. 1 buddy" and so on.
- `batch-1-open.liquid`: the drop. Says pouches ship "early next year": update it before sending to the wait-list segment.
- `first-month.liquid` (days 0, 4, 8, 18, 27 after delivery) and `reorder.liquid` (days 31, 38, 50): one design each; the `assign n`
  line picks the day. All eight are loaded in one Shopify Flow, "teel. First month + reorder (after delivery)", which is OFF. Turn it
  on before the first orders ship. It starts on "Fulfillment event created" with status DELIVERED, once per customer (it adds the tag
  first-month-started and skips anyone who has it). Reorder emails go only to people with one order, of one pouch, and stop once they
  order again. Buyers of 2+ pouches get no reorder emails yet. In reorder.liquid, `assign subs = "on"` adds a Subscribe card: only
  after subscriptions exist in Shopify. The 25% card shows only for customers tagged 25-off-earned, so the 25% discount itself must
  be set up in Shopify first. Claims stay to regularity and feeding good bacteria: no bloating, IBS, skin or brain fog claims
  without a lawyer, and don't quote the probiotic study unless teel.'s dose matches it (2 billion spores a day).
- The sign-up confirmation shows the person's buddy link even while preorders are closed. Their code is saved with the sign-up.
When opening, after setupReferrals makes the segments: one Flow per buddy email. Trigger: Customer joined segment (the matching
"Referral" one). Action: Send marketing email > Your templates. Subjects: "You're in the drawing.", "You're one buddy away.",
"You earned a free pouch.", "One. More. Buddy.", "Welcome, Founding Member."
Pictures come from `art.html` (run `art.sh`) and load from drinkteel.com/assets/email/.

## Accounts (account.html, "Sign in" in the header)

Shopify runs the sign-in: people type their email, Shopify emails a 6-digit code, and they land back on account.html. There are no
passwords (Shopify retired them for new stores in Feb 2026). The page shows orders, the 25% status and buddy rewards.
- Addresses: sign-in is account.drinkteel.com (Shopify > Domains, target Customer Accounts, primary) and the Shopify store
  is shop.drinkteel.com (primary for Online Store). GoDaddy has a CNAME for each to shops.myshopify.com. drinkteel.com stays on GitHub.
  The code page and checkout use the teal logo, cream, Young Serif and Montserrat (the code page stays white: Shopify's choice).
- Settings: TEEL_ACCOUNT in assets/config.js, and Shopify > Headless > My Store Headless > Customer Account API > Application setup
  (callback https://drinkteel.com/account.html, origin https://drinkteel.com, logout = the callback). Change both if the domain changes.
- Orders, name and buddy tags come from Shopify (ref-CODE, referrals-N, the reward tags, 25-off-eligible / 25-off-earned).
  "Joined the list" comes from the sheet script: ?joined=CODE returns a number only (live since Apps Script version 9).
- Preview with made-up data on localhost: account.html?demo=orders, ?demo=new or ?demo=nolink.
- `login_hint_mode: submit` in account.js skips Shopify's page with the Shop app button. Shopify can't remove that button while Shop Pay is on.
- Sign-in only works on drinkteel.com, not on localhost.
- "Your first month" on the home page is a calendar that starts from today's date.

## Shipping

- Labels ship from the store's one location, "9431 Sun Isle Dr NE", Saint Petersburg FL 33702 (Settings > Locations). Change it there.
- Packing slip: shopify/packing-slip.liquid, pasted into Settings > Shipping and delivery > Documents > Packing Slip. Shopify blocks
  outside images and fonts on slips, so the logo is inline SVG and the fonts are Georgia / Helvetica. Tester orders (the
  founding-tester tag, or a "Founding tester" item) say "You're a founding tester."
- Shipping labels themselves can't be branded (carrier format). Shopify needs a last name to buy a label.
- Saved package "Bubble Mailer" is 10.5 x 8 x 1 in, 17 g. At 0.1 in, Shopify offered USPS First Class large-envelope labels
  (no tracking, letter-size, can be refused for a lumpy pouch). At 1 in only package services show (Ground Advantage, UPS Ground Saver).

## Founding testers (Dec 17 2026)

71 people from the "ADDRESS RECEIVED" tab of the "TEEL Founding Testers" sheet each have a $0 order (#1001-#1071) and a customer
record, all tagged `founding-tester` (filter Orders or Customers by that tag). No emails on them: talk to them on Instagram.
- Product "Founding tester pouch": $0, 122 g, on no sales channel, stock not tracked, so it never counts toward the 1,000.
- Made by Testers.gs in the Apps Script project (functions testersCheck and testersRun; testersRun skips anyone already done).
  A copy is in google-sheet/Testers.gs locally but git-ignored, because it holds home addresses.
- The "teel wait list" app now also has products, orders and draft orders access (app version 3, approved Dec 17).
- When building the "Preorder placed" Flow, skip orders tagged founding-tester (no 25% or buddy credit for them),
  and decide whether they should get the first-month emails.

## Referrals (buddies who preorder: 1 = giveaway entry, 5 = free pouch, 15 = Founding Member)

Needs these in Shopify before going live:
1. Flow "Preorder placed". Trigger: Order paid. Action: Add customer tags:
   `preordered, 25-off-earned, {% for a in order.customAttributes %}{% if a.key == "Referral code" %}ref-{{ a.value }},{% endif %}{% if a.key == "Referred by" %}via-{{ a.value }},{% endif %}{% endfor %}`
2. Flow "Preorder canceled". Trigger: Order canceled. Action: Remove customer tags: the same list without ref-.
3. Order confirmation email: add the buyer's link, drinkteel.com/?my=CODE, from the "Referral code" order attribute.

Then deploy google-sheet/Code.gs as a new version and run setupReferrals once. How counting works is at the top
of Code.gs. People check progress with "See your rewards" or drinkteel.com/?my=CODE. The giveaway has its own
rules page (rules.html; drafted, not lawyer-reviewed) with a free email entry: those entries are by hand, so tag
them referral-1-giveaway in Shopify or keep a list for the drawing.

Payment logos (`assets/pay.svg`, under the order and checkout buttons) match what's on in Shopify > Settings > Payments (Dec 17, 2026). If you turn a method on or off there, update the picture and its alt text.
