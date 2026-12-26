"""给一个独立启动的教学站点建新练习。只读写这次创建的合成项目。"""

import argparse
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def run(url, images=None):
    if not url.startswith("http://127.0.0.1:"):
        raise ValueError("请使用独立的回环练习地址")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_BIN"))
        page = browser.new_page(viewport={"width": 1360, "height": 860}, locale="zh-CN")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.set_default_timeout(6000)

        def click(label):
            page.get_by_role("button", name=label, exact=True).click()

        def shot(name):
            if images:
                images.mkdir(parents=True, exist_ok=True)
                page.mouse.move(4, 4)
                page.evaluate("document.activeElement.blur()")
                page.screenshot(
                    path=str(images / (name + ".png")),
                    animations="disabled",
                    full_page=True,
                )

        page.goto(url)
        click("新建练习")
        page.wait_for_url("**/?project=school-*")
        reminder = page.get_by_test_id("deadline")
        expect(reminder).to_contain_text("12日")
        click("接收更正 B1")
        click("分析截止时间")
        expect(page.get_by_text("依据不足，请勿采用")).to_be_visible()
        expect(reminder).to_contain_text("12日")
        shot("review")
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_label("核对依据").fill("B1 明确改期，新时间在缺失的 B2 上")

        # 等服务已写入后才切断回包。再开页面只能找回原回执。
        def lose_receipt(route):
            assert route.fetch().status == 201
            route.abort()

        page.route("**/requirements/R2/decisions", lose_receipt, times=1)
        click("确认改期，暂停旧提醒")
        expect(page.get_by_text("查原回执")).to_be_visible()
        page.reload()
        expect(reminder).to_contain_text("已暂停")
        # 按钮在请求进行中也会暂时消失。等实际回执和下一步可用才刷新。
        with page.expect_response(lambda r: "/decisions/by-request/" in r.url) as found:
            click("查原回执")
        assert found.value.status == 200
        expect(page.get_by_role("button", name="补入第 2 页 B2")).to_be_enabled()
        expect(page.get_by_text("查原回执")).to_have_count(0)
        expect(reminder).to_contain_text("已暂停")
        page.reload()
        expect(reminder).to_contain_text("已暂停")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        shot("mobile")
        page.set_viewport_size({"width": 1360, "height": 860})
        click("补入第 2 页 B2")
        expect(reminder).to_contain_text("已暂停")
        page.get_by_label("新截止时间").fill("2026-06-19T17:00")
        page.get_by_label("核对依据").fill("核对 B2 所属采购包与截止时刻")
        click("确认新时间，启用提醒")
        expect(page.get_by_role("status")).to_contain_text("CHECK_SOURCE")
        expect(reminder).to_contain_text("已暂停")
        page.get_by_label("新截止时间").fill("2026-06-18T17:00")
        click("确认新时间，启用提醒")
        expect(reminder).to_contain_text("18日")
        page.get_by_role("button", name="演示方式").click()
        expect(page.get_by_text("请重查正文和附件。", exact=False)).to_be_visible()
        page.get_by_label("核对依据").fill("B1 改成交课程查询视频，需复查正文和附件")
        click("确认改交视频")
        expect(page.get_by_text("本轮已核实，可回看操作历史。")).to_be_visible()
        page.get_by_role("button", name="响应文件首页").click()
        page.get_by_label("核对依据").fill("A2 有要求，B1 更正范围不含首页")
        click("确认沿用首页要求")
        expect(page.get_by_text("本轮已核实，可回看操作历史。")).to_be_visible()
        page.reload()
        expect(reminder).to_contain_text("18日")
        click("操作历史")
        expect(page.get_by_text("人工决定", exact=False)).to_have_count(5)
        expect(page.locator("time")).to_have_count(9)
        page.get_by_text("查看当时的原文 B1", exact=True).first.click()
        expect(
            page.get_by_text("新截止时间见第 2 页。", exact=False).first
        ).to_be_visible()
        shot("history")
        assert not errors, errors
        print("浏览器验证通过", page.url)
        browser.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("url")
    cli.add_argument("--images", type=Path)
    args = cli.parse_args()
    run(args.url, args.images)
