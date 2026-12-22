// Ur III records with a transliteration, one page a minute (robots.txt)
const fs=require('fs'); const {Client}=require('cdli-api-client/src/client.js')
const f=[['limit','1000'],['f[period][]','Ur III (ca. 2100-2000 BC)'],['f[atf_transliteration][]','With']]
;(async()=>{ const q=f.map(([k,v])=>encodeURIComponent(k)+'='+encodeURIComponent(v)).join('&'); const out=fs.createWriteStream('ur.ndjson'); let n=0
 for await(const t of new Client('https://cdli.earth/')._fetchPages('search?'+q,'ndjson')){const p=await t; out.write(p); if(!p.endsWith('\n')) out.write('\n'); console.log(new Date().toISOString(),++n,p.length); if(p.split('\n').filter(Boolean).length<1000)break; await new Promise(r=>setTimeout(r,60000))} out.end()
})().catch(e=>{console.error(e);process.exit(1)})
