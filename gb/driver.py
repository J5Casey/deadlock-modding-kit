"""Persistent Playwright session: send python snippets via `gb/drive.sh` (pg = page)."""
import os, sys, io, traceback, contextlib, socket
from playwright.sync_api import sync_playwright
UA="Mozilla/5.0 (X11; Linux x86_64; rv:158.0) Gecko/20100101 Firefox/158.0"
SOCK="/tmp/claude-1000/s/856799703827/scratchpad/gb.sock"
with sync_playwright() as p:
    b=p.firefox.launch(); c=b.new_context(storage_state=str(__import__("pathlib").Path(__file__).parent / "state.json"),user_agent=UA,viewport={"width":1400,"height":1000})
    pg=c.new_page(); pg.on("dialog",lambda d:(print("DIALOG",d.message),d.accept()))
    env={"pg":pg,"c":c}
    if os.path.exists(SOCK): os.unlink(SOCK)
    s=socket.socket(socket.AF_UNIX); s.bind(SOCK); s.listen(1)
    while True:
        conn,_=s.accept(); code=b""
        while not code.endswith(b"\0"): code+=conn.recv(65536)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            try: exec(code[:-1].decode(),env)
            except Exception: traceback.print_exc(file=out)
        conn.sendall(out.getvalue().encode() or b"ok"); conn.close()
        if env.get("QUIT"): c.storage_state(path=str(__import__("pathlib").Path(__file__).parent / "state.json")); break
    b.close()
