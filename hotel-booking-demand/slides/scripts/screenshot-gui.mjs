import { chromium } from 'playwright-chromium'
import fs from 'node:fs'

const URL = process.env.GUI_URL || 'http://localhost:8511'
const OUT = new URL('../public/charts/', import.meta.url).pathname
// Chromium/Chrome binary (Playwright's own build needs system libs; reuse a local browser)
const EXE = process.env.CHROME_PATH || '/nix/store/adc650hxq7kvclhrm5fqiivyfqmbhjs4-brave-1.100.59/bin/brave'
const browser = await chromium.launch({ executablePath: EXE, args: ['--no-sandbox'] })
const page = await browser.newPage({ viewport: { width: 1500, height: 980 }, deviceScaleFactor: 2 })

for (let i = 0; i < 40; i++) {
  try {
    const r = await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 5000 })
    if (r && r.ok()) break
  } catch {}
  await page.waitForTimeout(1500)
}
await page.waitForSelector('.stMetric', { timeout: 120000 })
await page.waitForTimeout(7000)

const main = page.locator('[data-testid="stMain"]').first()
let mb = await main.boundingBox()
if (!mb) mb = await page.locator('section.main').first().boundingBox()

// ---- tab 1: KPI & EDA ----
await page.screenshot({ path: `${OUT}/gui_dashboard.png`, clip: { x: mb.x, y: 0, width: mb.width, height: 980 } })

// ---- tab 3: prediction (demo case) ----
await page.getByRole('tab', { name: /Dự báo 1 đơn/ }).click()
await page.waitForTimeout(1500)

async function pick(label, value) {
  const cb = page.locator(`[role="combobox"][aria-label="${label}"]`).first()
  await cb.waitFor({ state: 'visible', timeout: 30000 })
  await cb.scrollIntoViewIfNeeded()
  await cb.click()
  await page.waitForTimeout(600)
  const opts = page.getByRole('option', { name: value, exact: true })
  const n = await opts.count()
  let clicked = false
  for (let i = 0; i < n; i++) {
    if (await opts.nth(i).isVisible()) {
      await opts.nth(i).click()
      clicked = true
      break
    }
  }
  if (!clicked) throw new Error(`Không chọn được option "${value}" cho "${label}" (n=${n})`)
  await page.waitForTimeout(400)
}

await pick('Phân khúc', 'Online TA')
await pick('Kênh', 'TA/TO')
await pick('Loại khách', 'Transient')
await pick('Hình thức cọc', 'No Deposit')
const lead = page.getByLabel('Số ngày đặt trước')
await lead.fill('220')
await lead.press('Enter').catch(() => {})
await page.waitForTimeout(600)
await page.getByRole('button', { name: /^Dự báo$/ }).click()
await page.waitForSelector('text=Xác suất huỷ', { timeout: 60000 })
await page.waitForTimeout(3000)

const metric = page.locator('text=Xác suất huỷ').first()
await metric.scrollIntoViewIfNeeded()
await page.waitForTimeout(800)
const box = await metric.boundingBox()
const y = Math.max(0, Math.round(box.y) - 300)
await page.screenshot({ path: `${OUT}/gui_predict.png`, clip: { x: mb.x, y, width: mb.width, height: Math.min(980 - y, 900) } })

await browser.close()
console.log('done')
