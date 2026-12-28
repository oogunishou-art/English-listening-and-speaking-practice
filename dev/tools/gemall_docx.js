// 英会話アプリの教材すべてを1つの Word ファイルに（all_spec.json → 英会話の文字起こし_すべて.docx）
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Footer, PageNumber, TableOfContents } = require('docx');
const B = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const FONT = { ascii: 'Arial', hAnsi: 'Arial', eastAsia: 'Yu Gothic', cs: 'Arial' };
const ipa = s => (s ? `  /${s}/` : '');
const kids = [];
kids.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun('英会話アプリ「Everyday English」教材の文字起こし（すべて）')] }));
const intro = [
  '英会話アプリ「Everyday English」で使っている教材すべての、英語と日本語の文字起こしです（2026年12月28日の版）。',
  'Gemini に読み込ませて、話す練習に使えます。頼み方の例：「このファイルの『1 会話』から1つ選んで、あなたは相手の役、私は You の役で練習させてください。私の英語が不自然なら、会話のあとでまとめて直してください。」「『7 フレーズ』の日本語をランダムに言ってください。私が英語で言うので、合っているか教えてください。」「『12 単語』の語を使った短い質問を英語でしてください。」',
  '中身：1 会話（場面別）・2 自然な会話・3 一日を話す・4 応答・5 長めのリスニング・6 モチベーション・7 フレーズ・8 構文・9 文法の例文・10 言いかえ・文を広げる・つなげて言う・11 発音・12 単語・13 熟語・14 1つの語のいろいろな意味。各行は、英語の下に日本語。/ / の中は発音記号です。',
  'ファイルが大きいので、Gemini が読み切れないときは、同じフォルダのテーマ別のドキュメント（01〜07）を使ってください。',
];
for (const t of intro) kids.push(new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: t, size: 21 })] }));
const H = { h1: HeadingLevel.HEADING_1, h2: HeadingLevel.HEADING_2, h3: HeadingLevel.HEADING_3, h4: HeadingLevel.HEADING_4 };
const JA = { size: 19, color: '555555' };
for (const b of B) {
  if (H[b.t]) { kids.push(new Paragraph({ heading: H[b.t], children: [new TextRun(b.x)] })); continue; }
  if (b.t === 'note') { if (b.x) kids.push(new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: b.x, italics: true, size: 19, color: '666666' })] })); continue; }
  if (b.t === 'pair') {
    const r = [];
    if (b.who) r.push(new TextRun({ text: b.who + ': ', bold: true }));
    r.push(new TextRun(b.en));
    if (b.ipa) r.push(new TextRun({ text: ipa(b.ipa), color: '1F5FA8', size: 19 }));
    r.push(new TextRun({ text: b.ja, break: 1, ...JA }));
    kids.push(new Paragraph({ spacing: { after: 90 }, indent: b.who ? { left: 0 } : undefined, children: r }));
    continue;
  }
  if (b.t === 'qa') {
    kids.push(new Paragraph({ spacing: { after: 90 }, children: [
      new TextRun({ text: 'Q: ', bold: true }), new TextRun(b.q), new TextRun({ text: b.qj, break: 1, ...JA }),
      new TextRun({ text: 'A: ', bold: true, break: 1 }), new TextRun(b.a), new TextRun({ text: b.aj, break: 1, ...JA })] }));
    continue;
  }
  if (b.t === 'word') {
    const r = [new TextRun({ text: b.en, bold: true })];
    if (b.ipa) r.push(new TextRun({ text: ipa(b.ipa), color: '1F5FA8', size: 19 }));
    r.push(new TextRun({ text: `  ${b.pos ? '〔' + b.pos + '〕' : ''}${b.ja}`, size: 20 }));
    if (b.xe) { r.push(new TextRun({ text: b.xe, break: 1, size: 20 })); r.push(new TextRun({ text: b.xj, break: 1, ...JA })); }
    kids.push(new Paragraph({ spacing: { after: 90 }, children: r }));
  }
}
const hs = (size, before, after) => ({ run: { font: FONT, size, bold: true, color: '1A1A1A' }, paragraph: { spacing: { before, after }, keepNext: true } });
const doc = new Document({
  creator: 'Everyday English', title: '英会話の文字起こし（すべて）',
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal', run: { font: FONT, size: 36, bold: true }, paragraph: { spacing: { before: 0, after: 240 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(32, 360, 160), paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(27, 280, 120), paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(23, 200, 80), paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
      { id: 'Heading4', name: 'Heading 4', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(21, 160, 60), paragraph: { spacing: { before: 160, after: 60 }, keepNext: true, outlineLevel: 3 } },
    ],
  },
  sections: [{
    properties: { page: { margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18 })] })] }) },
    children: kids,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(process.argv[3] || 'all.docx', buf); console.log('paragraphs', kids.length, 'bytes', buf.length); });
