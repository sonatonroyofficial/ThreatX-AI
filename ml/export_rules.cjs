// Exports the CURRENT production keyword rules (lib/analyze.ts) to JSON so Python evaluates the exact same detector.
const ts=require('typescript'),fs=require('fs'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'..','lib','analyze.ts'),'utf8');
const js=ts.transpileModule(src,{compilerOptions:{module:'commonjs',target:'es2020'}}).outputText;
const m={exports:{}};new Function('module','exports','require',js)(m,m.exports,require);
const rules=m.exports.MESSAGE_RULES.map(r=>({id:r.id,weight:r.weight,source:r.re.source}));
fs.mkdirSync(path.join(__dirname,'data'),{recursive:true});
fs.writeFileSync(path.join(__dirname,'data','keyword_rules.json'),JSON.stringify(rules,null,1));
console.log(rules.length,'rules exported');
