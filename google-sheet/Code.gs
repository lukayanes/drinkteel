/**
 * teel. wait list -> Google Sheet + Shopify
 *
 * The signup forms on drinkteel.com send each signup here. This script:
 *   1. adds it as a new row in the first tab of the sheet it's attached to
 *      ("teel. wait list signups"), and then
 *   2. adds the person to Shopify as a customer (first/last name, email, phone) tagged "wait-list" and "25-off-eligible",
 *      with their Instagram handle (if given) in the customer note and an "instagram" tag,
 *      with email marketing consent, and text marketing consent if they checked the box.
 *      If they're already a Shopify customer, it adds the tags to that customer instead.
 *      The result ("created", "updated", or an error) goes in the row's Shopify column.
 * The sheet row is always saved first, so a Shopify problem never loses a signup.
 * Someone who signs up twice stays on one row (see Duplicates below).
 *
 * Referrals (1 buddy = entered in the giveaway, 5 = free pouch, 15 = Founding Member; see TIERS below):
 *   A buddy counts when he PREORDERS through someone's link. Checkout saves two notes on each order:
 *   "Referral code" (the buyer's own) and "Referred by". The Shopify Flow "Preorder placed" turns them into
 *   customer tags: preordered, 25-off-earned, ref-CODE (their own link) and via-CODE (whose link they used).
 *   "Preorder canceled" takes preordered, 25-off-earned and via-CODE off again.
 *   countPreorders runs every 15 minutes, counts each person's buddies (one per customer, never themselves)
 *   and updates their Shopify tags (referrer, referrals-N, the tag of every tier reached) and Referral fields.
 *   hello@drinkteel.com gets an email when someone reaches 5 or 15. The person gets one from Shopify at 1, 5 and 15
 *   buddies and when they're one away from 5 and 15 (Flows on the "Referral" segments; designs in google-sheet/emails/).
 *   Buddies who confirmed their email back when the wait list was free still count for whoever brought them.
 *   drinkteel.com/?my=CODE shows a person their own progress (doGet ?progress=CODE returns only the count).
 *   After deploying, run "setupReferrals" once: it adds the Shopify fields and segments, swaps the old tags
 *   for the new ones, starts the 15-minute check, and fills everything in. Safe to run again any time.
 *
 * First-time setup:
 *   1. Open the sheet, then Extensions > Apps Script.
 *   2. Replace everything in Code.gs with this file and click Save.
 *   3. Deploy > New deployment > type "Web app".  Execute as: Me   Who has access: Anyone
 *   4. Click Deploy, approve the access prompt, and copy the Web app URL (ends in /exec).
 *      That URL goes in assets/config.js on the site.
 *
 * Shopify setup (Project Settings, the gear icon > Script Properties > Add script property):
 *   SHOPIFY_STORE          whd8ic-a4.myshopify.com
 *   SHOPIFY_CLIENT_ID      Client ID of the Dev Dashboard app (Settings > Credentials)
 *   SHOPIFY_CLIENT_SECRET  Client secret of that app
 * Then pick "testShopify" in the function menu at the top of the editor and click Run.
 * The log should say "Connected to Shopify store: ...". Leave these blank to skip Shopify.
 *
 * After changing this script: Deploy > Manage deployments > edit (pencil) >
 * Version: New version > Deploy. The URL stays the same.
 *
 * The Shopify secret lives only in Script Properties, never in this file or on the site.
 */

var HEADERS = ['Signed up', 'First name', 'Last name', 'Email', 'Phone', 'Instagram', 'Text consent', 'Consent wording shown',
               'Form', 'Page', 'Referrer', 'UTM source', 'UTM medium', 'UTM campaign', 'Device', 'Shopify',
               'Referral code', 'Referred by', 'Confirm token', 'Confirmed', 'Buddies confirmed'];
var SHOPIFY_COLUMN = 16;
// Referral columns (17-21)
var COL = { email: 4, phone: 5, first: 2, code: 17, by: 18, token: 19, confirmed: 20, buddies: 21 };
// Rewards, lowest first. "until" = last moment a new entry counts (Feb 28, 2027, 11:59 pm ET). Keep in step with rules.html.
var TIERS = [
  { at: 1, tag: 'referral-1-giveaway', reward: '1 buddy: giveaway entry', until: new Date('2027-03-01T05:00:00Z') },
  { at: 5, tag: 'referral-5-free-pouch', reward: '5 buddies: free Batch #1 pouch', tell: true },
  { at: 15, tag: 'referral-15-founding-member', reward: '15 buddies: Founding Member (shaker, hat, flavor vote)', tell: true }
];
var SITE = 'https://drinkteel.com/';
var CODE_RE = /^[A-HJ-NP-Z2-9]{6}$/;
var SHOPIFY_API_VERSION = '2026-04';
// The 25% for life offer and the referral rewards are separate things, and are kept apart in Shopify:
//   25-off-eligible            everyone who signed up for updates. They get 25% off for life if they preorder.
//   25-off-earned              preordered from Batch #1 (added by the Shopify Flow "Preorder placed").
//   referral-1/-5/-15-...      earned by bringing buddies who preorder (TIERS above).
var SHOPIFY_TAGS = ['wait-list', '25-off-eligible'];
var OLD_TAGS = { 'founding-list': '25-off-eligible', 'free-pouch': 'referral-5-free-pouch' };   // setupReferrals swaps these

function doPost(e) {
  var p = (e && e.parameter) || {};

  // Hidden "company" field: people never see it, bots fill it in. Drop those quietly.
  if (p.company) return reply_(true);

  var first = clip_(p.first_name, 60).replace(/\s+/g, ' ');
  var last = clip_(p.last_name, 60).replace(/\s+/g, ' ');
  var email = clip_(p.email, 254).toLowerCase();
  var phone = clip_(p.phone, 32);
  var digits = phone.replace(/\D/g, '');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) email = '';
  if (digits.length < 8 || digits.length > 15) phone = '';
  var insta = clip_(p.instagram, 80).replace(/^(https?:\/\/)?(www\.)?instagram\.com\//i, '').replace(/^@+/, '').replace(/[\/?#].*$/, '');
  insta = /^[A-Za-z0-9._]{1,30}$/.test(insta) ? '@' + insta : '';
  if (!email && !phone && !insta) return reply_(false);

  var texts = (p.sms === 'yes' && phone) ? 'Yes' : 'No';
  var code = clip_(p.ref_code, 6).toUpperCase();
  if (!CODE_RE.test(code)) code = '';
  var by = clip_(p.referred_by, 6).toUpperCase();
  if (!CODE_RE.test(by) || by === code) by = '';

  var person = [];                         // just enough of a row to look this signup up again
  person[COL.email - 1] = email; person[COL.phone - 1] = phone; person[5] = insta;

  // 1) Save the row first, so nothing is lost if Shopify has a problem.
  var sheet, token = '', referrer = null;
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    sheet = sheet_();
    var data = sheet.getLastRow() > 1 ? sheet.getRange(2, 1, sheet.getLastRow() - 1, HEADERS.length).getValues() : [];
    if (code && data.some(function (r) { return hasCode_(r, code); })) code = '';   // already taken
    if (by) {
      referrer = data.filter(function (r) { return hasCode_(r, by); })[0] || null;
      var seen = data.some(function (r) { return same_(r, person); });
      var self = referrer && (same_(referrer, person) || (digits && tel_(referrer[COL.phone - 1]) === tel_(digits)));
      if (!referrer || self) by = '';
      // A buddy counts only if he's new to the list, once he confirms his email.
      if (by && email && !seen) token = Utilities.getUuid().replace(/-/g, '');
    }
    sheet.appendRow([
      new Date(),
      safe_(first),
      safe_(last),
      safe_(email),
      phone ? "'" + phone : '',            // keep phone numbers as text, never as numbers
      insta,
      texts,
      texts === 'Yes' ? safe_(clip_(p.consent_text, 600)) : '',
      safe_(clip_(p.form, 40)),
      safe_(clip_(p.page, 300)),
      safe_(clip_(p.referrer, 300)),
      safe_(clip_(p.utm_source, 100)),
      safe_(clip_(p.utm_medium, 100)),
      safe_(clip_(p.utm_campaign, 100)),
      safe_(clip_(p.ua, 300)),
      'sending...',
      code, by, token, '', ''
    ]);
    // Already on the list? Fold this signup into his first row. If that ever fails, the signup stays as its own row.
    try { SpreadsheetApp.flush(); dedupe_(sheet); } catch (err) { Logger.log('dedupe: ' + err); }
  } finally {
    lock.releaseLock();
  }

  // 2) Then add or update the customer in Shopify, and note the result in the row.
  var result;
  try {
    result = toShopify_(first, last, email, phone, insta, texts === 'Yes', code,
      by && referrer ? [referrer[COL.first - 1], referrer[2]].join(' ').trim() + ' (' + by + ')' : '');
  } catch (err) {
    result = 'error: ' + String((err && err.message) || err).slice(0, 200);
  }
  try { setFor_(person, SHOPIFY_COLUMN, result); } catch (err) {}

  // 3) Referred buddy with a new email: ask him to confirm it, so the referral counts.
  if (token) {
    try { sendConfirm_(email, first, String(referrer[COL.first - 1] || ''), token); }
    catch (err) { try { setFor_(person, COL.confirmed, 'email error: ' + String(err.message || err).slice(0, 120)); } catch (e2) {} }
  }

  return reply_(true, result);
}

// drinkteel.com/?confirm=TOKEN calls this with the token from the confirm email.
// Opening the Web app URL with nothing after it shows a short "connected" message.
function doGet(e) {
  var mine = clip_((e && e.parameter && e.parameter.progress) || '', 6).toUpperCase();
  if (mine) return json_(progress_(mine));
  var t = clip_((e && e.parameter && e.parameter.confirm) || '', 64);
  if (!t) return ContentService.createTextOutput('teel. wait list is connected.');
  return json_(confirm_(t));
}

// How many buddies a referral code has. Returns the number only, never names or emails.
function progress_(code) {
  if (!CODE_RE.test(code)) return { ok: false };
  var s = shopifySettings_(), person = s && byCode_(s, code);
  if (!person) return { ok: false, status: 'none' };
  return { ok: true, buddies: countBuddies_(s, person, sheetRows_()) };
}

function sheetRows_() {
  var sheet = sheet_();
  return sheet.getLastRow() > 1 ? sheet.getRange(2, 1, sheet.getLastRow() - 1, HEADERS.length).getValues() : [];
}

// Buddies who preordered through any of this person's links, plus the ones who confirmed their email on the
// free wait list. Each buddy counts once, even if he did both.
function countBuddies_(s, person, rows) {
  var codes = person.tags.filter(function (t) { return /^ref-/.test(t); }).map(function (t) { return t.slice(4); });
  if (!codes.length) return 0;
  var mine = String(person.email || '').toLowerCase(), seen = {};
  rows.forEach(function (r) {
    var email = String(r[COL.email - 1]).toLowerCase();
    if (codes.indexOf(r[COL.by - 1]) >= 0 && r[COL.confirmed - 1] instanceof Date && email && email !== mine) seen[email] = true;
  });
  codes.forEach(function (c) {
    customers_(s, "tag:'via-" + c + "'").forEach(function (b) {
      if (b.id !== person.id && b.tags.indexOf('preordered') >= 0) seen[String(b.email || b.id).toLowerCase()] = true;
    });
  });
  return Object.keys(seen).length;
}

function byCode_(s, code) {
  return customers_(s, "tag:'ref-" + code + "'")[0] || null;
}

// Every customer matching a search, 250 at a time.
function customers_(s, query) {
  var out = [], after = null;
  do {
    var page = gql_(s, 'query($q: String!, $after: String) { customers(first: 250, query: $q, after: $after) { ' +
      'nodes { id firstName lastName email phone tags discount: metafield(namespace: "custom", key: "discount_25_for_life") { value } } pageInfo { hasNextPage endCursor } } }',
      { q: query, after: after }).customers;
    out = out.concat(page.nodes);
    after = page.pageInfo.hasNextPage ? page.pageInfo.endCursor : null;
  } while (after);
  return out;
}

// Runs every 15 minutes (setupReferrals starts it): updates everyone whose buddies preordered or canceled.
function countPreorders() {
  var s = shopifySettings_();
  if (!s) return;
  var rows = sheetRows_(), codes = {}, done = {}, buyers = customers_(s, 'tag:preordered');
  buyers.forEach(function (b) {
    var via = '';
    b.tags.forEach(function (t) { if (/^via-/.test(t)) { via = t.slice(4); codes[via] = true; } });
    if (b.discount && b.discount.value === EARNED_25) return;
    var own = b.tags.filter(function (t) { return /^ref-/.test(t); })[0], from = via && byCode_(s, via);
    try { setFields_(s, b.id, { discount_25_for_life: EARNED_25, referral_link: own ? SITE + '?ref=' + own.slice(4) : '', referred_by: from ? name_(from) + ' (' + via + ')' : '' }); }
    catch (err) { Logger.log(name_(b) + ': ' + err.message); }
  });
  var people = customers_(s, 'tag:referrer');           // includes anyone whose buddies have since canceled
  Object.keys(codes).forEach(function (c) { var p = byCode_(s, c); if (p) people.push(p); });
  people.forEach(function (p) {
    if (done[p.id]) return;
    done[p.id] = true;
    try { reward_(s, p, countBuddies_(s, p, rows), true); }
    catch (err) { Logger.log(name_(p) + ': ' + err.message); }
  });
}

function name_(c) { return [c.firstName, c.lastName].filter(String).join(' ').trim() || c.email || c.phone || 'Someone'; }

// Is this sheet row this Shopify customer?
function samePerson_(row, customer) {
  var email = String(row[COL.email - 1]).toLowerCase(), digits = String(row[COL.phone - 1]).replace(/\D/g, '').slice(-10);
  return !!(email && email === String(customer.email || '').toLowerCase()) ||
         !!(digits && digits === String(customer.phone || '').replace(/\D/g, '').slice(-10));
}

function confirm_(t) {
  if (!/^[a-f0-9]{32}$/.test(t)) return { ok: false, status: 'unknown' };
  var sheet, rows, i, by, buddies = 0, refRow = -1;
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    sheet = sheet_();
    if (sheet.getLastRow() < 2) return { ok: false, status: 'unknown' };
    rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, HEADERS.length).getValues();
    for (i = 0; i < rows.length; i++) if (rows[i][COL.token - 1] === t) break;
    if (i === rows.length) return { ok: false, status: 'unknown' };
    if (rows[i][COL.confirmed - 1] instanceof Date) return { ok: true, status: 'already' };
    sheet.getRange(i + 2, COL.confirmed).setValue(new Date());
    rows[i][COL.confirmed - 1] = new Date();
    by = rows[i][COL.by - 1];
    rows.forEach(function (r, k) { if (refRow < 0 && hasCode_(r, by)) refRow = k; });
    var mine = refRow >= 0 ? codes_(rows[refRow]) : [by];
    rows.forEach(function (r) { if (mine.indexOf(r[COL.by - 1]) >= 0 && r[COL.confirmed - 1] instanceof Date) buddies++; });
    if (refRow >= 0) sheet.getRange(refRow + 2, COL.buddies).setValue(buddies);
  } finally {
    lock.releaseLock();
  }
  var s = shopifySettings_();
  if (s && by) {
    try { var p = byCode_(s, by); if (p) reward_(s, p, countBuddies_(s, p, rows), true); }
    catch (err) { tell_('Referral not saved in Shopify', 'Code ' + by + ': ' + String((err && err.message) || err).slice(0, 200) + '\n\nTo fix it, open the script and run setupReferrals.'); }
  }
  return { ok: true, status: 'confirmed' };
}

function tell_(subject, body) {
  try { MailApp.sendEmail({ to: 'hello@drinkteel.com', name: 'teel. wait list', subject: subject, body: body }); } catch (err) {}
}

var CONFIRM_HTML = "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta name=\"color-scheme\" content=\"light only\"><meta name=\"supported-color-schemes\" content=\"light\"><title>Confirm your email for teel.<\/title>\n<style>@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap');body{margin:0;padding:0}a{color:#1F6384}<\/style><\/head>\n<body style=\"margin:0;padding:0;background:#F3EBD3\"><div style=\"display:none;max-height:0;overflow:hidden\">One tap and you count.&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;<\/div>\n<table role=\"presentation\" width=\"100%\" cellpadding=\"0\" cellspacing=\"0\" bgcolor=\"#F3EBD3\"><tr><td align=\"center\"><table role=\"presentation\" width=\"600\" cellpadding=\"0\" cellspacing=\"0\" style=\"width:100%;max-width:600px\">\n<tr><td align=\"center\" bgcolor=\"#173A4C\" style=\"background:#173A4C;padding:12px 16px;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><p style=\"margin:0;font-size:13px;line-height:1.4;font-weight:800;letter-spacing:.06em;color:#F2D43D\">BATCH #1 PREORDERS OPEN SOON<\/p><\/td><\/tr>\n<tr><td align=\"center\" bgcolor=\"#FFFFFF\" style=\"background:#FFFFFF;padding:24px 20px 8px;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><a href=\"https://drinkteel.com/\"><img src=\"https://drinkteel.com/assets/email/logo.png\" alt=\"teel.\" width=\"150\" height=\"66\" style=\"display:block;width:100%;max-width:150px;height:auto;border:0;\"><\/a><\/td><\/tr>\n<tr><td align=\"center\" bgcolor=\"#FFFFFF\" style=\"background:#FFFFFF;padding:0;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><img src=\"https://drinkteel.com/assets/email/h-confirm.png\" alt=\"One tap, and you count.\" width=\"600\" style=\"display:block;width:100%;max-width:600px;height:auto;border:0;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:34px;line-height:1.2;font-weight:bold;color:#1F6384;text-align:center\"><\/td><\/tr>\n<tr><td align=\"center\" bgcolor=\"#FFFFFF\" style=\"background:#FFFFFF;padding:6px 40px 0;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><p style=\"margin:0;font-size:17px;line-height:1.55;font-weight:600;color:#36464F\">WHO. Confirm your email so it counts.<\/p><\/td><\/tr>\n<tr><td align=\"center\" bgcolor=\"#FFFFFF\" style=\"background:#FFFFFF;padding:20px 40px 34px;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><a href=\"LINK\" style=\"display:block;max-width:380px;margin:0 auto;background:#F2D43D;color:#173A4C;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:17px;line-height:1.2;font-weight:800;text-decoration:none;text-align:center;padding:17px 20px;border-radius:999px;border:2px solid #173A4C;border-right-width:5px;border-bottom-width:6px\">Confirm my email<\/a><\/td><\/tr>\n<tr><td align=\"center\" bgcolor=\"#1F6384\" style=\"background:#1F6384;padding:16px 12px;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><p style=\"margin:0;font-size:15px;line-height:1.5;font-weight:800;letter-spacing:.03em;color:#FFFFFF\"><span style=\"color:#F2D43D\">8G FIBER<\/span> &nbsp;|&nbsp; 5G CANE SUGAR &nbsp;|&nbsp; <span style=\"color:#F2D43D\">MADE FOR MEN<\/span><\/p><\/td><\/tr>\n<tr><td align=\"center\" bgcolor=\"#173A4C\" style=\"background:#173A4C;padding:26px 40px 30px;font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif\"><a href=\"https://drinkteel.com/\"><img src=\"https://drinkteel.com/assets/email/logo-foot.png\" alt=\"teel.\" width=\"150\" height=\"66\" style=\"display:block;width:100%;max-width:150px;height:auto;border:0;margin:10px auto 8px\"><\/a><p style=\"margin:0 0 16px;font-size:15px;font-weight:700\"><a href=\"https://instagram.com/drinkteel\" style=\"color:#F2D43D;text-decoration:none\">Instagram<\/a> <span style=\"color:#F3EBD3\">&nbsp;&middot;&nbsp;<\/span> <a href=\"https://www.tiktok.com/@drinkteel\" style=\"color:#F2D43D;text-decoration:none\">TikTok<\/a><\/p><p style=\"margin:0 0 14px;font-size:12px;line-height:1.6;font-weight:500;color:#F3EBD3;margin:0\">Teel Nutrition LLC<br>260 1st Ave S, Ste 200 #120, St. Petersburg, FL 33701<br>Didn't sign up? Ignore this email.<\/p><\/td><\/tr>\n<\/table><\/td><\/tr><\/table><\/body><\/html>";   // written by emails/build.py

function sendConfirm_(email, first, refFirst, t) {
  var link = SITE + '?confirm=' + t;
  var who = refFirst ? esc_(refFirst) + ' invited you to' : 'You joined';
  var html = CONFIRM_HTML.split('WHO').join(who + ' the teel. list').split('"LINK"').join('"' + link + '"');
  MailApp.sendEmail({
    to: email, name: 'teel.', replyTo: 'hello@drinkteel.com',
    subject: 'Confirm your email for teel.',
    body: 'Confirm your email for the teel. wait list: ' + link,
    htmlBody: html
  });
}

function esc_(v) {
  return String(v).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
}

// Run this once from the editor after adding the Shopify script properties.
function testShopify() {
  var s = shopifySettings_();
  if (!s) throw new Error('Add SHOPIFY_STORE, SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET in Script Properties first.');
  var data = gql_(s, '{ shop { name } }');
  Logger.log('Connected to Shopify store: ' + data.shop.name);
}

/* ---------- Shopify ---------- */

function toShopify_(first, last, email, phone, insta, textsOk, code, referredBy) {
  var s = shopifySettings_();
  if (!s) return 'off (no Shopify settings)';

  var now = new Date().toISOString();
  var e164 = phone ? e164_(phone) : '';
  var emailConsent = { marketingState: 'SUBSCRIBED', marketingOptInLevel: 'SINGLE_OPT_IN', consentUpdatedAt: now };
  var smsConsent = { marketingState: 'SUBSCRIBED', marketingOptInLevel: 'SINGLE_OPT_IN', consentUpdatedAt: now };

  var tags = insta ? SHOPIFY_TAGS.concat(['instagram']) : SHOPIFY_TAGS.slice();
  if (code) tags.push('ref-' + code);
  var input = { tags: tags };
  if (insta) input.note = 'Instagram: ' + insta;
  if (first) input.firstName = first;
  if (last) input.lastName = last;
  if (email) { input.email = email; input.emailMarketingConsent = emailConsent; }
  if (e164) { input.phone = e164; if (textsOk) input.smsMarketingConsent = smsConsent; }

  var created = gql_(s,
    'mutation($input: CustomerInput!) { customerCreate(input: $input) { customer { id } userErrors { field message } } }',
    { input: input }).customerCreate;
  if (created.customer) {
    return 'created' + trySetFields_(s, created.customer.id, code, referredBy);
  }

  // Already a customer (same email or phone): find them and update instead.
  var id = findCustomer_(s, email ? 'email:' + email : '') || findCustomer_(s, e164 ? 'phone:' + e164 : '');
  if (!id) {
    return 'error: ' + created.userErrors.map(function (u) { return u.message; }).join('; ');
  }
  gql_(s, 'mutation($id: ID!, $tags: [String!]!) { tagsAdd(id: $id, tags: $tags) { userErrors { message } } }',
    { id: id, tags: tags });
  if (first || last) {
    var names = { id: id };
    if (first) names.firstName = first;
    if (last) names.lastName = last;
    try {
      gql_(s, 'mutation($input: CustomerInput!) { customerUpdate(input: $input) { userErrors { message } } }', { input: names });
    } catch (err) {}
  }
  if (email) {
    gql_(s, 'mutation($i: CustomerEmailMarketingConsentUpdateInput!) { customerEmailMarketingConsentUpdate(input: $i) { userErrors { message } } }',
      { i: { customerId: id, emailMarketingConsent: emailConsent } });
  }
  if (e164 && textsOk) {
    // Give them the phone number first if their customer record doesn't have one yet.
    try {
      gql_(s, 'mutation($input: CustomerInput!) { customerUpdate(input: $input) { userErrors { message } } }',
        { input: { id: id, phone: e164 } });
    } catch (err) {}
    gql_(s, 'mutation($i: CustomerSmsMarketingConsentUpdateInput!) { customerSmsMarketingConsentUpdate(input: $i) { userErrors { message } } }',
      { i: { customerId: id, smsMarketingConsent: smsConsent } });
  }
  // Someone who joins again keeps the link and "referred by" they already have.
  var have = gql_(s, 'query($id: ID!) { customer(id: $id) { link: metafield(namespace: "custom", key: "referral_link") { value } } }', { id: id }).customer;
  return 'updated (already a customer)' + (have && have.link ? '' : trySetFields_(s, id, code, referredBy));
}

// Brings one person's Shopify tags ("referrer", "referrals-N", each tier reached) and Referral fields up to date.
// Does nothing if they already are. A tier comes off again if canceled orders take them back below it.
function reward_(s, person, n, tell) {
  var tags = person.tags, now = new Date(), want = [], reward = 'None yet', fresh = [];
  if (n > 0) want.push('referrer', 'referrals-' + n);
  TIERS.forEach(function (t) {
    var has = tags.indexOf(t.tag) >= 0;                 // already entered before the deadline: stays entered
    if (n < t.at || (t.until && now >= t.until && !has)) return;
    want.push(t.tag);
    reward = t.reward;
    if (!has) fresh.push(t);
  });
  var add = want.filter(function (t) { return tags.indexOf(t) < 0; });
  var tiers = TIERS.map(function (t) { return t.tag; });
  var drop = tags.filter(function (t) { return (t === 'referrer' || /^referrals-\d+$/.test(t) || tiers.indexOf(t) >= 0) && want.indexOf(t) < 0; });
  if (!add.length && !drop.length) return;
  if (add.length) check_(gql_(s, 'mutation($id: ID!, $tags: [String!]!) { tagsAdd(id: $id, tags: $tags) { userErrors { message } } }', { id: person.id, tags: add }).tagsAdd);
  if (drop.length) check_(gql_(s, 'mutation($id: ID!, $tags: [String!]!) { tagsRemove(id: $id, tags: $tags) { userErrors { message } } }', { id: person.id, tags: drop }).tagsRemove);
  setFields_(s, person.id, { referral_buddies: String(n), referral_reward: reward });
  if (tell) fresh.forEach(function (t) {
    if (t.tell) tell_('Referral reward earned, ' + t.reward + ': ' + name_(person),
      name_(person) + ' (' + (person.email || person.phone) + ') now has ' + n + ' buddies. Shopify tag: ' + t.tag + '.');
  });
}

// The fields shown on each customer's page in Shopify.
var FIELDS = [
  { key: 'discount_25_for_life', name: '25% off for life', type: 'single_line_text_field' },
  { key: 'referral_buddies', name: 'Referral: buddies', type: 'number_integer' },
  { key: 'referral_reward', name: 'Referral: reward earned', type: 'single_line_text_field' },
  { key: 'referral_link', name: 'Referral: their link', type: 'url' },
  { key: 'referred_by', name: 'Referral: referred by', type: 'single_line_text_field' }
];
var ELIGIBLE_25 = 'Eligible: earns it by preordering';
var EARNED_25 = 'Earned: preordered from Batch #1';

// Customer segments, one per group. "was" = the segment's name before, so it's renamed instead of duplicated.
var SEGMENTS = [
  { name: '25% for life: eligible, not earned yet', query: "customer_tags CONTAINS '25-off-eligible' AND customer_tags NOT CONTAINS '25-off-earned'" },
  { name: '25% for life: earned (preordered Batch #1)', query: "customer_tags CONTAINS '25-off-earned'" },
  { name: 'Referral reward: 1 buddy, giveaway entry', query: "customer_tags CONTAINS 'referral-1-giveaway'" },
  { name: 'Referral nudge: 4 buddies, one away from a free pouch', query: "customer_tags CONTAINS 'referrals-4' AND customer_tags NOT CONTAINS 'referral-5-free-pouch'" },
  { name: 'Referral nudge: 14 buddies, one away from Founding Member', query: "customer_tags CONTAINS 'referrals-14' AND customer_tags NOT CONTAINS 'referral-15-founding-member'" },
  { name: 'Referral reward: 5 buddies, free pouch', query: "customer_tags CONTAINS 'referral-5-free-pouch'", was: 'Free pouch earned (5 referrals)' },
  { name: 'Referral reward: 15 buddies, Founding Member', query: "customer_tags CONTAINS 'referral-15-founding-member'" }
];

function setupSegments_(s) {
  var have = gql_(s, '{ segments(first: 250) { nodes { id name query } } }').segments.nodes;
  SEGMENTS.forEach(function (g) {
    try {
      var now = have.filter(function (h) { return h.name === g.name; })[0] || have.filter(function (h) { return g.was && h.name === g.was; })[0];
      if (!now) check_(gql_(s, 'mutation($n: String!, $q: String!) { segmentCreate(name: $n, query: $q) { userErrors { message } } }', { n: g.name, q: g.query }).segmentCreate);
      else if (now.name !== g.name || now.query !== g.query) check_(gql_(s, 'mutation($id: ID!, $n: String!, $q: String!) { segmentUpdate(id: $id, name: $n, query: $q) { userErrors { message } } }', { id: now.id, n: g.name, q: g.query }).segmentUpdate);
      Logger.log('Segment ready: ' + g.name);
    } catch (err) { Logger.log('Segment "' + g.name + '": ' + err.message); }
  });
}

function setFields_(s, id, values) {
  var list = FIELDS.filter(function (f) { return values[f.key]; }).map(function (f) {
    return { ownerId: id, namespace: 'custom', key: f.key, type: f.type, value: values[f.key] };
  });
  if (list.length) check_(gql_(s, 'mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { userErrors { message } } }', { m: list }).metafieldsSet);
}

// At signup, a problem with these fields shouldn't make the whole signup look failed: just note it.
function trySetFields_(s, id, code, referredBy) {
  try { setFields_(s, id, { referral_link: code ? SITE + '?ref=' + code : '', referred_by: referredBy, discount_25_for_life: ELIGIBLE_25 }); return ''; }
  catch (err) { return ' (referral fields: ' + String(err.message || err).slice(0, 120) + ')'; }
}

function check_(result) {
  var errs = (result && result.userErrors) || [];
  if (errs.length) throw new Error(errs.map(function (u) { return u.message; }).join('; '));
}

// Run once from the editor after deploying (safe to repeat): adds the fields and segments to Shopify,
// then recounts every referral and updates each customer.
function setupReferrals() {
  var s = shopifySettings_();
  if (!s) throw new Error('Add the Shopify script properties first.');
  FIELDS.forEach(function (f) {
    var out = gql_(s, 'mutation($d: MetafieldDefinitionInput!) { metafieldDefinitionCreate(definition: $d) { userErrors { code message } } }',
      { d: { name: f.name, namespace: 'custom', key: f.key, type: f.type, ownerType: 'CUSTOMER', pin: true } }).metafieldDefinitionCreate;
    var errs = out.userErrors.filter(function (u) { return u.code !== 'TAKEN'; });
    Logger.log(f.name + ': ' + (errs.length ? errs[0].message : 'ready'));
  });
  setupSegments_(s);
  if (!ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() === 'countPreorders'; })) {
    ScriptApp.newTrigger('countPreorders').timeBased().everyMinutes(15).create();
  }
  var rows = sheetRows_(), names = {}, ok = 0;
  rows.forEach(function (r) { codes_(r).forEach(function (c) { names[c] = [r[COL.first - 1], r[2]].join(' ').trim() + ' (' + c + ')'; }); });
  customers_(s, 'tag:wait-list').forEach(function (c) {
    try {
      var old = c.tags.filter(function (t) { return OLD_TAGS[t]; });
      if (old.length) {
        var swap = old.map(function (t) { return OLD_TAGS[t]; });
        check_(gql_(s, 'mutation($id: ID!, $tags: [String!]!) { tagsAdd(id: $id, tags: $tags) { userErrors { message } } }', { id: c.id, tags: swap }).tagsAdd);
        check_(gql_(s, 'mutation($id: ID!, $tags: [String!]!) { tagsRemove(id: $id, tags: $tags) { userErrors { message } } }', { id: c.id, tags: old }).tagsRemove);
        c.tags = c.tags.filter(function (t) { return !OLD_TAGS[t]; }).concat(swap);
      }
      var row = rows.filter(function (r) { return r[COL.by - 1] && samePerson_(r, c); })[0], own = c.tags.filter(function (t) { return /^ref-/.test(t); })[0];
      setFields_(s, c.id, { referral_link: own ? SITE + '?ref=' + own.slice(4) : '', referred_by: row ? names[row[COL.by - 1]] : '',
        discount_25_for_life: c.tags.indexOf('25-off-earned') >= 0 ? EARNED_25 : ELIGIBLE_25 });
      reward_(s, c, countBuddies_(s, c, rows), false);
      ok++;
    } catch (err) { Logger.log(name_(c) + ': ' + err.message); }
  });
  countPreorders();
  Logger.log('Updated ' + ok + ' people in Shopify.');
}

function findCustomer_(s, query) {
  if (!query) return '';
  var nodes = gql_(s, 'query($q: String!) { customers(first: 1, query: $q) { nodes { id } } }', { q: query }).customers.nodes;
  return nodes.length ? nodes[0].id : '';
}

function shopifySettings_() {
  var props = PropertiesService.getScriptProperties();
  var store = (props.getProperty('SHOPIFY_STORE') || '').trim().replace(/^https?:\/\//, '').replace(/\/.*$/, '');
  var id = (props.getProperty('SHOPIFY_CLIENT_ID') || '').trim();
  var secret = (props.getProperty('SHOPIFY_CLIENT_SECRET') || '').trim();
  return (store && id && secret) ? { store: store, id: id, secret: secret } : null;
}

// Dev Dashboard apps get a token from the client credentials grant. It lasts 24 hours;
// we keep it for about 6 hours (the longest Apps Script's cache allows) and then ask again.
function token_(s) {
  var cache = CacheService.getScriptCache();
  var cached = cache.get('shopify_token');
  if (cached) return cached;
  var res = UrlFetchApp.fetch('https://' + s.store + '/admin/oauth/access_token', {
    method: 'post',
    payload: { grant_type: 'client_credentials', client_id: s.id, client_secret: s.secret },
    muteHttpExceptions: true
  });
  var body = parse_(res.getContentText());
  if (!body.access_token) {
    throw new Error('Shopify token ' + res.getResponseCode() + ': ' + (body.error_description || body.error || res.getContentText()).toString().slice(0, 160));
  }
  cache.put('shopify_token', body.access_token, 21000);
  return body.access_token;
}

function gql_(s, query, variables) {
  var res = UrlFetchApp.fetch('https://' + s.store + '/admin/api/' + SHOPIFY_API_VERSION + '/graphql.json', {
    method: 'post',
    contentType: 'application/json',
    headers: { 'X-Shopify-Access-Token': token_(s) },
    payload: JSON.stringify({ query: query, variables: variables || {} }),
    muteHttpExceptions: true
  });
  var code = res.getResponseCode();
  var body = parse_(res.getContentText());
  if (code === 401) CacheService.getScriptCache().remove('shopify_token');
  if (code >= 300 || body.errors) {
    throw new Error('Shopify ' + code + ': ' + JSON.stringify(body.errors || body).slice(0, 180));
  }
  return body.data;
}

// +1 for 10-digit US numbers; numbers typed with + keep their country code.
function e164_(phone) {
  var d = phone.replace(/\D/g, '');
  if (phone.trim().charAt(0) === '+') return '+' + d;
  if (d.length === 10) return '+1' + d;
  if (d.length === 11 && d.charAt(0) === '1') return '+' + d;
  return '';
}

/* ---------- Duplicates ---------- */

// One row per person. Every signup runs this, so a repeat signup is folded into that person's first row:
// blanks get filled in (a new phone, a text consent, another referral code) and the extra row is deleted.
// Same person = same email, or same phone / Instagram as long as the emails don't disagree.
// Pass loose = true (removeDuplicates below) to also match on the same full name.
function dedupe_(sheet, loose, dry) {
  var n = sheet.getLastRow() - 1;
  if (n < 1) return [];
  var rows = sheet.getRange(2, 1, n, HEADERS.length).getValues();
  var before = rows.map(function (r) { return r.slice(); }), keep = [], gone = [], log = [];
  rows.forEach(function (r, i) {
    if (loose && TEST_FORMS.indexOf(r[8]) >= 0) { gone.push(i); log.push('row ' + (i + 2) + ' (' + who_(r) + '): our own test'); return; }
    if (!loose && i < n - 1) { keep.push(i); return; }      // on a signup, only the new last row needs checking
    var same = keep.filter(function (k) { return same_(rows[k], r, loose); });
    if (!same.length) { keep.push(i); return; }
    same.slice(1).concat(i).forEach(function (k) {
      merge_(rows[same[0]], rows[k]);
      gone.push(k);
      log.push('row ' + (k + 2) + ' (' + who_(before[k]) + '): same person as row ' + (same[0] + 2));
    });
    keep = keep.filter(function (k) { return gone.indexOf(k) < 0; });
  });
  if (dry || !gone.length) return log;
  // Fill in the rows we keep before deleting anything.
  keep.forEach(function (k) {
    rows[k].forEach(function (v, c) {
      if (v !== before[k][c]) sheet.getRange(k + 2, c + 1).setValue(c + 1 === COL.phone ? "'" + v : typeof v === 'string' ? safe_(v) : v);
    });
  });
  gone.sort(function (a, b) { return b - a; }).forEach(function (k) { sheet.deleteRow(k + 2); });
  return log;
}

var TEST_FORMS = ['referral test', 'sender test'];

function low_(v) { return String(v == null ? '' : v).trim().toLowerCase(); }
function tel_(v) { return String(v == null ? '' : v).replace(/\D/g, '').replace(/^1(\d{10})$/, '$1'); }
function who_(r) { return [r[1], r[2]].join(' ').trim() + ', ' + (r[COL.email - 1] || r[COL.phone - 1] || r[5]); }
function codes_(r) { return String(r[COL.code - 1] || '').split(/[\s,]+/).filter(String); }   // a merged row can hold several
function hasCode_(r, code) { return codes_(r).indexOf(code) >= 0; }

function same_(a, b, loose) {
  var ea = low_(a[COL.email - 1]), eb = low_(b[COL.email - 1]), pa = tel_(a[COL.phone - 1]), pb = tel_(b[COL.phone - 1]);
  if (ea && ea === eb) return true;
  var name = low_(a[1]) && low_(a[2]) && low_(a[1]) === low_(b[1]) && low_(a[2]) === low_(b[2]);
  var contact = (pa && pa === pb) || (low_(a[5]) && low_(a[5]) === low_(b[5]));
  if (contact) return !(ea && eb) || !!(loose && name);
  return !!(loose && name && !(ea && eb) && !(pa && pb));
}

// Folds row b into row a (the older one).
function merge_(a, b) {
  [1, 2, COL.email - 1, 5].forEach(function (c) { if (!a[c] && b[c]) a[c] = b[c]; });
  var samePhone = !a[COL.phone - 1] || tel_(a[COL.phone - 1]) === tel_(b[COL.phone - 1]);
  if (!a[COL.phone - 1] && b[COL.phone - 1]) a[COL.phone - 1] = b[COL.phone - 1];
  // Text consent belongs to the number it was given for, so the two always move together.
  if (b[6] === 'Yes' && (a[6] !== 'Yes' || !samePhone)) {
    a[COL.phone - 1] = b[COL.phone - 1]; a[6] = 'Yes'; a[7] = b[7];
  }
  a[COL.code - 1] = codes_(a).concat(codes_(b)).filter(function (c, i, all) { return all.indexOf(c) === i; }).join(', ');
  if (!a[COL.by - 1] && b[COL.by - 1] && b[COL.token - 1]) {
    [COL.by, COL.token, COL.confirmed].forEach(function (c) { a[c - 1] = b[c - 1]; });
  }
  if (b[COL.buddies - 1]) a[COL.buddies - 1] = Math.max(Number(a[COL.buddies - 1]) || 0, Number(b[COL.buddies - 1]) || 0);
}

// Writes one cell for a person. Looks the row up again each time, because rows move when a duplicate is deleted.
function setFor_(person, column, value) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sheet = sheet_(), n = sheet.getLastRow() - 1;
    var rows = n > 0 ? sheet.getRange(2, 1, n, HEADERS.length).getValues() : [], at = -1;
    rows.forEach(function (r, i) { if (at < 0 && person[COL.email - 1] && low_(r[COL.email - 1]) === low_(person[COL.email - 1])) at = i; });
    rows.forEach(function (r, i) { if (at < 0 && same_(r, person)) at = i; });
    if (at >= 0) sheet.getRange(at + 2, column).setValue(value);
  } finally { lock.releaseLock(); }
}

// Run from the editor: lists what removeDuplicates would delete, without changing anything.
function previewDuplicates() {
  var log = dedupe_(sheet_(), true, true);
  Logger.log(log.length ? log.join('\n') : 'No duplicates.');
}

// Run from the editor to clean the whole list, also matching on full name. Undo: File > Version history in the sheet.
function removeDuplicates() {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var log = dedupe_(sheet_(), true);
    Logger.log('Removed ' + log.length + '.\n' + log.join('\n'));
  } finally { lock.releaseLock(); }
}

/* ---------- Sheet helpers ---------- */

function sheet_() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(HEADERS);
    sheet.setFrozenRows(1);
    return sheet;
  }
  // Sheets made before names were collected: add the two name columns after "Signed up" once.
  if (sheet.getRange(1, 2).getValue() !== 'First name') {
    sheet.insertColumnsAfter(1, 2);
    sheet.getRange(1, 2, 1, 2).setValues([['First name', 'Last name']]);
  }
  // Sheets made before Instagram was an option: add its column after "Phone" once.
  if (sheet.getRange(1, 6).getValue() !== 'Instagram') {
    sheet.insertColumnsAfter(5, 1);
    sheet.getRange(1, 6).setValue('Instagram');
  }
  if (sheet.getRange(1, SHOPIFY_COLUMN).getValue() === '') {
    sheet.getRange(1, SHOPIFY_COLUMN).setValue('Shopify');
  }
  if (sheet.getRange(1, COL.code).getValue() !== 'Referral code') {
    sheet.getRange(1, COL.code, 1, 5).setValues([HEADERS.slice(COL.code - 1)]);
  }
  return sheet;
}

function clip_(value, max) {
  return String(value == null ? '' : value).trim().slice(0, max);
}

// A value starting with = + - or @ would be read by Sheets as a formula. Store it as text.
function safe_(value) {
  return /^[=+\-@]/.test(value) ? "'" + value : value;
}

function parse_(text) {
  try { return JSON.parse(text || '{}'); } catch (err) { return {}; }
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function reply_(ok, shopify) {
  var out = { ok: ok };
  if (shopify) out.shopify = shopify;
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
