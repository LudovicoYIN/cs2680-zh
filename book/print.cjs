// Render the packaged edition without fetching fonts, scripts or assets from the web.
const {chromium} = require('playwright');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROME_BIN || undefined});
  try {
    const page = await browser.newPage({offline:true});
    await page.goto(pathToFileURL(path.join(__dirname,'print.html')).href);
    await page.emulateMedia({media:'print'});
    await page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map(i => i.decode()));
      if (document.querySelectorAll('article[id^="chapter-"]').length !== 24 ||
          document.querySelectorAll('math').length < 10) throw Error('incomplete volume');
    });
    await page.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true,outline:true});
  } finally {
    await browser.close();
  }
})().catch(err => {console.error(err);process.exitCode=1;});
