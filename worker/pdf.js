// One-page (rarely two) PDF of a self-assessment result, in the site's sticker style.
import {PDFDocument, StandardFonts, rgb, PDFString} from 'pdf-lib';

const hex = h => rgb(parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255);
const C = {
  ink: hex('#1A1523'), soft: hex('#453B52'), coral: hex('#FF5233'), coralDark: hex('#C23A20'), cream: hex('#FFF6EE'),
  cream2: hex('#FBEEE0'), white: hex('#FFFDF9'), peach: hex('#FFD5A0'), sky: hex('#8FA9DA'), yellow: hex('#FFF1B8'),
  head: hex('#EAB4A8'), fill: hex('#FFEDD9'), good: hex('#E4ECF8'),
};
const BAND = {leak: [C.coral, C.white], patch: [C.peach, C.ink], solid: [C.sky, C.ink], unk: [C.white, C.ink], na: [C.cream2, C.soft]};
const VERDICT_BG = {now: C.fill, diy: C.yellow, good: C.good, nofit: C.cream2};

// The standard PDF fonts only cover WinAnsi. Map the common extras, drop the rest, so no input can crash the build.
const WIN = new Set([...'€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ']);
export function clean(s) {
  return String(s ?? '')
    .replace(/[→⟶➜]/g, '->').replace(/[←]/g, '<-').replace(/[·]/g, '-').replace(/\s+/g, ' ')
    .normalize('NFC')
    .split('').map(ch => { const c = ch.charCodeAt(0); return (c >= 32 && c <= 126) || (c >= 160 && c <= 255) || WIN.has(ch) ? ch : ''; })
    .join('').trim();
}

function wrap(text, font, size, maxW) {
  const words = clean(text).split(' '), lines = [];
  let line = '';
  for (const w of words) {
    const t = line ? line + ' ' + w : w;
    if (font.widthOfTextAtSize(t, size) <= maxW || !line) line = t; else { lines.push(line); line = w; }
  }
  if (line) lines.push(line);
  return lines;
}

export async function buildPdf(result, contact, DATA, dateText) {
  const doc = await PDFDocument.create();
  doc.setTitle('Revenue leak map' + (contact.name ? ' for ' + clean(contact.name) : ''));
  doc.setAuthor('Rudra Trivedi'); doc.setCreator('f1rstword.com');
  const F = {
    reg: await doc.embedFont(StandardFonts.Helvetica), bold: await doc.embedFont(StandardFonts.HelveticaBold),
    serif: await doc.embedFont(StandardFonts.TimesRomanBold),
  };
  const W = 595.28, H = 841.89, M = 44, FOOT = 56, IW = W - M * 2;
  let page, y;

  const text = (t, x, yy, size, font = F.reg, color = C.ink) => page.drawText(clean(t), {x, y: yy, size, font, color});
  const para = (t, x, size, maxW, font = F.reg, color = C.ink, lead = 1.4) => {
    for (const l of wrap(t, font, size, maxW)) { text(l, x, y - size, size, font, color); y -= size * lead; }
  };
  const box = (x, top, w, h, fill, border = C.ink, shadow = 3, bw = 1.5) => {
    if (shadow) page.drawRectangle({x: x + shadow, y: top - h - shadow, width: w, height: h, color: C.ink});
    page.drawRectangle({x, y: top - h, width: w, height: h, color: fill, borderColor: border, borderWidth: bw});
  };
  const link = (x, yy, w, h, url) => {
    const ref = doc.context.register(doc.context.obj({
      Type: 'Annot', Subtype: 'Link', Rect: [x, yy, x + w, yy + h], Border: [0, 0, 0],
      A: {Type: 'Action', S: 'URI', URI: PDFString.of(url)}}));
    page.node.addAnnot(ref);
  };
  const footer = () => {
    page.drawRectangle({x: 0, y: 0, width: W, height: FOOT, color: C.ink});
    const book = 'cal.com/rudra-trivedi-gtm/30min';
    const lead = result.verdict.key === 'now' || result.verdict.key === 'diy' ? 'Want help fixing it? Book 30 min: ' : 'Questions? Book 30 min: ';
    text(lead, M, 32, 10.5, F.bold, C.cream);
    const lx = M + F.bold.widthOfTextAtSize(lead, 10.5);
    text(book, lx, 32, 10.5, F.bold, C.peach);
    link(lx, 28, F.bold.widthOfTextAtSize(book, 10.5), 16, DATA.cal);
    text('Rudra Trivedi  -  rudra@f1rstword.com  -  f1rstword.com', M, 15, 9, F.reg, C.cream);
    link(M, 11, 300, 14, 'https://f1rstword.com/revenue-systems');
  };
  const newPage = () => {
    page = doc.addPage([W, H]);
    page.drawRectangle({x: 0, y: 0, width: W, height: H, color: C.cream});
    footer(); y = H - M;
  };
  const ensure = h => { if (y - h < FOOT + 18) newPage(); };

  // ---- header
  newPage();
  page.drawRectangle({x: 0, y: H - 100, width: W, height: 100, color: C.head});
  page.drawLine({start: {x: 0, y: H - 100}, end: {x: W, y: H - 100}, thickness: 2, color: C.ink});
  text('REVENUE LEAK SELF-ASSESSMENT', M, H - 34, 8.5, F.bold, C.coralDark);
  text('Where your revenue leaks', M, H - 63, 26, F.serif, C.ink);
  const who = [contact.name, contact.website].map(clean).filter(Boolean).join(', ');
  text((who ? 'Prepared for ' + who + '  -  ' : '') + dateText, M, H - 84, 9.5, F.reg, C.soft);
  y = H - 120;

  // ---- verdict
  const v = result.verdict;
  const vLines = wrap(v.line, F.reg, 10.5, IW - 32);
  const vh = 58 + vLines.length * 14.5 + (v.key === 'now' ? 20 : 0);
  box(M, y, IW, vh, VERDICT_BG[v.key]);
  if (v.key === 'now') page.drawRectangle({x: M, y: y - vh, width: 8, height: vh, color: C.coral, borderColor: C.ink, borderWidth: 1.5});
  let vy = y - 20;
  text('DO YOU NEED ME?', M + 18, vy, 8.5, F.bold, C.coralDark); vy -= 22;
  text(v.title, M + 18, vy, 17, F.serif); vy -= 18;
  for (const l of vLines) { text(l, M + 18, vy, 10.5); vy -= 14.5; }
  if (v.key === 'now') {
    const t = v.cta + ' ->';
    text(t, M + 18, vy - 4, 10.5, F.bold, C.coralDark);
    link(M + 18, vy - 8, F.bold.widthOfTextAtSize(t, 10.5), 16, DATA.cal);
  }
  y -= vh + 20;

  // ---- leak map
  text('Your leak map', M, y - 15, 16, F.serif); y -= 22;
  text(result.summary + ' Not sure answers: ' + result.notSure + '.', M, y - 10, 9.5, F.reg, C.soft); y -= 20;
  const rowH = 24, barX = M + 150, barW = IW - 150 - 96;
  for (const r of result.rows) {
    const [bg, fg] = BAND[r.band];
    page.drawRectangle({x: M, y: y - rowH + 2, width: IW, height: rowH - 3, color: C.white, borderColor: C.ink, borderWidth: 1, opacity: r.band === 'na' ? 0.6 : 1});
    text(r.name, M + 10, y - 10.5, 9.5, F.bold);
    text(r.group.toUpperCase(), M + 10, y - 18.5, 6.5, F.bold, C.soft);
    page.drawRectangle({x: barX, y: y - 14, width: barW, height: 7, color: C.cream2, borderColor: C.ink, borderWidth: 0.8});
    if (r.s !== null) page.drawRectangle({x: barX, y: y - 14, width: Math.max(0.06, r.s) * barW, height: 7, color: bg === C.white ? C.cream2 : bg});
    const pw = 76;
    page.drawRectangle({x: M + IW - pw - 8, y: y - 17, width: pw, height: 14, color: bg, borderColor: C.ink, borderWidth: 1, borderDashArray: r.band === 'unk' ? [2, 2] : undefined});
    const lt = r.label.toUpperCase(), lw = F.bold.widthOfTextAtSize(lt, 7);
    text(lt, M + IW - pw - 8 + (pw - lw) / 2, y - 12.5, 7, F.bold, fg);
    y -= rowH;
  }
  y -= 12;

  // ---- start here
  if (result.top.length) {
    ensure(60);
    text('Start here', M, y - 15, 16, F.serif); y -= 24;
    for (const r of result.top) {
      const means = r.band === 'unk' ? 'You answered "not sure" here. Not being able to see a stage is a leak in itself.' : r.means;
      const ml = wrap(means, F.reg, 9.5, IW - 34), fl = wrap('First fix: ' + r.fix, F.reg, 9.5, IW - 34);
      const ch = 24 + (ml.length + fl.length + 1) * 12.5;
      ensure(ch + 10);
      box(M, y, IW, ch, C.white, C.ink, 3);
      page.drawRectangle({x: M, y: y - ch, width: 6, height: ch, color: BAND[r.band][0], borderColor: C.ink, borderWidth: 1});
      let cy = y - 16;
      text(r.name + '  -  ' + r.label, M + 18, cy, 12, F.serif); cy -= 15;
      for (const l of ml) { text(l, M + 18, cy, 9.5); cy -= 12.5; }
      fl.forEach((l, i) => {
        if (i === 0) { text('First fix:', M + 18, cy, 9.5, F.bold); text(l.slice('First fix:'.length), M + 18 + F.bold.widthOfTextAtSize('First fix: ', 9.5), cy, 9.5); }
        else text(l, M + 18, cy, 9.5);
        cy -= 12.5;
      });
      text('Watch:', M + 18, cy, 9.5, F.bold); text(r.metric, M + 18 + F.bold.widthOfTextAtSize('Watch: ', 9.5), cy, 9.5);
      y -= ch + 10;
    }
  }
  ensure(20);
  text('How the stages connect: f1rstword.com/revenue-systems (the bowtie model, after Jacco van der Kooij).', M, y - 6, 8.5, F.reg, C.soft);

  return doc.saveAsBase64();
}
