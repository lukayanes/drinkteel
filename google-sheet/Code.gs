/**
 * teel. wait list -> Google Sheet
 *
 * The signup forms on drinkteel.com send each signup here, and this script adds it as a
 * new row in the first tab of the sheet it's attached to ("teel. wait list signups").
 *
 * Setup (once):
 *   1. Open the sheet, then Extensions > Apps Script.
 *   2. Replace everything in Code.gs with this file and click Save.
 *   3. Deploy > New deployment > type "Web app".
 *        Execute as: Me    Who has access: Anyone
 *   4. Click Deploy, approve the access prompt, and copy the Web app URL
 *      (it ends in /exec). That URL goes in assets/config.js on the site.
 *
 * If you change this script later: Deploy > Manage deployments > edit (pencil) >
 * Version: New version > Deploy. The URL stays the same.
 *
 * No passwords or keys live here. The sheet itself stays private to you; this script
 * can only add rows to it.
 */

var HEADERS = ['Signed up', 'Email', 'Phone', 'Text consent', 'Consent wording shown', 'Form',
               'Page', 'Referrer', 'UTM source', 'UTM medium', 'UTM campaign', 'Device'];

function doPost(e) {
  var p = (e && e.parameter) || {};

  // Hidden "company" field: people never see it, bots fill it in. Drop those quietly.
  if (p.company) return reply_(true);

  var email = clip_(p.email, 254).toLowerCase();
  var phone = clip_(p.phone, 32);
  var digits = phone.replace(/\D/g, '');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) email = '';
  if (digits.length < 8 || digits.length > 15) phone = '';
  if (!email && !phone) return reply_(false);

  var texts = (p.sms === 'yes' && phone) ? 'Yes' : 'No';

  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sheet = sheet_();
    sheet.appendRow([
      new Date(),
      safe_(email),
      phone ? "'" + phone : '',            // keep phone numbers as text, never as numbers
      texts,
      texts === 'Yes' ? safe_(clip_(p.consent_text, 600)) : '',
      safe_(clip_(p.form, 40)),
      safe_(clip_(p.page, 300)),
      safe_(clip_(p.referrer, 300)),
      safe_(clip_(p.utm_source, 100)),
      safe_(clip_(p.utm_medium, 100)),
      safe_(clip_(p.utm_campaign, 100)),
      safe_(clip_(p.ua, 300))
    ]);
  } finally {
    lock.releaseLock();
  }
  return reply_(true);
}

// Opening the Web app URL in a browser shows this, which is an easy way to check it's live.
function doGet() {
  return ContentService.createTextOutput('teel. wait list is connected.');
}

function sheet_() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(HEADERS);
    sheet.setFrozenRows(1);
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

function reply_(ok) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok }))
    .setMimeType(ContentService.MimeType.JSON);
}
