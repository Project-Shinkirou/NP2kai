"""Verify the built NP2kai package using test_disk.py and a local np2kai/ BIOS folder."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
parser.add_argument("--channel", default="chrome", choices=["chrome","msedge"])
parser.add_argument("--url", default="http://127.0.0.1:8104/")
args = parser.parse_args()
files = [args.directory/"test.hdm", *[p for p in (args.directory/"np2kai").iterdir() if p.is_file()]]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(has_touch=True)
    page.route("https://project-shinkirou.github.io/**", lambda r: r.abort())
    requests = []
    def mock(route):
        text = route.request.post_data_json["messages"][-1]["content"]
        if text.startswith("SHI"):
            requests.append(text)
        route.fulfill(json={"choices":[{"message":{"content":"翻译测试"}}]})
    page.route(args.url+"translate", mock)
    page.add_init_script("""localStorage.captions = JSON.stringify({
        mode:2,size:26,font:'Noto Sans JP',weight:700,italic:true,tint:1,opacity:47
    })""")
    page.goto(args.url)
    page.wait_for_function("document.querySelector('#status').textContent === ''")
    page.evaluate("""document.body.insertAdjacentHTML('beforeend','<input id="fixture" type="file" multiple hidden>')""")
    page.locator("#fixture").set_input_files(files)
    page.evaluate("""async names=>{
      const {local,latest,install}=await import('./catalog.js')
      const source={id:local,url:local}
      const entry=(await latest(source)).find(e=>e.plugin_id==='np2kai')
      const core=await install(source,entry)
      const entries=Array.from(document.querySelector('#fixture').files,(file,i)=>({file,path:names[i]}))
      const worker=new Worker('probe.js',{type:'module'})
      const result=await new Promise((resolve,reject)=>{
        worker.onmessage=e=>resolve(e.data)
        worker.onerror=reject
        worker.postMessage(entries)
      })
      worker.terminate()
      if(!result.hits?.some(h=>h.family_id==='pc98'))throw Error(JSON.stringify(result))
      window.drafts=[]
      const caption=document.querySelector('#caption')
      new MutationObserver(()=>{if(caption.textContent.startsWith("SHI"))drafts.push(caption.textContent)}).observe(caption,{childList:true})
      const {play}=await import('./player.js')
      await play(core,entries,{saves:[],persist:async()=>{}},null,
        {inheritCaption:true,mode:'off',size:14,color:'#000000',url:local.replace(/v2\\/$/,'translate'),model:'mock',auth:{enabled:true,key:'test'}},async()=>{})
    }""",[p.relative_to(args.directory).as_posix() for p in files])
    page.wait_for_function("""drafts.some(t=>t.includes('CAPTION TEST')&&t.includes('翻译测试'))""",timeout=45000)
    drafts=page.evaluate("drafts")
    assert len(drafts)>3 and len(requests)==1, (len(drafts),len(requests))
    assert all(t.count("SHINKI")<=1 for t in drafts)
    print(args.channel,len(drafts),"redraws, one translation")
    panel = page.locator('#caption')
    screen = page.locator('#screen')
    css = panel.evaluate("""p=>{
      const s=getComputedStyle(p)
      return [s.fontSize,s.fontWeight,s.fontStyle,s.color,s.backgroundColor,s.fontFamily]
    }""")
    assert css[:5] == ['26px','700','italic','rgb(255, 233, 166)','rgba(8, 11, 18, 0.47)'], css
    assert 'ShinkiCaption' in css[5],css
    before = panel.bounding_box()
    assert screen.bounding_box()['height'] == page.viewport_size['height']
    assert abs(before['x'] + before['width']/2 - page.viewport_size['width']/2) < 1
    assert panel.evaluate("p=>getComputedStyle(p).backgroundColor.startsWith('rgba(')")
    page.evaluate("""() => {
      window.gameClicks = 0
      document.querySelector('#screen').addEventListener('pointerdown',()=>gameClicks++)
    }""")
    def drag(x,y):
        box = panel.bounding_box()
        page.mouse.move(box['x'] + box['width']/2,box['y'] + 9)
        page.mouse.down()
        page.mouse.move(x,y,steps=10)
        page.mouse.up()
    drag(350,180)
    moved = panel.bounding_box()
    assert abs(moved['y'] - 171) < 2 and abs(moved['x'] + moved['width']/2 - 350) < 2, moved
    drag(1,1)
    assert panel.bounding_box()['x'] < 1 and panel.bounding_box()['y'] < 1
    page.set_viewport_size({"width":480, "height":420})
    drag(479,419)
    page.set_viewport_size({"width":390, "height":340})
    edge = panel.bounding_box()
    assert edge['x'] >= -1 and edge['x']+edge['width'] <= 391
    assert edge['y'] >= -1 and edge['y']+edge['height'] <= 341
    assert page.evaluate('gameClicks') == 0
    page.set_viewport_size({"width":1280, "height":720})
    page.locator('#full').click()
    page.wait_for_function("document.fullscreenElement === document.querySelector('#stage')")
    drag(400,230)
    assert abs(panel.bounding_box()['y']-221)<2
    page.evaluate('document.exitFullscreen()')
    panel.dblclick()
    restored=panel.bounding_box()
    assert abs(restored['x'] - before['x']) < 1 and abs(restored['y'] - before['y']) < 1
    assert page.evaluate('gameClicks') == 0
    # Emulate the finger leaving the grab handle during a drag.
    touch = page.context.new_cdp_session(page)
    def send_touch(kind, x, y):
        touch.send('Input.dispatchTouchEvent', {
            'type': kind, 'touchPoints': [] if kind=='touchEnd' else [{'x': x,'y': y,'id': 1}],
        })
    send_touch('touchStart', 640, restored['y']+8)
    send_touch('touchMove', 360, 160)
    send_touch('touchEnd', 360, 160)
    page.wait_for_function("Math.abs(document.querySelector('#caption').getBoundingClientRect().top-152)<3", timeout=3000)
    assert page.evaluate('gameClicks') == 0
    page.mouse.click(25,40)
    assert page.evaluate('gameClicks') == 1
    print(args.channel,'mouse/touch drag, edge clamp, resize, fullscreen, reset and input passed')
    browser.close()
