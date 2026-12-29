"""从 Markdown 原始图源渲染出版插图，仅当图有变化时需要。"""

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main(js):
    dest = ROOT / "book/assets"
    dest.mkdir(exist_ok=True)
    sources = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_BIN"))
        page = browser.new_page(
            viewport={"width": 1420, "height": 1100}, device_scale_factor=2
        )
        page.route("**/*", lambda r: r.abort())
        page.set_content(
            "<style>body{margin:0}main{display:inline-block;padding:16px}svg{display:block}</style><main></main>"
        )
        page.add_script_tag(path=str(js))
        page.evaluate("""()=>mermaid.initialize({startOnLoad:false,securityLevel:"strict",theme:"base",
          fontFamily:"PingFang SC, Noto Sans CJK SC, sans-serif",
          themeVariables:{primaryColor:"#edf5f5",primaryBorderColor:"#20736c",primaryTextColor:"#173446",lineColor:"#48616d",secondaryColor:"#ffedd6",tertiaryColor:"#f7f8f9"},
          flowchart:{htmlLabels:false,useMaxWidth:false},sequence:{useMaxWidth:false}})""")
        for f in sorted((ROOT / "book").glob("part-*/*.md")):
            for i, diagram in enumerate(
                re.findall(
                    r"^\x60{3}mermaid\n(.*?)^\x60{3}", f.read_text(), re.S | re.M
                ),
                1,
            ):
                name = f"{f.stem}-{i}.png"
                sources[name] = hashlib.sha256(diagram.strip().encode()).hexdigest()
                page.evaluate(
                    """async text=>{
                    let box=document.querySelector("main"); box.innerHTML="";
                    box.innerHTML=(await mermaid.render("diagram",text)).svg;
                    const svg=box.querySelector("svg"), {width,height}=svg.viewBox.baseVal;
                    svg.style.maxWidth="none"; svg.setAttribute("width",width);svg.setAttribute("height",height);
                    await document.fonts.ready
                }""",
                    diagram,
                )
                target = page.locator("main")
                dims = target.bounding_box()
                print(name, round(dims["width"]), round(dims["height"]), flush=True)
                target.screenshot(path=str(dest / name))
        browser.close()
    (dest / "diagrams.json").write_text(json.dumps(sources, indent=2) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mermaid", type=Path, help="本地 mermaid.min.js 文件")
    main(cli.parse_args().mermaid)
