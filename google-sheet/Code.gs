/**
 * teel. wait list -> Google Sheet + Shopify
 *
 * The signup forms on drinkteel.com send each signup here. This script:
 *   1. adds it as a new row in the first tab of the sheet it's attached to
 *      ("teel. wait list signups"), and then
 *   2. adds the person to Shopify as a customer (first/last name, email, phone) tagged "wait-list" and "founding-list",
 *      with their Instagram handle (if given) in the customer note and an "instagram" tag,
 *      with email marketing consent, and text marketing consent if they checked the box.
 *      If they're already a Shopify customer, it adds the tags to that customer instead.
 *      The result ("created", "updated", or an error) goes in the row's Shopify column.
 * The sheet row is always saved first, so a Shopify problem never loses a signup.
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
               'Form', 'Page', 'Referrer', 'UTM source', 'UTM medium', 'UTM campaign', 'Device', 'Shopify'];
var SHOPIFY_COLUMN = 16;
var SHOPIFY_API_VERSION = '2026-04';
var SHOPIFY_TAGS = ['wait-list', 'founding-list'];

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

  // 1) Save the row first, so nothing is lost if Shopify has a problem.
  var sheet, row;
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    sheet = sheet_();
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
      'sending...'
    ]);
    row = sheet.getLastRow();
  } finally {
    lock.releaseLock();
  }

  // 2) Then add or update the customer in Shopify, and note the result in the row.
  var result;
  try {
    result = toShopify_(first, last, email, phone, insta, texts === 'Yes');
  } catch (err) {
    result = 'error: ' + String((err && err.message) || err).slice(0, 200);
  }
  try { sheet.getRange(row, SHOPIFY_COLUMN).setValue(result); } catch (err) {}

  return reply_(true, result);
}

// Opening the Web app URL in a browser shows this, which is an easy way to check it's live.
function doGet() {
  return ContentService.createTextOutput('teel. wait list is connected.');
}

// Run this once from the editor after adding the Shopify script properties.
function testShopify() {
  var s = shopifySettings_();
  if (!s) throw new Error('Add SHOPIFY_STORE, SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET in Script Properties first.');
  var data = gql_(s, '{ shop { name } }');
  Logger.log('Connected to Shopify store: ' + data.shop.name);
}

/* ---------- Shopify ---------- */

function toShopify_(first, last, email, phone, insta, textsOk) {
  var s = shopifySettings_();
  if (!s) return 'off (no Shopify settings)';

  var now = new Date().toISOString();
  var e164 = phone ? e164_(phone) : '';
  var emailConsent = { marketingState: 'SUBSCRIBED', marketingOptInLevel: 'SINGLE_OPT_IN', consentUpdatedAt: now };
  var smsConsent = { marketingState: 'SUBSCRIBED', marketingOptInLevel: 'SINGLE_OPT_IN', consentUpdatedAt: now };

  var tags = insta ? SHOPIFY_TAGS.concat(['instagram']) : SHOPIFY_TAGS;
  var input = { tags: tags };
  if (insta) input.note = 'Instagram: ' + insta;
  if (first) input.firstName = first;
  if (last) input.lastName = last;
  if (email) { input.email = email; input.emailMarketingConsent = emailConsent; }
  if (e164) { input.phone = e164; if (textsOk) input.smsMarketingConsent = smsConsent; }

  var created = gql_(s,
    'mutation($input: CustomerInput!) { customerCreate(input: $input) { customer { id } userErrors { field message } } }',
    { input: input }).customerCreate;
  if (created.customer) return 'created';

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
  return 'updated (already a customer)';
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

function reply_(ok, shopify) {
  var out = { ok: ok };
  if (shopify) out.shopify = shopify;
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
