import { chromium } from 'playwright-chromium'

const GUI_URL = process.env.GUI_URL || 'http://localhost:8501'
const EXE = process.env.CHROME_PATH || '/nix/store/adc650hxq7kvclhrm5fqiivyfqmbhjs4-brave-1.100.59/bin/brave'
const OUT = new globalThis.URL('../public/charts/', import.meta.url).pathname

const browser = await chromium.launch({ executablePath: EXE, args: ['--no-sandbox'] })
const page = await browser.newPage({ viewport: { width: 1500, height: 980 }, deviceScaleFactor: 2 })

for (let i = 0; i < 40; i++) {
  try {
    const r = await page.goto(GUI_URL, { waitUntil: 'domcontentloaded', timeout: 5000 })
    if (r && r.ok()) break
  } catch {}
  await page.waitForTimeout(1500)
}
await page.waitForSelector('.stMetric', { timeout: 120000 })
await page.waitForTimeout(8000)

const main = page.locator('[data-testid="stMain"]').first()
let mb = await main.boundingBox()
if (!mb) mb = await page.locator('section.main').first().boundingBox()

// ---- tab 1 (KPI & EDA) — ảnh dùng cho slide 19 ----
await page.screenshot({ path: `${OUT}/gui_dashboard.png`, clip: { x: mb.x, y: 0, width: mb.width, height: 980 } })

// ---- khung kèm sidebar (giống tỉ lệ ảnh cũ) — ảnh fallback cho slide 21 ----
await page.screenshot({ path: `${OUT}/gui_full.png`, clip: { x: 0, y: 0, width: 1500, height: 690 } })

// ---- tab 3: dự báo 1 đơn ----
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
  for (let i = 0; i < n; i++) {
    if (await opts.nth(i).isVisible()) {
      await opts.nth(i).click()
      return
    }
  }
  throw new Error(`Không chọn được option "${value}" cho "${label}" (n=${n})`)
}

await pick('Phân khúc', 'Online TA — đại lý online (OTA)')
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
