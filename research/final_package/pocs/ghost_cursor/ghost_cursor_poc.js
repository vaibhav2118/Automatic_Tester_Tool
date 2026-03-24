const { chromium } = require('playwright');
const { createCursor } = require('../../repos/ghost-cursor-play/lib/spoof');
const path = require('path');

(async () => {
    console.log("🚀 Starting Ghost-Cursor POC...");
    const browser = await chromium.launch({ headless: true }); // Set to true for stability in AI env
    const context = await browser.newContext();
    const page = await context.newPage();

    // Initialize ghost-cursor
    const cursor = createCursor(page);

    await page.goto('https://www.google.com');
    console.log("🌐 Navigated to Google");

    // Type humanly
    await page.fill('textarea[name="q"]', 'Open source agentic AI');
    await page.keyboard.press('Enter');
    await page.waitForNavigation();
    console.log("🔍 Searched for 'Open source agentic AI'");

    // Simulate human mouse movement to a random link
    console.log("🖱️ Moving mouse like a human...");
    const results = await page.$$('h3');
    if (results.length > 0) {
        // Pick a random result
        const target = results[Math.floor(Math.random() * results.length)];
        // Use ghost-cursor for clicking
        const box = await target.boundingBox();
        if (box) {
            await cursor.click({ x: box.x + box.width / 2, y: box.y + box.height / 2 });
            console.log("✅ Clicked on a search result using ghost-cursor");
        }
    }

    // Take screenshot
    const screenshotPath = path.join(__dirname, 'screenshot.png');
    await page.screenshot({ path: screenshotPath });
    console.log(`📸 Screenshot saved to ${screenshotPath}`);

    await browser.close();
    console.log("🏁 POC Finished");
})();
