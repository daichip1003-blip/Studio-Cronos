// Marks where a Japanese line may break: between phrases, never inside one.
// node wrap.mjs FILE...   needs `npm i budoux`. Safe to run again: old marks are taken out first.
import { readFileSync, writeFileSync } from 'node:fs';
import { loadDefaultJapaneseParser } from 'budoux';

const parser = loadDefaultJapaneseParser();
// places the phrase finder cuts although they are read in one breath
const keep = ['種をまき', 'まだ遊べる', 'いま遊べる', '持って、', '長く残る', '一つ、', 'また、', '実るころに', 'このスタジオ', 'つくった人', '似た別の', '育てたものは', 'ちがいます', '全部の技', '前の版', 'ひとつ選び', '一台で', 'いすが一つ', '野になり', '一粒が目'];
// words that only lean on the one before (もの, こと, ない ...) or on the one after (その, この ...)
const leans = /^(もの|こと|ところ|ころ|ぶん|とき|ない|なく|なる|いる|せず|ずつ|場合|仕上げ)/, points = /^(その|この|どの|同じ|もう|ない|前と|まだ|すぐ|出した|女神|大地の)$/;
const glue = list => list.reduce((out, w) => { const last = out.at(-1) ?? ''; if (last && !/[、。]$/.test(last) && (points.test(last) || leans.test(w)) || last && keep.some(k => { for (let n = 1; n < k.length; n++) if (last.endsWith(k.slice(0, n)) && (w.startsWith(k.slice(n)) || k.slice(n).startsWith(w))) return true; return false; })) out[out.length - 1] = last + w; else out.push(w); return out; }, []);
const japanese = /[ぁ-んァ-ヶ一-龠]/;
const block = /^<(\/?)(p|h1|h2|h3|dd|dt)\b/;

for (const file of process.argv.slice(2)) {
  const parts = readFileSync(file, 'utf8').replaceAll('<wbr>', '').split(/(<[^>]+>)/);
  let deep = 0;
  for (let i = 0; i < parts.length; i++) {
    const tag = block.exec(parts[i]);
    if (tag) deep += tag[1] ? -1 : 1;
    else if (deep > 0 && !parts[i].startsWith('<') && japanese.test(parts[i])) parts[i] = glue(parser.parse(parts[i])).join('<wbr>');
  }
  writeFileSync(file, parts.join(''));
}
