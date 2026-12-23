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
  // Manager excludes .shinki from rescans. Keep writable media out of
  // disk detection by using a save suffix outside the private tree.
  const external='NP2kai-saves/'
  const internal='.shinki/np2kai/'
  for(const [path,bytes] of host.saves){
    if(path.startsWith(internal))mount(path,bytes)
    if(!path.startsWith(external))continue
    const name=path.slice(external.length)
    if(/^[^/]+\.(d88|hdm|fdi|hdi|nhd|state)\.sav$/i.test(name))
      mount(internal+name.slice(0,-4),bytes)
  }
  const boot=host.settings.boot
  if(boot){
    const names=host.paths.filter(p=>/^[^/"\\]+\.(d88|hdm|fdi|hdi|nhd)$/i.test(p)).sort()
    if(!names.includes(boot))throw Error('Missing boot disk')
    const ordered=[boot,...names.filter(p=>p!==boot)]
    mount('np2kai.cmd',new TextEncoder().encode('np2kai '+ordered.map(n=>JSON.stringify(n)).join(' ')))
  }
  function flush() {
    const dir=internal
    for(const name of fs.readdir('/game/'+dir)){
      if(!/\.(d88|hdm|fdi|hdi|nhd|state)$/i.test(name))continue
      const current=fs.readFile('/game/'+dir+name)
      const dest=external+name+'.sav'
      const prior=host.saves.find(([p])=>p===dest)?.[1]
      const source=prior??(fs.analyzePath('/game/'+name).exists?fs.readFile('/game/'+name):null)
      if(source?.length===current.length){
        let offset=0
        while(offset<current.length&&current[offset]===source[offset])offset++
        if(offset===current.length)continue
      }
      host.write(dest,current)
    }
  }
  return module.openSession(host, {
    flush,
    shortcut(kind, code) {
      if (kind !== 4 || code < 116 || code > 120) return false
      m._action([4098, 4099, 4097, 4096, 4100][code - 116])
      return true
    },
  })
}
