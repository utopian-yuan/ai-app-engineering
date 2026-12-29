"""从首屏复验两套读本的搜索、书签、小屏菜单、跳转和图片。"""

import os
import tempfile
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from reader import BOOK, ROOT, SITE, ZIP


def check(browser, base):
    errors = []
    page = browser.new_page(viewport={"width": 1350, "height": 1000}, locale="zh-CN")
    page.set_default_timeout(10000)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    # 断开外链，确保读者解压后不依赖 CDN 或本地服务器。
    page.route("https://**/*", lambda route: route.abort())
    page.route("http://**/*", lambda route: route.abort())
    home = (base / "index.html").as_uri()
    page.goto(home)
    page.locator("#find").click()
    page.locator("#query").fill("7.3")
    page.locator("#matches a").first.click()
    page.wait_for_url("**/ch07.html#s7-3")
    expect(page.locator("#s7-3")).to_be_in_viewport()
    page.locator("#theme").click()
    expect(page.locator("html")).to_have_class("dark")
    page.locator(".name").click()
    page.locator("#resume").click()
    page.wait_for_url("**/ch07.html#s7-3")
    page.locator("#theme").click()

    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(home)
    page.locator("#menu").click()
    page.locator('#side a[href="contents.html"]').click()
    entry = page.locator('article a[href="ch07.html#s7-5"]')
    page.locator("article details").filter(
        has=page.locator('a[href="ch07.html#s7-5"]')
    ).locator("summary").click()
    entry.click()
    page.wait_for_url("**/ch07.html#s7-5")
    expect(page.locator("#s7-5")).to_be_in_viewport()

    pages = sorted(base.glob("*.html"))
    for path in pages:
        page.goto(path.as_uri())
        result = page.evaluate("""() => [
            document.documentElement.scrollWidth,
            ...Array.from(document.images).filter(i => !i.naturalWidth).map(i => i.src)
        ]""")
        if result != [390]:
            errors.append((path.name, result))
    page.close()
    if errors:
        raise RuntimeError(errors)
    print(len(pages), "页，搜索、续读、切换深色、小屏目录、图片与宽度通过")


def main():
    if not (SITE / "index.html").is_file():
        raise SystemExit("请先运行 scripts/build_site.py")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        with ZipFile(ROOT / ZIP) as z:
            z.extractall(tmp)
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_BIN"))
        check(browser, SITE)
        check(browser, Path(tmp).resolve() / BOOK["edition"] / "site")
        browser.close()


if __name__ == "__main__":
    main()
