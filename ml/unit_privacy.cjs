const ts=require('typescript'),fs=require('fs'),path=require('path'),Module=require('module');
require.extensions['.ts']=(m,f)=>m._compile(ts.transpileModule(fs.readFileSync(f,'utf8'),{compilerOptions:{module:'commonjs',target:'es2020'}}).outputText,f);
const o=Module._resolveFilename;Module._resolveFilename=function(r,...a){if(r.startsWith('./')&&!path.extname(r)&&a[0]&&a[0].filename&&a[0].filename.endsWith('.ts'))r+='.ts';return o.call(this,r,...a)};
const {maskPii}=require('../lib/server/pii.ts');const c=require('../lib/server/campaigns.ts');const assert=require('assert');
const m=maskPii('My email a.b@gmail.com, card 4111 1111 1111 1111, NID 1234567890123, otp 482913. scammer 01712345678 ফোন ০১৭১২৩৪৫৬৭৮');
console.log(m);
assert(!/gmail|4111|1234567890123|482913|1712345678|01712345678/.test(m));
const a=c.campaignKey('Verify at http://bkash-secure.xyz/login now'),b=c.campaignKey('apnar account bondho, click BKASH-secure.xyz/x');
assert.equal(a,b); assert.notEqual(c.campaignKey('Pay 5000 to 01712345678'),a);
assert.equal(c.campaignKey('send tk to 01912345678'),c.campaignKey('please 01912345678 e taka din')); // same phone => same campaign
console.log('privacy + campaign tests PASS');
