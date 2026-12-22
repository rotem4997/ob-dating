// Saves CDLI's Old Babylonian records (catalogue and transliteration):
//   ob.ndjson        everything tagged as Akkadian
//   ob_texts.ndjson  every record with a transliteration; many have no Akkadian tag and are missing from the first file
// Uses CDLI's own client and waits a minute between pages, as its robots.txt asks. About 51 pages and an hour.
// Usage: npm install cdli-api-client && node download.js
const fs = require('fs')
const { Client } = require('cdli-api-client/src/client.js')
const period = ['f[period][]', 'Old Babylonian (ca. 1900-1600 BC)']
const files = {
    'ob.ndjson': [period, ['f[language][]', 'Akkadian']],
    'ob_texts.ndjson': [period, ['f[atf_transliteration][]', 'With']]
}

;(async () => {
    for (const [file, filters] of Object.entries(files)) {
        const query = [['limit', '1000'], ...filters].map(([k, v]) => encodeURIComponent(k) + '=' + encodeURIComponent(v)).join('&')
        const out = fs.createWriteStream(file)
        let n = 0
        for await (const text of new Client('https://cdli.earth/')._fetchPages('search?' + query, 'ndjson')) {
            const page = await text
            out.write(page)
            console.log(file, 'page', ++n)
            // CDLI keeps linking to a next page after the last one
            if (page.split('\n').filter(Boolean).length < 1000) break
            await new Promise(resolve => setTimeout(resolve, 60000))
        }
        out.end()
    }
})().catch(e => { console.error(e); process.exit(1) })
