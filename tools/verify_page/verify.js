// Drives the page in a headless browser at desktop and phone width: every slider stop by
// keyboard, Play and Pause, naming a municipality, no errors, nothing loaded from outside.
//   node tools/verify_page/verify.js web             (the source)
//   node tools/verify_page/verify.js _site --stamped (the built site; .js and .css need ?v=)
//   --webkit uses Safari's engine instead of Chromium.
//   --shots <folder> also saves full-page screenshots.
"use strict";
const playwright = require("playwright");
const http = require("http"), fs = require("fs"), path = require("path");

const root = path.resolve(process.argv[2] || "web");
const stamped = process.argv.includes("--stamped");
const engine = process.argv.includes("--webkit") ? "webkit" : "chromium";
const shotsAt = process.argv.indexOf("--shots");
const shots = shotsAt > 0 ? process.argv[shotsAt + 1] : null;
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json" };

let failed = 0;
const ok = (pass, what) => {
  if (!pass) failed++;
  console.log(pass ? "ok  " : "FAIL", what);
};

(async () => {
  const server = http.createServer((req, res) => {
    const file = path.join(root, req.url === "/" ? "index.html" : req.url.split("?")[0]);
    if (!fs.existsSync(file)) return res.writeHead(404).end();
    res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "text/plain" }).end(fs.readFileSync(file));
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  const site = `http://127.0.0.1:${server.address().port}/`;
  const panels = JSON.parse(fs.readFileSync(path.join(root, "data/panels.json")));
  const browser = await playwright[engine].launch();

  for (const [name, width, height, colorScheme] of [["desktop", 1200, 900, "light"], ["phone", 390, 844, "dark"]]) {
    const phone = name === "phone";
    const page = await browser.newPage({ viewport: { width, height }, colorScheme, hasTouch: phone });
    const check = (pass, what) => ok(pass, `${name}: ${what}`);
    const problems = [];
    page.on("pageerror", (e) => problems.push(e.message));
    page.on("console", (m) => { if (m.type() === "error" && !m.location().url.endsWith("favicon.ico")) problems.push(m.text()); });
    page.on("request", (r) => {
      const url = r.url();
      if (!url.startsWith(site)) problems.push(`loaded from outside: ${url}`);
      if (stamped && /\.(js|css)$/.test(url)) problems.push(`not stamped: ${url}`);
    });
    const text = (selector) => page.textContent(selector);
    const year = () => text("#year-name");
    const shot = (stop) => shots && page.screenshot({ path: path.join(shots, `${name}-${stop}.png`), fullPage: true });

    await page.goto(site);
    await page.waitForSelector("#app:not([hidden])", { timeout: 15000 });
    check(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "no sideways scroll");
    check(await year() === String(panels.last_year), "opens on the last year");
    check(await page.evaluate(() => [...document.querySelectorAll("[data-fig]")]
      .every((e) => e.textContent && !/undefined|NaN/.test(e.textContent))), "every figure in the text is filled");
    const cut = await page.evaluate(() => [...document.querySelectorAll(".chart")].flatMap((svg) => {
      const box = svg.getBoundingClientRect();
      return [...svg.querySelectorAll("text")].filter((t) => {
        const b = t.getBoundingClientRect();
        return b.width && (b.left < box.left - .5 || b.right > box.right + .5);
      }).map((t) => t.textContent);
    }));
    check(!cut.length, `chart labels fit their chart ${JSON.stringify(cut)}`);
    await shot(panels.last_year);

    await page.focus("#year");
    const wrong = [];
    for (let y = panels.last_year; y >= panels.first_year; y--) {
      for (const [region, { members, nr, events }] of Object.entries(panels.regions)) {
        const got = [await page.locator(`#${region} .map path`).count(), await text(`#${region} .reading strong`),
          await page.locator(`#${region} .events li`).count()];
        const want = [members.length, `${(nr.find((r) => r.taxation_year === y).core_share * 100).toFixed(1)}%`,
          events.filter((e) => Number(e.date.slice(0, 4)) === y).length];
        if (String(got) !== String(want)) wrong.push([region, y, got, want]);
      }
      await page.keyboard.press("ArrowLeft");
    }
    check(!wrong.length, `every year by keyboard shows its polygons, share and events ${JSON.stringify(wrong)}`);
    check(await page.getAttribute("#year", "aria-valuetext") === `Before ${panels.first_year}`, "the first stop's spoken name");
    check(await page.locator("#edmonton .map path").count() === 2
      && await page.locator("#calgary .map path").count() === 0, "the first stop's outlines");
    await shot("before");

    await page.click("#play");
    check(await year() === String(panels.first_year), "Play starts at the first year");
    await page.waitForFunction((y) => Number(document.getElementById("year-name").textContent) > y, panels.first_year);
    check(await text("#play") === "Pause", "Play steps forward");
    await page.click("#play");
    const paused = await year();
    await page.waitForTimeout(1000);
    check(await year() === paused, "Pause holds the year");

    const names = /\((core|ring)\)/;
    await page.locator("#calgary .map path").nth(1).focus();
    check(names.test(await text("#calgary .named")), "keyboard focus names a municipality");
    await page.locator("#edmonton .map path").nth(3)[phone ? "tap" : "hover"]();
    check(names.test(await text("#edmonton .named")), "pointing or tapping names a municipality");
    if (!phone) {
      await page.click("#calgary .chart", { position: { x: 300, y: 60 } });
      check(await year() !== paused, "clicking the chart selects a year");
    }
    check(!problems.length, `no errors ${JSON.stringify(problems)}`);
    await page.close();
  }
  await browser.close();
  server.close();
  if (failed) {
    console.log(`${failed} failed`);
    process.exit(1);
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
