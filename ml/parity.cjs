const ts=require('typescript'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..','lib','server');
let js=ts.transpileModule(fs.readFileSync(path.join(root,'mlModel.ts'),'utf8'),{compilerOptions:{module:'commonjs',target:'es2020',resolveJsonModule:true,esModuleInterop:true}}).outputText;
js=js.replace(/require\("\.\/model_v1\.json"\)/,'require('+JSON.stringify(path.join(root,'model_v1.json'))+')');
const m={exports:{}};new Function('module','exports','require',js)(m,m.exports,require);
const fx=JSON.parse(fs.readFileSync(path.join(__dirname,'data','parity_fixtures.json'),'utf8'));
let max=0;for(const f of fx){const d=Math.abs(m.exports.mlScore(f.text).score-f.p);max=Math.max(max,d)}
console.log('parity max abs diff over',fx.length,'samples:',max.toExponential(2), max<1e-3?'PASS':'FAIL');
