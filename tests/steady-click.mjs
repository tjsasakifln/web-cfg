// Puppeteer reads a target's position and then clicks that point. While the
// page is still scrolling smoothly the point belongs to something else, and the
// click is silently lost. Wait until the target holds its place first.
export async function waitUntilStill(page, selector) {
  await page.waitForFunction(query => {
    const node = document.querySelector(query);
    if (!node) return false;
    const { top, left } = node.getBoundingClientRect();
    const place = `${query}|${top}|${left}`;
    const frames = window.steadyPlace === place ? window.steadyFrames + 1 : 0;
    Object.assign(window, { steadyPlace: place, steadyFrames: frames });
    return frames >= 5;
  }, { polling: 'raf' }, selector);
}

/** Makes every page.click(selector) of this page wait for a still target. */
export function steadyClicks(page) {
  const click = page.click.bind(page);
  page.click = async (selector, options) => {
    await waitUntilStill(page, selector);
    await click(selector, options);
  };
  return page;
}
