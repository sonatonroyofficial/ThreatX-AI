// Full-engine (rules + ML + LLM) evaluation on the held-out test split. Synthetic messages only. Resumable.
const ts=require('typescript'),fs=require('fs'),path=require('path'),Module=require('module');
const root=path.join(__dirname,'..');
for(const l of fs.readFileSync(path.join(root,'.env.local'),'utf8').split(/\r?\n/)){const m=l.match(/^([A-Z_]+)=(.*)$/);if(m&&!process.env[m[1]])process.env[m[1]]=m[2].replace(/^["']|["']$/g,'')}
process.env.WEB_RISK_API_KEY='';
const o=Module._resolveFilename;Module._resolveFilename=function(r,...a){if(r.startsWith('@/'))r=path.join(root,r.slice(2));return o.call(this,r,...a)};
require.extensions['.ts']=(m,f)=>m._compile(ts.transpileModule(fs.readFileSync(f,'utf8'),{compilerOptions:{module:'commonjs',target:'es2020',esModuleInterop:true,resolveJsonModule:true}}).outputText,f);
const {analyzeMessage}=require(path.join(root,'lib/server/engine.ts'));
const test=JSON.parse(fs.readFileSync(path.join(__dirname,'data',process.env.SPLIT+'_split.json'),'utf8'));
const outP=path.join(__dirname,'llm_eval_results_'+process.env.SPLIT+'.json');
const done=fs.existsSync(outP)?JSON.parse(fs.readFileSync(outP,'utf8')):{};
const todo=test.filter(t=>!done[t.sample_id]);let i=0,n=0,fail=0;const t0=Date.now();
async function worker(){while(i<todo.length){const t=todo[i++];const s=Date.now();try{const r=await analyzeMessage(t.message_text);done[t.sample_id]={risk:r.risk_level,llm:!!(r.engine&&r.engine.llm),ml:r.ml&&r.ml.probability,ms:Date.now()-s};if(!r.engine.llm)fail++;}catch(e){fail++;}
 if(++n%20===0){fs.writeFileSync(outP,JSON.stringify(done));console.log(n,'/',todo.length,'llm_missing',fail)}}}
Promise.all([1,2,3,4,5].map(worker)).then(()=>{fs.writeFileSync(outP,JSON.stringify(done));console.log('DONE',Object.keys(done).length,'in',Math.round((Date.now()-t0)/1000),'s; llm unavailable on',fail)});
