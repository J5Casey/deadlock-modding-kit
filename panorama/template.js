"use strict";
// MYMOD: starter HUD script (made by the Deadlock modding kit, panorama/hud_host.sh). Runs every time the HUD is built (each match/hideout).
// Lessons baked in: a layer on the top panel OUTLIVES the HUD, so delete old ones by id prefix and make a fresh id;
// panel ids are read-only; clicks only reach panels while the cursor is free (shop open: class gShopOpen);
// errors are silent unless you show them, so TEST puts them on screen.
(function () {
 const TEST = true;   // false before release
 try {
  let top = $.GetContextPanel();
  while (top.GetParent()) top = top.GetParent();
  for (const c of top.Children()) if (c && c.IsValid() && String(c.id).startsWith("MYMODLayer")) c.DeleteAsync(0);
  const layer = $.CreatePanel("Panel", top, "MYMODLayer" + Date.now(), { hittest: "false" });
  Object.assign(layer.style, { width: "100%", height: "100%", zIndex: "100" });
  $.CreatePanel("GlobalClassListener", layer, "", { classes: "gShopOpen" });   // layer.BHasClass("gShopOpen")
  // screen size in UI pixels
  const screen = () => ({ w: layer.actuallayoutwidth / (layer.actualuiscale_x || 1), h: layer.actuallayoutheight / (layer.actualuiscale_y || 1) });
  // the local player's kills/deaths (top bar portrait)
  function stats() {
   for (const p of top.FindChildrenWithClassTraverse("LocalPlayer")) {
    const k = p.FindChildrenWithClassTraverse("kills")[0], d = p.FindChildrenWithClassTraverse("deaths")[0];
    if (k && d) return { k: parseInt(k.text, 10), d: parseInt(d.text, 10) };
   }
   return null;
  }
  // settings that survive HUD rebuilds until the game closes: top.SetAttributeString / GetAttributeString
  // play a sound event: $.DispatchEvent("PlaySoundEffect", "<event name>")
  // images: backgroundImage: 'url("s2r://panorama/images/<path>_png.vtex")' (encode with dl vtex)
  const label = $.CreatePanel("Label", layer, "", { text: "MYMOD loaded" });
  Object.assign(label.style, { color: "#ffd000", fontSize: "24px", margin: "40px", visibility: TEST ? "visible" : "collapse" });
  (function tick() {                         // a loop: stop when the HUD is torn down
   if (!layer.IsValid()) return;
   const s = stats(); if (TEST) label.text = `MYMOD loaded  ${s ? s.k + "/" + s.d : "no stats"}  ${screen().w}x${screen().h}`;
   $.Schedule(0.5, tick);
  })();
 } catch (err) {
  $.Msg("MYMOD: " + err);
  if (TEST) {
   let t = $.GetContextPanel(); while (t.GetParent()) t = t.GetParent();
   const l = $.CreatePanel("Label", t, "MYMODError" + Date.now(), { text: "MYMOD error: " + err + " " + (err && err.stack || "") });
   Object.assign(l.style, { color: "#ff3030", fontSize: "20px", margin: "80px 40px", zIndex: "200" });
  }
 }
})();
