const express = require('express');
const puppeteer = require('puppeteer');

const app = express();
app.use(express.json({ limit: '16kb' }));

const WEB_HOST = (process.env.WEB_HOST || 'http://127.0.0.1:5000').replace(/\/$/, '');
const BOT_BIND = process.env.BOT_BIND || '127.0.0.1';
const ADMIN_TOKEN = process.env.ADMIN_TOKEN;
const MAX_INSTANCES = Number.parseInt(process.env.MAX_BOT_INSTANCES || '5', 10);

if (!ADMIN_TOKEN) {
    console.error('[Bot] ADMIN_TOKEN is required');
    process.exit(1);
}

const webUrl = new URL(WEB_HOST);
let activeInstances = 0;

const visit = async (url) => {
    let browser;
    try {
        browser = await puppeteer.launch({
            executablePath: '/usr/bin/google-chrome',
            headless: 'new',
            args: [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu'
            ]
        });

        const page = await browser.newPage();
        await page.setCookie({
            name: 'admin_session',
            value: ADMIN_TOKEN,
            url: `${WEB_HOST}/`,
            path: '/',
            httpOnly: true,
            sameSite: 'Lax'
        });

        console.log(`[Bot] Visiting ${url}`);
        await page.goto(url, { waitUntil: 'networkidle2', timeout: 5000 });
        await new Promise(resolve => setTimeout(resolve, 3000));
        console.log(`[Bot] Done visiting ${url}`);
    } catch (e) {
        console.error(`[Bot] Error visiting ${url}: ${e.message}`);
    } finally {
        if (browser) {
            await browser.close().catch(() => {});
        }
    }
};

app.get('/health', (_req, res) => {
    res.json({ ok: true, activeInstances });
});

app.post('/visit', (req, res) => {
    const { url } = req.body || {};
    if (!url || typeof url !== 'string') {
        return res.status(400).send('Invalid URL');
    }

    try {
        const parsed = new URL(url);
        if (
            parsed.protocol !== webUrl.protocol ||
            parsed.hostname !== webUrl.hostname ||
            parsed.port !== webUrl.port
        ) {
            return res.status(400).send(`Invalid URL: expected ${WEB_HOST}`);
        }
    } catch (_e) {
        return res.status(400).send('Invalid URL');
    }

    if (activeInstances >= MAX_INSTANCES) {
        return res.status(429).send('Bot is busy, try again later.');
    }

    activeInstances++;
    visit(url).finally(() => {
        activeInstances--;
    });

    return res.send('Visiting');
});

app.listen(3000, BOT_BIND, () => {
    console.log(`[Bot] listening on ${BOT_BIND}:3000, target=${WEB_HOST}`);
});
