// Saves CDLI's Old Babylonian Akkadian records (catalogue and transliteration) to ob.ndjson.
// Uses CDLI's own client and pauses between pages. About 33 pages and 200 MB.
// Usage: npm install cdli-api-client && node download.js
const fs = require('fs')
const { Client } = require('cdli-api-client/src/client.js')
const query = [['limit', '1000'], ['f[period][]', 'Old Babylonian (ca. 1900-1600 BC)'], ['f[language][]', 'Akkadian']]
    .map(([k, v]) => encodeURIComponent(k) + '=' + encodeURIComponent(v)).join('&')

;(async () => {
    const out = fs.createWriteStream('ob.ndjson')
    let n = 0
    for await (const page of new Client('https://cdli.earth/')._fetchPages('search?' + query, 'ndjson')) {
        out.write(page)
        console.log('page', ++n)
        await new Promise(resolve => setTimeout(resolve, 10000))
    }
    out.end()
})().catch(e => { console.error(e); process.exit(1) })
