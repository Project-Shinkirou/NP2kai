"""Make a disposable PC-98 raw HDM fixture. Provide an empty destination."""
from pathlib import Path
import sys,subprocess,tempfile
root=Path(sys.argv[1])
root.mkdir(exist_ok=True)
source="""
bits 16
org 0
jmp short boot
times 64-($-$$) db 0
boot:
 push cs
 pop ds
 mov ax,0xa000
 mov es,ax
 cld
 mov di,0x2000
 mov ax,0xe1
 mov cx,2000
 rep stosw
 xor di,di
 mov ax,0x20
 mov cx,2000
 rep stosw
 mov di,160*8+24
 mov si,hello
 mov cx,helloEnd-hello
next:
 lodsb
 xor ah,ah
 stosw
 mov dx,0x08
delay:
 push cx
 mov cx,0x800
pause:
 in al,0x60
 loop pause
 pop cx
 dec dx
 jnz delay
 loop next
 ; Exercise CG ROM port and memory-window reads.
 mov al,0x22
 out 0xa1,al
 mov al,0x04
 out 0xa3,al
 xor al,al
 out 0xa5,al
 in al,0xa9
 mov ax,[es:0x4000]
 mov di,160*10+24
 mov al,'0'
 stosb
 dec di
waitkey:
 xor ah,ah
 int 0x18
 inc byte [es:di]
 mov ah,0x17
 int 0x18
 mov dx,8
tone:
 mov cx,0xffff
sound:
 in al,0x60
 loop sound
 dec dx
 jnz tone
 mov ah,0x18
 int 0x18
 jmp waitkey
hello: db 'SHINKI PC98 CAPTION TEST'
helloEnd:
times 1024-($-$$) db 0
"""
with tempfile.TemporaryDirectory() as tmp:
 asm=Path(tmp)/"boot.asm"
 asm.write_text(source,"ascii")
 raw=asm.with_suffix(".bin")
 subprocess.run(["nasm","-f","bin","-o",str(raw),str(asm)],check=True)
 with (root/"test.hdm").open("xb") as f:
  f.write(raw.read_bytes())
  f.truncate(1261568)
