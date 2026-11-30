/**
 * Phím tắt tuỳ chỉnh cho deck.
 *
 * Mặc định của Slidev v53 (khác nhiều người vẫn nghĩ):
 *   - `d` = bật/tắt DARK MODE (không phải bút vẽ)
 *   - KHÔNG có phím tắt nào cho "vẽ" và "presenter mode" (phải bấm icon trên thanh công cụ)
 *
 * Ở đây gán lại cho tiện khi thuyết trình:
 *   - `p`        = vào chế độ presenter (slide + ghi chú + slide kế tiếp)
 *   - `Shift+p`  = thoát chế độ presenter
 *   - `d`        = bật/tắt bút vẽ trực tiếp lên slide
 *   - `Shift+d`  = bật/tắt dark mode (giữ lại chức năng cũ)
 *   - `o` = xem tổng quan, `g` = nhảy tới slide, `f`? (mặc định Slidev)
 *
 * Xem thêm: https://sli.dev/custom/config-shortcuts
 */

function keyText(shortcut) {
  const k = shortcut?.key
  const raw = k && typeof k === 'object' && 'value' in k ? k.value : k
  if (Array.isArray(raw)) return raw.join('+')
  return String(raw ?? '')
}

/** URL hiện tại đang ở slide số mấy (Slidev dùng history routing: /3, /presenter/3) */
function currentSlideNo() {
  const m = window.location.pathname.match(/\/(\d+)\/?$/)
  return m ? Number(m[1]) : 1
}

/** Bỏ hậu tố slide và /presenter khỏi pathname -> phần base */
function basePath() {
  return window.location.pathname
    .replace(/\/presenter\/\d+\/?$/, '')
    .replace(/\/\d+\/?$/, '')
    .replace(/\/presenter\/?$/, '')
}

function goToPresenter(on = true) {
  const base = basePath()
  const no = currentSlideNo()
  const path = on ? `${base}/presenter/${no}` : `${base}/${no}`
  window.location.assign(`${path || '/'}${window.location.search}${window.location.hash}`)
}

export default (nav, defaultShortcuts) => {
  // Bỏ phím `d` cũ (dark mode) để nhường cho bút vẽ
  const kept = defaultShortcuts.filter(s => keyText(s) !== 'd')

  return [
    ...kept,
    {
      name: 'drawing',
      key: 'd',
      fn: () => nav.toggleDrawing(),
    },
    {
      name: 'dark_toggle',
      key: 'shift+d',
      fn: () => nav.toggleDark(),
    },
    {
      name: 'presenter',
      key: 'p',
      fn: () => goToPresenter(true),
    },
    {
      name: 'presenter_exit',
      key: 'shift+p',
      fn: () => goToPresenter(false),
    },
  ]
}
