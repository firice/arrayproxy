INDEX_HTML = r"""<!doctype html>
<html lang="zh-CN" data-theme="auto">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f5f5f7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<meta name="robots" content="noindex, nofollow">
<title>arrayproxy</title>
<style>

*, *::before, *::after { box-sizing: border-box; }

:root {
  --font: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display",
          "Helvetica Neue", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
          system-ui, sans-serif;
  --mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace;

  --bg: #f5f5f7;
  --surface: rgba(255, 255, 255, 0.72);
  --surface-solid: #ffffff;
  --inset: rgba(118, 118, 128, 0.07);
  --inset-strong: rgba(118, 118, 128, 0.12);
  --text: #1d1d1f;
  --text-2: #6e6e73;
  --text-3: #8e8e93;
  --hair: rgba(0, 0, 0, 0.075);
  --hair-strong: rgba(0, 0, 0, 0.14);

  --accent: #0071e3;
  --accent-soft: rgba(0, 113, 227, 0.10);
  --green: #34c759;
  --green-soft: rgba(52, 199, 89, 0.12);
  --orange: #ff9500;
  --orange-soft: rgba(255, 149, 0, 0.13);
  --red: #ff3b30;
  --red-soft: rgba(255, 59, 48, 0.11);

  --glow-a: rgba(0, 113, 227, 0.10);
  --glow-b: rgba(52, 199, 89, 0.08);
  --bar: #f5f5f7;

  --shadow-lg: 0 1px 1px rgba(0, 0, 0, 0.035), 0 12px 32px -14px rgba(0, 0, 0, 0.16),
               0 32px 64px -48px rgba(0, 0, 0, 0.20);
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);

  --r-xl: 28px;
  --r-lg: 22px;
  --r-md: 14px;
  --r-sm: 9px;

  --spring: cubic-bezier(0.32, 0.72, 0, 1);
}

@media (prefers-color-scheme: dark) {
  :root[data-theme="auto"] {
    --bg: #000000;
    --surface: rgba(28, 28, 30, 0.72);
    --surface-solid: #1c1c1e;
    --inset: rgba(120, 120, 128, 0.20);
    --inset-strong: rgba(120, 120, 128, 0.30);
    --text: #f5f5f7;
    --text-2: #98989d;
    --text-3: #7c7c80;
    --hair: rgba(255, 255, 255, 0.09);
    --hair-strong: rgba(255, 255, 255, 0.18);
    --accent: #0a84ff;
    --accent-soft: rgba(10, 132, 255, 0.18);
    --green: #30d158;
    --green-soft: rgba(48, 209, 88, 0.16);
    --orange: #ff9f0a;
    --orange-soft: rgba(255, 159, 10, 0.16);
    --red: #ff453a;
    --red-soft: rgba(255, 69, 58, 0.16);
    --glow-a: rgba(10, 132, 255, 0.16);
    --glow-b: rgba(48, 209, 88, 0.10);
    --bar: #000000;
    --shadow-lg: 0 1px 1px rgba(0, 0, 0, 0.5), 0 12px 32px -14px rgba(0, 0, 0, 0.7);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.5);
  }
}

:root[data-theme="dark"] {
  --bg: #000000;
  --surface: rgba(28, 28, 30, 0.72);
  --surface-solid: #1c1c1e;
  --inset: rgba(120, 120, 128, 0.20);
  --inset-strong: rgba(120, 120, 128, 0.30);
  --text: #f5f5f7;
  --text-2: #98989d;
  --text-3: #7c7c80;
  --hair: rgba(255, 255, 255, 0.09);
  --hair-strong: rgba(255, 255, 255, 0.18);
  --accent: #0a84ff;
  --accent-soft: rgba(10, 132, 255, 0.18);
  --green: #30d158;
  --green-soft: rgba(48, 209, 88, 0.16);
  --orange: #ff9f0a;
  --orange-soft: rgba(255, 159, 10, 0.16);
  --red: #ff453a;
  --red-soft: rgba(255, 69, 58, 0.16);
  --glow-a: rgba(10, 132, 255, 0.16);
  --glow-b: rgba(48, 209, 88, 0.10);
  --bar: #000000;
  --shadow-lg: 0 1px 1px rgba(0, 0, 0, 0.5), 0 12px 32px -14px rgba(0, 0, 0, 0.7);
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.5);
}

html { -webkit-text-size-adjust: 100%; }

body {
  margin: 0;
  min-height: 100dvh;
  font-family: var(--font);
  font-size: 15px;
  line-height: 1.47;
  color: var(--text);
  background: var(--bg);
  background-image:
    radial-gradient(900px 520px at 12% -8%, var(--glow-a), transparent 62%),
    radial-gradient(760px 460px at 96% -4%, var(--glow-b), transparent 58%);
  background-repeat: no-repeat;
  background-attachment: fixed;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
}

h1, h2, h3 { margin: 0; font-weight: 600; letter-spacing: -0.022em; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; text-underline-offset: 2px; }

.eyebrow {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.075em;
  text-transform: uppercase;
  color: var(--text-3);
}

.wrap {
  width: 100%;
  max-width: 1060px;
  margin: 0 auto;
  padding: 0 24px 56px;
}

header.bar {
  position: sticky;
  top: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  gap: 14px;
  height: 60px;
  margin: 0 -24px 26px;
  padding: 0 24px;
  background: var(--bar);
  box-shadow: inset 0 -0.5px 0 var(--hair);
}

.brand { display: flex; align-items: center; gap: 10px; min-width: 0; }

.mark {
  width: 28px; height: 28px;
  border-radius: 8px;
  display: grid; place-items: center;
  background: linear-gradient(160deg, #1d1d1f, #3a3a3c);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.22), inset 0 0.5px 0 rgba(255, 255, 255, 0.22);
  flex: none;
}
.mark svg { width: 17px; height: 17px; display: block; }

.brand h1 { font-size: 15px; font-weight: 590; letter-spacing: -0.012em; }
.brand .ver { font-size: 12px; color: var(--text-3); font-variant-numeric: tabular-nums; }

.spacer { flex: 1 1 auto; }

.pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 28px;
  padding: 0 12px 0 10px;
  border-radius: 980px;
  font-size: 12.5px;
  font-weight: 550;
  letter-spacing: -0.004em;
  color: var(--text-2);
  background: var(--inset);
  transition: background 0.4s var(--spring), color 0.4s var(--spring);
  white-space: nowrap;
}
.pill .dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--text-3);
  transition: background 0.4s var(--spring), box-shadow 0.4s var(--spring);
}
.pill[data-state="connected"] { background: var(--green-soft); color: var(--text); }
.pill[data-state="connected"] .dot { background: var(--green); box-shadow: 0 0 0 4px var(--green-soft); }
.pill[data-state="connecting"], .pill[data-state="starting"] { background: var(--orange-soft); color: var(--text); }
.pill[data-state="connecting"] .dot,
.pill[data-state="starting"] .dot { background: var(--orange); animation: breathe 1.8s var(--spring) infinite; }
.pill[data-state="error"], .pill[data-state="closed"] { background: var(--red-soft); color: var(--text); }
.pill[data-state="error"] .dot, .pill[data-state="closed"] .dot { background: var(--red); }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
  }
}

@keyframes breathe {
  0%, 100% { box-shadow: 0 0 0 0 var(--orange-soft); }
  50%      { box-shadow: 0 0 0 5px var(--orange-soft); }
}

.seg {
  position: relative;
  display: inline-flex;
  padding: 2px;
  border-radius: 10px;
  background: var(--inset);
  flex: none;
}
.seg-thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  height: calc(100% - 4px);
  border-radius: 8px;
  background: var(--surface-solid);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.14), 0 0 0 0.5px rgba(0, 0, 0, 0.04);
  transition: transform 0.42s var(--spring), width 0.42s var(--spring);
  pointer-events: none;
}
.seg button {
  position: relative;
  z-index: 1;
  appearance: none;
  border: 0;
  background: none;
  font: inherit;
  font-size: 12px;
  font-weight: 550;
  letter-spacing: -0.004em;
  color: var(--text-2);
  padding: 4px 11px;
  border-radius: 8px;
  cursor: pointer;
  transition: color 0.3s var(--spring);
  white-space: nowrap;
}
.seg button[aria-pressed="true"] { color: var(--text); }
.seg button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

.card {
  position: relative;
  border-radius: var(--r-lg);
  background: var(--surface);
  box-shadow: var(--shadow-lg), inset 0 0 0 0.5px var(--hair);
  animation: rise 0.62s var(--spring) both;
  animation-delay: calc(var(--i, 0) * 70ms);
}

@keyframes rise {
  from { transform: translateY(14px) scale(0.995); }
  to   { transform: none; }
}

.card-head {
  display: flex;
  align-items: baseline;
  gap: 10px;
  padding: 20px 24px 0;
}
.card-head h2 { font-size: 15px; font-weight: 590; letter-spacing: -0.014em; }
.card-head .hint { font-size: 12.5px; color: var(--text-3); margin-left: auto; }

.hero { overflow: hidden; }

.hero-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 28px;
  align-items: start;
  padding: 26px 26px 0;
}

.hero .who { min-width: 0; }

.state {
  margin-top: 8px;
  font-size: clamp(32px, 5.2vw, 46px);
  line-height: 1.04;
  font-weight: 600;
  letter-spacing: -0.037em;
  background: linear-gradient(180deg, var(--text), color-mix(in srgb, var(--text) 74%, var(--text-2)));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.state-sub {
  margin-top: 9px;
  font-size: 14px;
  color: var(--text-2);
  overflow-wrap: anywhere;
}
.state-sub .sep { color: var(--text-3); margin: 0 7px; }
.state-sub .mono { font-family: var(--mono); font-size: 12.5px; letter-spacing: -0.01em; }

.readouts {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1px;
  margin: 20px 26px 0;
  padding-top: 18px;
  box-shadow: inset 0 0.5px 0 var(--hair);
}
.readout { padding-right: 18px; min-width: 0; }
.readout .k {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-3);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.readout .v {
  margin-top: 5px;
  font-size: 25px;
  font-weight: 600;
  letter-spacing: -0.028em;
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
  line-height: 1.15;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.readout .v .u {
  font-size: 13px;
  font-weight: 550;
  color: var(--text-3);
  letter-spacing: -0.005em;
  margin-left: 3px;
}

.chart {
  position: relative;
  margin-top: 22px;
  padding: 16px 26px 20px;
  box-shadow: inset 0 0.5px 0 var(--hair);
}
.chart-top {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 10px;
}
.chart-top .legend { display: flex; gap: 14px; margin-left: auto; }
.legend span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  color: var(--text-2);
  font-weight: 550;
}
.legend i {
  width: 8px; height: 8px; border-radius: 2px; display: block;
}
.canvas-box { position: relative; height: 148px; }
#plot { width: 100%; height: 100%; display: block; touch-action: pan-y; }

.tip {
  position: absolute;
  z-index: 5;
  pointer-events: none;
  opacity: 0;
  transform: translate(-50%, -100%);
  transition: opacity 0.14s linear;
  background: color-mix(in srgb, var(--surface-solid) 92%, transparent);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  box-shadow: 0 6px 20px -6px rgba(0, 0, 0, 0.28), inset 0 0 0 0.5px var(--hair-strong);
  border-radius: 10px;
  padding: 8px 10px;
  font-size: 11.5px;
  line-height: 1.5;
  white-space: nowrap;
  color: var(--text);
}
.tip b { font-weight: 600; font-variant-numeric: tabular-nums; }
.tip .row { display: flex; justify-content: space-between; gap: 14px; }
.tip .row i { width: 7px; height: 7px; border-radius: 2px; margin-right: 5px; display: inline-block; }

.grid-lines { position: absolute; inset: 0; pointer-events: none; }
.grid-lines div {
  position: absolute; left: 0; right: 0; height: 0;
  box-shadow: inset 0 0.5px 0 var(--hair);
}

.cols {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
  gap: 18px;
  margin-top: 18px;
  align-items: stretch;
}

.streams {
  padding-bottom: 6px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  max-height: 430px;
}
#streams {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-width: thin;
}
#streams::-webkit-scrollbar { width: 8px; }
#streams::-webkit-scrollbar-thumb {
  background: var(--inset-strong); border-radius: 8px;
  border: 2px solid transparent; background-clip: content-box;
}
.streams[data-empty="1"] .empty { flex: 1 1 auto; justify-content: center; }

.stream-row {
  display: grid;
  grid-template-columns: 46px minmax(0, 1fr) 58px 74px 66px;
  gap: 10px;
  align-items: center;
  padding: 11px 24px;
  font-size: 13px;
  box-shadow: inset 0 -0.5px 0 var(--hair);
  transition: background 0.25s var(--spring);
}
.stream-row:last-child { box-shadow: none; }
.stream-row:hover { background: var(--inset); }
.stream-row .cid {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--text-3);
  font-variant-numeric: tabular-nums;
}
.stream-row .dest {
  font-family: var(--mono);
  font-size: 12.5px;
  letter-spacing: -0.012em;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.stream-row .n { white-space: nowrap;
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
  color: var(--text-2);
  font-size: 12.5px;
}
.stream-head {
  display: grid;
  grid-template-columns: 46px minmax(0, 1fr) 58px 74px 66px;
  gap: 10px;
  padding: 14px 24px 7px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-3);
}
.stream-head .n { text-align: right; font-weight: 600; letter-spacing: 0.06em; }
.streams[data-empty="1"] .stream-head { display: none; }

.list { padding: 12px 14px 14px; }

.item {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 44px;
  padding: 9px 10px;
  border-radius: var(--r-md);
  transition: background 0.25s var(--spring);
}
.item + .item { box-shadow: inset 0 0.5px 0 var(--hair); border-radius: 0; }
.item:hover { background: var(--inset); }
.item + .item:hover { border-radius: var(--r-md); box-shadow: none; }

.item .k { font-size: 13.5px; color: var(--text-2); flex: none; }
.item .v {
  margin-left: auto;
  font-size: 13.5px;
  font-weight: 500;
  text-align: right;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.item .v.mono { font-family: var(--mono); font-size: 12.5px; }

.copy {
  appearance: none;
  border: 0;
  flex: none;
  width: 26px; height: 26px;
  border-radius: 7px;
  display: grid; place-items: center;
  background: var(--inset);
  color: var(--text-2);
  cursor: pointer;
  transition: background 0.25s var(--spring), color 0.25s var(--spring), transform 0.25s var(--spring);
}
.copy:hover { background: var(--inset-strong); color: var(--text); }
.copy:active { transform: scale(0.92); }
.copy:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.copy svg { width: 13px; height: 13px; display: block; }
.copy[data-done="1"] { background: var(--green-soft); color: var(--green); }

.tag {
  display: inline-flex;
  align-items: center;
  height: 21px;
  padding: 0 8px;
  border-radius: 6px;
  font-size: 11.5px;
  font-weight: 600;
  letter-spacing: -0.004em;
  background: var(--inset);
  color: var(--text-2);
}
.tag.off { background: var(--inset); color: var(--text-2); }
.tag.on { background: var(--orange-soft); color: var(--orange); }
.tag.ok { background: var(--green-soft); color: var(--green); }

.empty {
  display: none;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 34px 24px 36px;
  color: var(--text-3);
  font-size: 13px;
}
.empty.show { display: flex; }
.empty svg { width: 30px; height: 30px; opacity: 0.65; }

.log-card { margin-top: 18px; overflow: hidden; }
.log {
  margin: 12px 0 0;
  padding: 0 24px 16px;
  max-height: 232px;
  overflow-y: auto;
  overscroll-behavior: contain;
  font-family: var(--mono);
  font-size: 11.5px;
  line-height: 1.72;
  letter-spacing: -0.012em;
  scrollbar-width: thin;
}
.log::-webkit-scrollbar { width: 8px; }
.log::-webkit-scrollbar-thumb {
  background: var(--inset-strong); border-radius: 8px;
  border: 2px solid transparent; background-clip: content-box;
}
.log-line { display: flex; gap: 10px; white-space: pre-wrap; overflow-wrap: anywhere; }
.log-line .t { color: var(--text-3); flex: none; font-variant-numeric: tabular-nums; }
.log-line .m { color: var(--text-2); }
.log-line[data-level="WARNING"] .m { color: var(--orange); }
.log-line[data-level="ERROR"] .m,
.log-line[data-level="CRITICAL"] .m { color: var(--red); }
.log-empty { color: var(--text-3); font-family: var(--font); font-size: 13px; padding: 4px 0 14px; }

.banner {
  display: none;
  align-items: flex-start;
  gap: 10px;
  margin-top: 18px;
  padding: 13px 16px;
  border-radius: var(--r-md);
  background: var(--red-soft);
  font-size: 13px;
  color: var(--text);
}
.banner.show { display: flex; }
.banner svg { width: 16px; height: 16px; flex: none; margin-top: 1px; color: var(--red); }

main {
  position: relative;
  z-index: 0;
}

footer {
  display: flex;
  align-items: center;
  gap: 8px 18px;
  flex-wrap: wrap;
  margin-top: 30px;
  padding: 0 4px;
  font-size: 12px;
  color: var(--text-3);
}
footer .dash { opacity: 0.5; }
footer a { color: var(--text-2); }
footer a:hover { color: var(--accent); text-decoration: none; }

@media (max-width: 900px) {
  .cols { grid-template-columns: minmax(0, 1fr); }
  .readouts { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px 1px; }
  .readout:nth-child(3) { padding-top: 4px; }
  .stream-row, .stream-head { grid-template-columns: 40px minmax(0, 1fr) 56px 64px; }
  .stream-row .up, .stream-head .up { display: none; }
}

@media (max-width: 620px) {
  .wrap { padding: 0 16px 40px; }
  header.bar { margin: 0 -16px 18px; padding: 0 16px; gap: 10px; }
  .brand h1 { display: none; }
  .hero-body { grid-template-columns: minmax(0, 1fr); padding: 22px 20px 0; }
  .readouts { margin: 20px 20px 0; }
  .chart { padding: 14px 20px 18px; }
  .stream-row, .stream-head { padding-left: 18px; padding-right: 18px; }
  .state-sub { font-size: 13px; }
  .log { padding: 0 18px 14px; }
  .seg button { padding: 4px 9px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
  }
}

.endpoints { display: flex; flex-direction: column; gap: 8px; min-width: 232px; }
.ep {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 40px;
  padding: 0 5px 0 13px;
  border-radius: 12px;
  background: var(--inset);
  transition: background 0.3s var(--spring);
}
.ep:hover { background: var(--inset-strong); }
.ep .k {
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-3);
  flex: none;
}
.ep .a {
  font-family: var(--mono);
  font-size: 12.5px;
  letter-spacing: -0.015em;
  color: var(--text);
  margin-left: auto;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ep .copy { background: transparent; }
.ep .copy:hover { background: var(--inset-strong); }

@media (max-width: 620px) {
  .endpoints { min-width: 0; width: 100%; }
}
</style>
</head>
<body>
<div class="wrap">

  <header class="bar">
    <div class="brand">
      <span class="mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="#f5f5f7" stroke-width="1.7"
             stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 3.2l6.8 2.9v5.5c0 4-2.8 7.3-6.8 8.6-4-1.3-6.8-4.6-6.8-8.6V6.1L12 3.2z"></path>
          <path d="M9.4 12.1l1.9 1.9 3.4-3.7"></path>
        </svg>
      </span>
      <h1>arrayproxy</h1>
      <span class="ver" id="ver"></span>
    </div>
    <div class="spacer"></div>
    <div class="pill" id="pill" data-state="starting" role="status" aria-live="polite">
      <span class="dot"></span><span id="state">启动中</span>
    </div>
    <div class="seg" id="seg" role="group" aria-label="外观">
      <span class="seg-thumb" id="thumb" aria-hidden="true"></span>
      <button type="button" data-theme-btn="auto" aria-pressed="true">自动</button>
      <button type="button" data-theme-btn="light" aria-pressed="false">浅色</button>
      <button type="button" data-theme-btn="dark" aria-pressed="false">深色</button>
    </div>
  </header>

  <main>
    <section class="card hero" style="--i:0">
      <div class="hero-body">
        <div class="who">
          <div class="eyebrow">会话</div>
          <h2 class="state" id="state-word">连接中</h2>
          <p class="state-sub" id="state-sub">等待网关响应</p>
        </div>
        <div class="endpoints" id="endpoints" hidden>
          <div class="ep">
            <span class="k">SOCKS5</span>
            <span class="a" id="ep-socks">127.0.0.1:1080</span>
            <button class="copy" type="button" data-copy="ep-socks" aria-label="复制 SOCKS5 地址">
              <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"
                   stroke-linecap="round" stroke-linejoin="round">
                <rect x="5.5" y="5.5" width="8" height="8" rx="1.8"></rect>
                <path d="M10.5 3.4A1.9 1.9 0 0 0 8.6 2.5H4A1.5 1.5 0 0 0 2.5 4v4.6c0 .7.4 1.3 1 1.6"></path>
              </svg>
            </button>
          </div>
          <div class="ep">
            <span class="k">HTTP</span>
            <span class="a" id="ep-http">127.0.0.1:8080</span>
            <button class="copy" type="button" data-copy="ep-http" aria-label="复制 HTTP 地址">
              <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"
                   stroke-linecap="round" stroke-linejoin="round">
                <rect x="5.5" y="5.5" width="8" height="8" rx="1.8"></rect>
                <path d="M10.5 3.4A1.9 1.9 0 0 0 8.6 2.5H4A1.5 1.5 0 0 0 2.5 4v4.6c0 .7.4 1.3 1 1.6"></path>
              </svg>
            </button>
          </div>
        </div>
      </div>

      <div class="readouts">
        <div class="readout">
          <div class="k">下载</div>
          <div class="v" id="m-down">—</div>
        </div>
        <div class="readout">
          <div class="k">上传</div>
          <div class="v" id="m-up">—</div>
        </div>
        <div class="readout">
          <div class="k">连接数</div>
          <div class="v" id="m-open">—</div>
        </div>
        <div class="readout">
          <div class="k">运行时长</div>
          <div class="v" id="m-uptime">—</div>
        </div>
      </div>

      <div class="chart">
        <div class="chart-top">
          <span class="eyebrow">实时速率</span>
          <div class="legend">
            <span><i style="background:var(--accent)"></i>接收</span>
            <span><i style="background:var(--green)"></i>发送</span>
          </div>
        </div>
        <div class="canvas-box">
          <div class="grid-lines" aria-hidden="true">
            <div style="top:0"></div><div style="top:50%"></div><div style="top:100%"></div>
          </div>
          <canvas id="plot" aria-label="最近 60 秒的速率曲线" role="img"></canvas>
          <div class="tip" id="tip"></div>
        </div>
      </div>
    </section>

    <div class="cols">
      <section class="card streams" style="--i:1">
        <div class="card-head">
          <h2>活动连接</h2>
          <span class="hint" id="streams-hint">0 个</span>
        </div>
        <div class="stream-head">
          <span>#</span><span>目标地址</span>
          <span class="n">时长</span><span class="n">接收</span><span class="n up">发送</span>
        </div>
        <div id="streams"></div>
        <div class="empty" id="streams-empty">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.35"
               stroke-linecap="round" stroke-linejoin="round">
            <path d="M3.5 7.5h17M3.5 12h11M3.5 16.5h6.5"></path>
          </svg>
          <span>暂无活动连接</span>
        </div>
      </section>

      <section class="card" style="--i:2">
        <div class="card-head"><h2>会话信息</h2></div>
        <div class="list">
          <div class="item"><span class="k">网关</span><span class="v mono" id="s-gw">—</span></div>
          <div class="item"><span class="k">传输层</span><span class="v" id="s-tls">—</span></div>
          <div class="item"><span class="k">协议档位</span><span class="v" id="s-profile">—</span></div>
          <div class="item">
            <span class="k">设备标识</span>
            <span class="v" id="s-identity"><span class="tag off">关闭</span></span>
          </div>
          <div class="item"><span class="k">客户端标识</span><span class="v mono" id="s-clientid">—</span></div>
          <div class="item"><span class="k">连接统计</span><span class="v" id="s-conns">—</span></div>
        </div>
      </section>
    </div>

    <div class="banner" id="banner" role="alert">
      <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"
           stroke-linecap="round" stroke-linejoin="round">
        <circle cx="8" cy="8" r="6.2"></circle><path d="M8 5v3.6"></path>
        <circle cx="8" cy="11.1" r="0.6" fill="currentColor" stroke="none"></circle>
      </svg>
      <span id="banner-text"></span>
    </div>

    <section class="card log-card" style="--i:3">
      <div class="card-head">
        <h2>运行日志</h2>
        <span class="hint">实时</span>
      </div>
      <div class="log" id="log"><div class="log-empty">等待事件…</div></div>
    </section>
  </main>

  <footer>
    <span>arrayproxy <span id="ver2"></span></span>
    <span class="dash">·</span>
    <span>生而不含遥测</span>
    <span class="spacer"></span>
    <a href="https://github.com/firice/arrayproxy" rel="noreferrer">GitHub</a>
  </footer>
</div>
<script>
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var root = document.documentElement;

  var seg = $('seg');
  var thumb = $('thumb');
  var THEME_KEY = 'ap-theme';

  function placeThumb() {
    var active = seg.querySelector('[aria-pressed="true"]');
    if (!active) return;
    thumb.style.width = active.offsetWidth + 'px';
    thumb.style.transform = 'translateX(' + (active.offsetLeft - 2) + 'px)';
  }

  function setTheme(value, animate) {
    root.dataset.theme = value;
    try { localStorage.setItem(THEME_KEY, value); } catch (e) {}
    var buttons = seg.querySelectorAll('[data-theme-btn]');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-pressed', buttons[i].dataset.themeBtn === value ? 'true' : 'false');
    }
    if (animate === false) { thumb.style.transition = 'none'; }
    placeThumb();
    if (animate === false) {
      void thumb.offsetWidth;
      thumb.style.transition = '';
    }
    colors = readColors();
  }

  var forcedTheme = new URLSearchParams(location.search).get('theme');
  var saved = 'auto';
  try { saved = localStorage.getItem(THEME_KEY) || 'auto'; } catch (e) {}
  if (forcedTheme === 'light' || forcedTheme === 'dark' || forcedTheme === 'auto') {
    saved = forcedTheme;
  }
  setTheme(saved, false);
  window.addEventListener('resize', placeThumb);
  seg.addEventListener('click', function (event) {
    var button = event.target.closest('[data-theme-btn]');
    if (button) setTheme(button.dataset.themeBtn);
  });

  var params = new URLSearchParams(location.search);
  var token = params.get('token') || '';
  if (token) {
    try { sessionStorage.setItem('ap-token', token); } catch (e) {}
    params.delete('token');
    var rest = params.toString();
    history.replaceState(null, '', location.pathname + (rest ? '?' + rest : ''));
  } else {
    try { token = sessionStorage.getItem('ap-token') || ''; } catch (e) {}
  }

  function api(path) {
    var url = path;
    if (token) url += (url.indexOf('?') >= 0 ? '&' : '?') + 'token=' + encodeURIComponent(token);
    return fetch(url, { cache: 'no-store' }).then(function (response) {
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.json();
    });
  }

  function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function splitRate(bytes) {
    var n = Number(bytes) || 0;
    if (n < 1024) return [String(Math.round(n)), 'B'];
    var units = ['KB', 'MB', 'GB', 'TB'];
    var i = -1;
    do { n /= 1024; i++; } while (n >= 1024 && i < units.length - 1);
    return [n >= 100 ? String(Math.round(n)) : n.toFixed(n >= 10 ? 1 : 2), units[i]];
  }

  function fmtRate(bytes) {
    var parts = splitRate(bytes);
    return parts[0] + ' ' + parts[1];
  }

  function fmtBytes(bytes) {
    return fmtRate(bytes);
  }

  function fmtDuration(seconds) {
    var s = Math.max(0, Math.floor(Number(seconds) || 0));
    var day = Math.floor(s / 86400);
    var hour = Math.floor((s % 86400) / 3600);
    var minute = Math.floor((s % 3600) / 60);
    var sec = s % 60;
    if (day) return day + '天' + hour + '小时';
    if (hour) return hour + '小时' + String(minute).padStart(2, '0') + '分';
    if (minute) return minute + '分' + String(sec).padStart(2, '0') + '秒';
    return sec + '秒';
  }

  function fmtClock(seconds) {
    var s = Math.floor(Number(seconds) || 0);
    var h = String(Math.floor(s / 3600)).padStart(2, '0');
    var m = String(Math.floor((s % 3600) / 60)).padStart(2, '0');
    var sec = String(s % 60).padStart(2, '0');
    return h + ':' + m + ':' + sec;
  }

  var canvas = $('plot');
  var tip = $('tip');
  var ctx = canvas.getContext('2d');
  var colors = null;
  var lastSeries = { down: [], up: [] };
  var hoverIndex = -1;

  function readColors() {
    var style = getComputedStyle(document.body);
    var pick = function (name) { return style.getPropertyValue(name).trim(); };
    return {
      accent: pick('--accent') || '#0071e3',
      green: pick('--green') || '#34c759',
      text3: pick('--text-3') || '#8e8e93',
      hair: pick('--hair') || 'rgba(0,0,0,.08)'
    };
  }

  function niceMax(value) {
    if (!(value > 0)) return 1024;
    var exponent = Math.pow(10, Math.floor(Math.log10(value)));
    var scaled = value / exponent;
    var step = scaled <= 1 ? 1 : scaled <= 2 ? 2 : scaled <= 5 ? 5 : 10;
    return step * exponent;
  }

  function seriesPath(values, width, height, max) {
    var n = values.length;
    if (!n) return null;
    var stepX = n > 1 ? width / (n - 1) : width;
    var points = [];
    for (var i = 0; i < n; i++) {
      var value = Math.min(Number(values[i]) || 0, max);
      points.push([i * stepX, height - 6 - (value / max) * (height - 16)]);
    }
    var d = 'M' + points[0][0].toFixed(2) + ',' + points[0][1].toFixed(2);
    for (var j = 1; j < points.length; j++) {
      var a = points[j - 1];
      var b = points[j];
      var mid = (a[0] + b[0]) / 2;
      d += ' C' + mid.toFixed(2) + ',' + a[1].toFixed(2) +
           ' ' + mid.toFixed(2) + ',' + b[1].toFixed(2) +
           ' ' + b[0].toFixed(2) + ',' + b[1].toFixed(2);
    }
    return { d: d, points: points };
  }

  function drawChart() {
    var box = canvas.parentNode;
    var width = box.clientWidth;
    var height = box.clientHeight;
    if (!width || !height) return;
    var ratio = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(width * ratio) || canvas.height !== Math.round(height * ratio)) {
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
    }
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, width, height);
    if (!colors) colors = readColors();

    var down = lastSeries.down;
    var up = lastSeries.up;
    var count = Math.max(down.length, up.length);
    if (count < 2) return;

    var peak = 0;
    for (var i = 0; i < count; i++) {
      peak = Math.max(peak, Number(down[i]) || 0, Number(up[i]) || 0);
    }
    var max = niceMax(peak || 1024);

    var series = [
      { values: up, color: colors.green, alpha: 0.22, width: 1.6 },
      { values: down, color: colors.accent, alpha: 0.30, width: 2 }
    ];

    for (var s = 0; s < series.length; s++) {
      var item = series[s];
      var built = seriesPath(item.values, width, height, max);
      if (!built) continue;

      var gradient = ctx.createLinearGradient(0, 0, 0, height);
      gradient.addColorStop(0, hexToRgba(item.color, item.alpha));
      gradient.addColorStop(1, hexToRgba(item.color, 0));

      ctx.beginPath();
      ctx.moveTo(built.points[0][0], height);
      for (var p = 0; p < built.points.length; p++) {
        ctx.lineTo(built.points[p][0], built.points[p][1]);
      }
      ctx.lineTo(built.points[built.points.length - 1][0], height);
      ctx.closePath();
      ctx.fillStyle = gradient;
      ctx.fill();

      var line = new Path2D(built.d);
      ctx.strokeStyle = item.color;
      ctx.lineWidth = item.width;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke(line);

      var last = built.points[built.points.length - 1];
      ctx.beginPath();
      ctx.arc(last[0], last[1], item.width === 2 ? 2.6 : 2, 0, Math.PI * 2);
      ctx.fillStyle = item.color;
      ctx.fill();
    }

    if (hoverIndex >= 0 && hoverIndex < count) {
      var stepX = width / Math.max(1, count - 1);
      var x = hoverIndex * stepX;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, height);
      ctx.strokeStyle = colors.hair;
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }

  function hexToRgba(color, alpha) {
    var value = String(color).trim();
    if (value.charAt(0) !== '#') return value;
    if (value.length === 4) {
      value = '#' + value[1] + value[1] + value[2] + value[2] + value[3] + value[3];
    }
    var int = parseInt(value.slice(1), 16);
    var r = (int >> 16) & 255;
    var g = (int >> 8) & 255;
    var b = int & 255;
    return 'rgba(' + r + ',' + g + ',' + b + ',' + alpha + ')';
  }

  canvas.addEventListener('mousemove', function (event) {
    var box = canvas.parentNode;
    var rect = box.getBoundingClientRect();
    var count = Math.max(lastSeries.down.length, lastSeries.up.length);
    if (count < 2) return;
    var ratio = Math.min(Math.max(0, event.clientX - rect.left) / rect.width, 1);
    var index = Math.round(ratio * (count - 1));
    hoverIndex = index;
    var down = lastSeries.down[index] || 0;
    var up = lastSeries.up[index] || 0;
    var ago = Math.round((count - 1 - index));
    tip.innerHTML =
      '<div class="row"><span><i style="background:var(--accent)"></i>in</span><b>' +
      esc(fmtRate(down)) + '/s</b></div>' +
      '<div class="row"><span><i style="background:var(--green)"></i>out</span><b>' +
      esc(fmtRate(up)) + '/s</b></div>' +
      '<div class="row" style="color:var(--text-3)"><span>t</span><span>' +
      (ago === 0 ? 'now' : ago + 's ago') + '</span></div>';
    tip.style.left = (rect.width * ratio) + 'px';
    tip.style.top = '4px';
    tip.style.opacity = '1';
    drawChart();
  });

  canvas.addEventListener('mouseleave', function () {
    hoverIndex = -1;
    tip.style.opacity = '0';
    drawChart();
  });

  window.addEventListener('resize', function () { drawChart(); });

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      try {
        document.execCommand('copy') ? resolve() : reject(new Error('copy failed'));
      } catch (error) {
        reject(error);
      } finally {
        document.body.removeChild(area);
      }
    });
  }

  var CHECK_ICON =
    '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.9" ' +
    'stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 8.6l3 2.9 6-6.6"></path></svg>';

  document.addEventListener('click', function (event) {
    var button = event.target.closest('[data-copy]');
    if (!button) return;
    var source = $(button.dataset.copy);
    if (!source) return;
    var original = button.innerHTML;
    copyText(source.textContent.trim()).then(function () {
      button.innerHTML = CHECK_ICON;
      button.dataset.done = '1';
      setTimeout(function () {
        button.innerHTML = original;
        button.dataset.done = '0';
      }, 1500);
    }).catch(function () {});
  });

  var STATES = {
    connected:  { label: '已连接',   word: '已连接' },
    connecting: { label: '连接中',   word: '连接中' },
    starting:   { label: '启动中',   word: '启动中' },
    closed:     { label: '已断开',   word: '已断开' },
    error:      { label: '出错',     word: '出错' }
  };

  var pill = $('pill');
  var stateLabel = $('state');
  var lastGood = 0;

  function renderStatus(data) {
    var state = STATES[data.state] || { label: data.state || '未知', word: data.state || '未知' };
    pill.dataset.state = data.state || 'starting';
    stateLabel.textContent = state.label;
    $('state-word').textContent = state.word;

    var sub = [];
    if (data.gateway) sub.push('<span class="mono">' + esc(data.gateway) + '</span>');
    if (data.tls) sub.push(esc(data.tls));
    if (data.profile) sub.push(esc(data.profile));
    if (data.identity && data.identity.indexOf('off') !== 0) sub.push('设备标识为自行编造');
    $('state-sub').innerHTML = sub.length
      ? sub.join('<span class="sep">·</span>')
      : '等待网关响应';

    var rate = data.rate || {};
    var down = splitRate(rate.down || 0);
    var up = splitRate(rate.up || 0);
    $('m-down').innerHTML = esc(down[0]) + '<span class="u">' + esc(down[1]) + '/s</span>';
    $('m-up').innerHTML = esc(up[0]) + '<span class="u">' + esc(up[1]) + '/s</span>';

    var streams = data.streams || {};
    $('m-open').textContent = streams.open || 0;
    $('m-uptime').textContent = fmtDuration(data.uptime);

    lastSeries.down = rate.down_hist || [];
    lastSeries.up = rate.up_hist || [];
    drawChart();

    renderStreams(data.active || []);
    $('streams-hint').textContent =
      '已建立 ' + (streams.opened || 0) + ' · 已关闭 ' + (streams.closed || 0);

    var identity = data.identity || 'off';
    $('s-identity').innerHTML = identity.indexOf('off') === 0
      ? '<span class="tag off">关闭</span>'
      : '<span class="tag on">' + esc(identity.replace(/^[a-z]+:\s*/i, '')) + '</span>';
    $('s-gw').textContent = data.gateway || '—';
    $('s-tls').textContent = data.tls || '—';
    $('s-profile').textContent = data.profile || '—';
    $('s-clientid').textContent = data.clientid ? data.clientid.slice(0, 10) + '…' : '—';

    var conns = data.conns || {};
    var bits = [];
    bits.push((conns.socks5 || 0) + ' 条 SOCKS');
    bits.push((conns.http || 0) + ' 条 HTTP');
    if (conns.rejected) bits.push('已拒绝 ' + conns.rejected);
    $('s-conns').textContent = bits.join(' · ');

    var endpoints = data.listeners || {};
    var shown = 0;
    if (endpoints.socks5) {
      $('ep-socks').textContent = '127.0.0.1:' + endpoints.socks5;
      shown++;
    } else {
      $('ep-socks').parentNode.hidden = true;
    }
    if (endpoints.http) {
      $('ep-http').textContent = '127.0.0.1:' + endpoints.http;
      shown++;
    } else {
      $('ep-http').parentNode.hidden = true;
    }
    $('endpoints').hidden = shown === 0;

    var errors = data.errors || {};
    var banner = $('banner');
    if (errors.count) {
      banner.classList.add('show');
      $('banner-text').textContent =
        '发生 ' + errors.count + ' 次错误 —— 最近一次：' + (errors.last || '未知');
    } else {
      banner.classList.remove('show');
    }

    lastGood = Date.now();
  }

  function renderStreams(rows) {
    var host = $('streams');
    var empty = $('streams-empty');
    var card = host.closest('.streams');
    if (card) card.dataset.empty = rows.length ? '0' : '1';
    if (!rows.length) {
      host.innerHTML = '';
      empty.classList.add('show');
      return;
    }
    empty.classList.remove('show');
    var html = '';
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i];
      html +=
        '<div class="stream-row">' +
        '<span class="cid">' + esc(row.conn) + '</span>' +
        '<span class="dest" title="' + esc(row.dest) + '">' + esc(row.dest) + '</span>' +
        '<span class="n">' + esc(fmtDuration(row.age)) + '</span>' +
        '<span class="n">' + esc(fmtBytes(row.down)) + '</span>' +
        '<span class="n up">' + esc(fmtBytes(row.up)) + '</span>' +
        '</div>';
    }
    host.innerHTML = html;
  }

  var logBox = $('log');
  var logSeq = 0;
  var logCount = 0;

  function appendLog(lines) {
    if (!lines || !lines.length) return;
    if (logCount === 0) logBox.innerHTML = '';
    var pinned = logBox.scrollTop + logBox.clientHeight >= logBox.scrollHeight - 42;
    var html = '';
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i];
      html +=
        '<div class="log-line" data-level="' + esc(line.level) + '">' +
        '<span class="t">' + esc(line.t) + '</span>' +
        '<span class="m">' + esc(line.m) + '</span>' +
        '</div>';
    }
    logBox.insertAdjacentHTML('beforeend', html);
    logCount += lines.length;
    while (logBox.childElementCount > 260) logBox.removeChild(logBox.firstElementChild);
    if (pinned) logBox.scrollTop = logBox.scrollHeight;
  }

  function pollLogs() {
    api('/api/logs?after=' + logSeq).then(function (payload) {
      if (typeof payload.seq === 'number') logSeq = payload.seq;
      appendLog(payload.lines);
      setTimeout(pollLogs, 1600);
    }).catch(function () {
      setTimeout(pollLogs, 4000);
    });
  }

  function offline() {
    if (Date.now() - lastGood < 5000) return;
    pill.dataset.state = 'error';
    stateLabel.textContent = 'Dashboard offline';
    $('state-word').textContent = 'No response';
    $('state-sub').textContent = 'the dashboard API is not answering';
  }

  function poll() {
    api('/api/status').then(function (data) {
      renderStatus(data);
      setTimeout(poll, 1200);
    }).catch(function () {
      offline();
      setTimeout(poll, 3000);
    });
  }

  api('/api/meta').then(function (meta) {
    var version = meta.version || '';
    $('ver').textContent = version ? 'v' + version : '';
    $('ver2').textContent = version ? 'v' + version : '';
    if (meta.demo) {
      var badge = document.createElement('span');
      badge.className = 'tag on';
      badge.textContent = 'demo';
      badge.style.marginLeft = '4px';
      $('ver').parentNode.insertBefore(badge, $('ver').nextSibling);
    }
  }).catch(function () {});

  requestAnimationFrame(placeThumb);
  poll();
  pollLogs();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    import sys

    sys.stdout.write(INDEX_HTML)
