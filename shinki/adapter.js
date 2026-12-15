export function open(module,query,host) {
  const m=module.instance(), fs=m.FS
  m.audioRate=host.sampleRate
  fs.mkdir('/game')
  m.onCaption=(text,draft)=>postMessage({type:'caption',text,draft})
  function mount(path,bytes){
    if(path.split('/').some(x=>!x||x==='..'||x==='.'||x.includes('\\')))throw Error('Invalid path')
    const name='/game/'+path
    fs.mkdirTree(name.slice(0,name.lastIndexOf('/')))
    fs.writeFile(name,bytes)
  }
  host.paths.forEach((path,i)=>{
    if(!/^(?:[^/]+\.(d88|hdm|fdi|hdi|nhd)|np2kai\.cmd|np2kai\/[^/]+)$/i.test(path))return
    const b=new Uint8Array(host.files[i].size)
    if(host.readAt(i,0,b)!==b.length)throw Error('Short disk read')
    mount(path,b)
  })
  for(const [path,bytes] of host.saves)if(path.startsWith('.shinki/np2kai/'))mount(path,bytes)
  const boot=host.settings.boot
  if(boot){
    const names=host.paths.filter(p=>/^[^/"\\]+\.(d88|hdm|fdi|hdi|nhd)$/i.test(p)).sort()
    if(!names.includes(boot))throw Error('Missing boot disk')
    const ordered=[boot,...names.filter(p=>p!==boot)]
    mount('np2kai.cmd',new TextEncoder().encode('np2kai '+ordered.map(n=>JSON.stringify(n)).join(' ')))
  }
  if(m._start())throw Error('PC-98 startup failed')
  const ctx=host.canvas.getContext('2d'), screen=new OffscreenCanvas(1,1)
  let paused=false,closed=false,done=false,scale=1,left=0,top=0
  function finish(){
    if(done)return
    done=true
    m._finish()
    const dir='.shinki/np2kai/'
    for(const name of fs.readdir('/game/'+dir)){
      if(!/\.(d88|hdm|fdi|hdi|nhd|state)$/i.test(name))continue
      const current=fs.readFile('/game/'+dir+name)
      const prior=host.saves.find(([p])=>p===dir+name)?.[1]
      const source=prior??(fs.analyzePath('/game/'+name).exists?fs.readFile('/game/'+name):null)
      if(source?.length===current.length){
        let offset=0
        while(offset<current.length&&current[offset]===source[offset])offset++
        if(offset===current.length)continue
      }
      host.write(dir+name,current)
    }
  }
  return {
    step(now){
      if(paused||done)return
      const p=m._step(now)
      if(!p)return
      const w=m._width(),h=m._height()
      if(screen.width!==w||screen.height!==h){screen.width=w;screen.height=h}
      screen.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(m.HEAPU8.buffer,p,w*h*4),w,h),0,0)
      scale=Math.min(host.canvas.width/w,host.canvas.height/h)
      left=(host.canvas.width-w*scale)/2;top=(host.canvas.height-h*scale)/2
      ctx.fillStyle='black';ctx.fillRect(0,0,host.canvas.width,host.canvas.height)
      ctx.imageSmoothingEnabled=false;ctx.drawImage(screen,left,top,w*scale,h*scale)
    },
    input(k,x,y,c){if(k===4&&c>=116&&c<=120){m._action([4098,4099,4097,4096,4100][c-116]);return}if(!done)m._sendKey(k,(x-left)/scale,(y-top)/scale,c)},
    resize(){},pause(mask){paused=!!mask},
    snapshot(){return host.readSurface()},
    requestClose(){finish();closed=true},
    pollEvent(){if(closed){closed=false;return {kind:3,free(){}}}return null},
    free:finish
  }
}
