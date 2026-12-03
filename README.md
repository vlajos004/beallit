# beallit.hu – új változat (Cloudflare Pages)

- `build.py` állítja elő az `out/` mappát: `python3 build.py`
- Forrás: `build.py` (oldalak, CSS), `app.js` (demók, ajánlatkérő, visszahívás), `stat.js` (GoatCounter), `assets/` (betűk, ikonok, a tájékoztató alapja)
- Cloudflare Pages: build parancs nincs, kimeneti mappa `out`, éles ág `cloudflare`
- Ellenőrzés: `cd out && python3 -m http.server 8767`, majd `python3 test/e2e.py` (a beküldéseket elfogja, semmi nem megy ki)
