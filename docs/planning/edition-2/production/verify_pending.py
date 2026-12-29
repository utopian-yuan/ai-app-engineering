"""附加浏览器校验。只可指向一次性本机练习副本，会新建一个合成项目。"""

import argparse
import os
import re
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright


def verify(page, url):
    page.set_default_timeout(6000)

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    page.goto(url)
    button("新建练习").click()
    page.wait_for_url(url + "/?project=school-*")
    project = parse_qs(urlsplit(page.url).query)["project"][0]

    def pending():
        return page.evaluate(
            "k => JSON.parse(sessionStorage.getItem(k))", "pending:" + project
        )

    reminder = page.get_by_test_id("deadline")
    button("接收更正 B1").click()
    button("分析截止时间").click()
    expect(page.get_by_text("依据不足，请勿采用")).to_be_visible()
    page.get_by_label("核对依据").fill("B1 指向尚缺的 B2，先暂停旧提醒")
    saved = []

    def lose_receipt(route):
        result = route.fetch()
        assert result.status == 201
        saved.append(result.json())
        route.abort()

    page.route("**/requirements/R2/decisions", lose_receipt, times=1)
    button("确认改期，暂停旧提醒").click()
    lookup, add = button("查原回执"), button("补入第 2 页 B2")
    expect(lookup).to_be_visible()
    task = pending()
    page.reload()
    expect(reminder).to_contain_text("已暂停")
    assert task and pending() == task
    query = f"{url}/api/projects/{project}/lots/1/requirements/R2/decisions/by-request/{task['body']['request_id']}"

    # 让网络停在已发起、未返回的一刻，观察是否会误报成功。
    held = []
    page.route(query, lambda route: held.append(route), times=1)
    with page.expect_request(query):
        lookup.click()
    expect(lookup).to_have_count(0)
    expect(add).to_be_disabled()
    assert pending() == task and len(held) == 1
    print("请求未返回，查回执按钮已消失，待核命令仍在，补页不可用")

    with page.expect_response(query) as event:
        held[0].continue_()
    assert event.value.status == 200 and event.value.json() == saved[0]
    expect(add).to_be_enabled()
    assert pending() is None
    page.reload()
    expect(reminder).to_contain_text("已暂停")
    expect(add).to_be_enabled()
    expect(lookup).to_have_count(0)
    assert pending() is None
    print("原号返回 200 且内容相同，待核命令已清除，刷新后仍暂停且能补页")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", help="独立练习地址，例如 http://127.0.0.1:8000")
    site = cli.parse_args().site.rstrip("/")
    if not re.fullmatch(r"http://127\.0\.0\.1:[0-9]{1,5}", site) or not __debug__:
        cli.error("仅限本机端口，请启用 Python 断言")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_BIN"))
        try:
            tab = browser.new_page(
                viewport={"width": 390, "height": 844}, locale="zh-CN"
            )
            tab.route(
                "**/*",
                lambda r: r.continue_()
                if r.request.url.startswith(site + "/")
                else r.abort(),
            )
            verify(tab, site)
        finally:
            browser.close()
