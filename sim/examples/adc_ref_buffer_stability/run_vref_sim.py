"""Stability simulation of the Series-M's ADC reference buffer (OPA328 driving the VREFHI capacitors).

What it does:
  1. Fetches TI's OPA328 PSpice model into sim/models/ if it isn't there (TI copyright: not committed).
  2. Writes one SPICE netlist per case into sim/out/.
  3. Runs each through KiCad's own simulator engine (ngspice.dll, the same engine as KiCad's Simulator window).
  4. AC: loop gain T(f), phase margin at the crossover. Transient: VREFHI response to an ADC-like load step.
  5. Writes results.md and Bode / step plots (SVG) next to this script.

Run:  python hardware/series-m/sim/run_vref_sim.py
Needs: KiCad 10 installed at the default path. Standard-library Python only.

Method (theory doc 5.3, Series-M doc next steps):
  Loop gain is measured by breaking the follower's feedback at the op-amp's IN- with a huge inductor (closes the
  loop at DC so the bias point is right) and injecting AC through a huge capacitor. Then T = -V(out)/V(inm), and
  phase margin = 180 deg + phase(T) where |T| = 1.
"""
import cmath, ctypes, io, math, os, sys, urllib.request, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS, OUT = HERE / "models", HERE / "out"
MODEL = MODELS / "OPAx328.LIB"
MODEL_URL = "https://www.ti.com/lit/zip/SBOMC39"          # TI "OPAx328 PSpice Model (Rev. A)"
NGSPICE = Path(os.environ.get("KICAD_BIN", r"C:\Program Files\KiCad\10.0\bin")) / "ngspice.dll"

ESR_CAP, ESL_CAP = 3e-3, 0.5e-9   # a real 22 uF 0805 X7R: a few mOhm, ~0.5 nH (typical datasheet values)

# (name, description, number of branches, series R per branch, C per branch, extra notes)
CASES = [
    ("A1_one_22u_0R2", "1 x (22 uF + 0.2 Ohm): SBOA558's example, as a sanity check against TI's 79 deg", 1, 0.2, 22e-6),
    ("A4_four_22u_0R2", "4 x (22 uF + 0.2 Ohm): the Series-M design (one per VREFHI pin)", 4, 0.2, 22e-6),
    ("A4_four_22u_noR", "4 x 22 uF, no added R (only the caps' ~3 mOhm ESR): why the 0.2 Ohm is there", 4, 0.0, 22e-6),
    ("A4_four_2u2_0R56", "4 x (2.2 uF + 0.56 Ohm): the 12-bit alternative (TI's OPA320 characterized values)", 4, 0.56, 2.2e-6),
]


def fetch_model():
    if MODEL.exists():
        return
    MODELS.mkdir(parents=True, exist_ok=True)
    print(f"Downloading the OPA328 model from {MODEL_URL}")
    req = urllib.request.Request(MODEL_URL, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=60).read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        MODEL.write_bytes(z.read("OPAx328.LIB"))


def ngspice_model():
    """Local copy of TI's model with one ngspice fix. ngspice's translation of PSpice VSWITCH switches inside
    subcircuits fails ("unable to find definition of model xu1.x_s1:a_s1"), so rewrite each VSWITCH model as
    ngspice's native SW switch with the same thresholds: VT = (VON + VOFF) / 2, VH = (VON - VOFF) / 2."""
    import re
    fixed = MODELS / "OPAx328_ngspice.lib"
    text = MODEL.read_text(encoding="latin-1")
    num = lambda s: float(re.sub(r"(?i)(mv|v)$", "", s)) * (1e-3 if s.lower().endswith("mv") else 1)
    unit = {"M": 1e-3, "G": 1e9, "MEG": 1e6, "K": 1e3}

    def val(s):
        m = re.fullmatch(r"(?i)([-+.\dE]+)(MEG|M|G|K)?", s)
        return float(m.group(1)) * unit.get((m.group(2) or "").upper(), 1)

    def repl(m):
        p = {k.upper(): v for k, v in re.findall(r"(\w+)\s*=\s*([^\s()]+)", m.group(2))}
        von, voff = num(p["VON"]), num(p["VOFF"])
        return (f".MODEL {m.group(1)} SW(RON={val(p['RON'])} ROFF={val(p['ROFF'])} "
                f"VT={(von + voff) / 2} VH={(von - voff) / 2})")

    text, n = re.subn(r"(?im)^\.MODEL\s+(\S+)\s+VSWITCH\s*\(?([^)\n]*)\)?\s*$", repl, text)
    assert n >= 4, f"expected the VSWITCH models (_S1, _S2, ESD_SW...), rewrote {n}"
    fixed.write_text(text, encoding="latin-1")
    return fixed


def netlist(name, n, r, c, analysis):
    """Buffer A: REF5030 (ideal 3.0 V) -> 1 k -> OPA328 follower on +3V3A -> n x (C + R) to GND."""
    lines = [f"* Series-M VREFHI buffer: {name}", f'.include "{(MODELS / "OPAx328_ngspice.lib").as_posix()}"',
             "VCC vcc 0 DC 3.3", "VREF ref 0 DC 3.0", "R301 ref inp 1k",
             "XU1 inp inm vcc 0 out OPAx328"]
    if analysis == "ac":
        lines += ["LBRK out inm 1k", "CINJ inj inm 1k", "VINJ inj 0 DC 0 AC 1"]
    else:
        lines += ["RFB out inm 1m"]
    for i in range(n):
        if r > 0:
            lines += [f"RS{i} out e{i} {r}", f"RESR{i} e{i} f{i} {ESR_CAP}"]
        else:
            lines += [f"RESR{i} out f{i} {ESR_CAP}"]
        lines += [f"LESL{i} f{i} g{i} {ESL_CAP}", f"C{i} g{i} 0 {c}"]
    if analysis == "tran":
        # ADC-like load: 1 mA drawn from VREFHI, switched on at 1 ms (4 ADCs x ~190 uA average, rounded up)
        lines += ["ILOAD out 0 PULSE(0 1m 1m 10n 10n 5m 10m)"]
    lines += [".end"]
    return "\n".join(lines) + "\n"


class NgSpice:
    """Minimal driver for ngspice's shared-library API (the DLL KiCad ships)."""
    SEND_CHAR = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
    SEND_STAT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
    EXIT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
    BG = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)

    def __init__(self):
        os.add_dll_directory(str(NGSPICE.parent))
        self.lib = ctypes.CDLL(str(NGSPICE))
        self.log = []
        self._cbs = (self.SEND_CHAR(self._out), self.SEND_STAT(lambda *a: 0),
                     self.EXIT(lambda *a: 0), self.BG(lambda *a: 0))
        self.lib.ngSpice_Init(self._cbs[0], self._cbs[1], self._cbs[2], None, None, self._cbs[3], None)
        self.lib.ngSpice_Command.argtypes = [ctypes.c_char_p]

    def _out(self, text, _id, _user):
        self.log.append(text.decode(errors="replace"))
        return 0

    def cmd(self, c):
        self.lib.ngSpice_Command(c.encode())


def read_wrdata(path, complex_cols):
    rows = []
    for line in Path(path).read_text().splitlines():
        parts = line.split()
        try:
            vals = [float(p) for p in parts]
        except ValueError:
            continue                      # header line
        rows.append(vals)
    return rows


def run_case(ng, name, n, r, c):
    OUT.mkdir(exist_ok=True)
    res = {}
    # --- AC loop gain
    cir = OUT / f"{name}_ac.cir"
    cir.write_text(netlist(name, n, r, c, "ac"), encoding="utf-8")
    dat = OUT / f"{name}_ac.txt"
    ng.cmd("remcirc"); ng.cmd("destroy all")
    ng.cmd(f"source {cir.as_posix()}")
    ng.cmd("ac dec 100 10 100meg")
    ng.cmd(f"wrdata {dat.as_posix()} v(out) v(inm)")
    rows = read_wrdata(dat, True)
    f, T = [], []
    for row in rows:     # wr_singlescale: freq, re(out), im(out), re(inm), im(inm)
        vout, vinm = complex(row[1], row[2]), complex(row[3], row[4])
        f.append(row[0]); T.append(-vout / vinm)
    mag_db = [20 * math.log10(abs(t)) for t in T]
    ph = [math.degrees(cmath.phase(t)) for t in T]
    # unwrap
    for i in range(1, len(ph)):
        while ph[i] - ph[i - 1] > 180: ph[i] -= 360
        while ph[i] - ph[i - 1] < -180: ph[i] += 360
    fc, pm = None, None
    for i in range(1, len(f)):
        if mag_db[i - 1] > 0 >= mag_db[i]:
            k = mag_db[i - 1] / (mag_db[i - 1] - mag_db[i])
            fc = f[i - 1] * (f[i] / f[i - 1]) ** k
            pm = 180 + ph[i - 1] + k * (ph[i] - ph[i - 1])
            break
    res.update(f=f, mag=mag_db, ph=ph, fc=fc, pm=pm)
    # --- transient load step
    cir = OUT / f"{name}_tran.cir"
    cir.write_text(netlist(name, n, r, c, "tran"), encoding="utf-8")
    dat = OUT / f"{name}_tran.txt"
    ng.cmd("remcirc"); ng.cmd("destroy all")
    ng.cmd(f"source {cir.as_posix()}")
    ng.cmd("tran 100n 4m 0 200n")
    ng.cmd(f"wrdata {dat.as_posix()} v(out)")
    rows = read_wrdata(dat, False)
    t = [r_[0] for r_ in rows]; v = [r_[1] for r_ in rows]
    pre = [vv for tt, vv in zip(t, v) if 0.8e-3 < tt < 1e-3]
    post = [vv for tt, vv in zip(t, v) if tt > 1e-3]
    v0 = sum(pre) / len(pre)
    res.update(t=t, v=v, v0=v0, dip=(v0 - min(post)) * 1e6, settle=v[-1])
    return res


def svg_plot(path, title, series, xlog, xlabel, ylabel, yr=None, hline=None):
    W, H, L, B, Rm, Tm = 640, 300, 70, 45, 20, 30
    xs = [x for s in series for x in s[1]]; ys = [y for s in series for y in s[2]]
    fx = (lambda x: math.log10(x)) if xlog else (lambda x: x)
    x0, x1 = fx(min(xs)), fx(max(xs))
    y0, y1 = yr if yr else (min(ys), max(ys))
    px = lambda x: L + (fx(x) - x0) / (x1 - x0) * (W - L - Rm)
    py = lambda y: Tm + (y1 - y) / (y1 - y0) * (H - Tm - B)
    colors = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="11">',
         f'<rect width="{W}" height="{H}" fill="white"/>', f'<text x="{W/2}" y="18" text-anchor="middle" font-size="13">{title}</text>',
         f'<rect x="{L}" y="{Tm}" width="{W-L-Rm}" height="{H-Tm-B}" fill="none" stroke="#888"/>',
         f'<text x="{W/2}" y="{H-8}" text-anchor="middle">{xlabel}</text>',
         f'<text x="14" y="{H/2}" text-anchor="middle" transform="rotate(-90 14 {H/2})">{ylabel}</text>']
    if xlog:
        for d in range(math.ceil(x0), math.floor(x1) + 1):
            X = L + (d - x0) / (x1 - x0) * (W - L - Rm)
            o.append(f'<line x1="{X}" y1="{Tm}" x2="{X}" y2="{H-B}" stroke="#eee"/><text x="{X}" y="{H-B+14}" text-anchor="middle">1e{d}</text>')
    else:
        for k in range(6):
            xv = x0 + k * (x1 - x0) / 5
            X = px(xv)
            o.append(f'<line x1="{X}" y1="{Tm}" x2="{X}" y2="{H-B}" stroke="#eee"/><text x="{X}" y="{H-B+14}" text-anchor="middle">{xv:.4g}</text>')
    for k in range(5):
        y = y0 + k * (y1 - y0) / 4
        o.append(f'<line x1="{L}" y1="{py(y)}" x2="{W-Rm}" y2="{py(y)}" stroke="#eee"/><text x="{L-4}" y="{py(y)+4}" text-anchor="end">{y:.4g}</text>')
    if hline is not None:
        o.append(f'<line x1="{L}" y1="{py(hline)}" x2="{W-Rm}" y2="{py(hline)}" stroke="#000" stroke-dasharray="4 3"/>')
    for i, (label, sx, sy) in enumerate(series):
        pts = " ".join(f"{px(x):.1f},{py(min(max(y, y0), y1)):.1f}" for x, y in zip(sx, sy))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{colors[i % 4]}" stroke-width="1.5"/>')
        o.append(f'<text x="{L+8}" y="{Tm+14+13*i}" fill="{colors[i % 4]}">{label}</text>')
    o.append("</svg>")
    Path(path).write_text("\n".join(o), encoding="utf-8")


def main():
    fetch_model()
    ngspice_model()
    ng = NgSpice()
    # The shared library doesn't read spinit, so load KiCad's XSPICE code models by hand (PSpice-compatibility
    # translations can need them). ngspice's codemodel command can't take a path with spaces ("Program Files"),
    # so copy them under out/.
    OUT.mkdir(exist_ok=True)
    for cm in ("analog.cm", "spice2poly.cm", "digital.cm"):
        dst = OUT / cm
        dst.write_bytes((NGSPICE.parent.parent / "lib" / "ngspice" / cm).read_bytes())
        ng.cmd(f"codemodel {dst.as_posix()}")
    ng.cmd("set ngbehavior=psa")      # read PSpice-syntax models (TI's) in ngspice
    ng.cmd("set wr_singlescale"); ng.cmd("set wr_vecnames")
    results = {}
    for name, desc, n, r, c in CASES:
        try:
            results[name] = run_case(ng, name, n, r, c)
        except FileNotFoundError:
            OUT.mkdir(exist_ok=True)
            (OUT / "ngspice.log").write_text("".join(l + "\n" for l in ng.log), encoding="utf-8")
            sys.exit(f"{name}: ngspice produced no output; see {OUT / 'ngspice.log'}")
        rr = results[name]
        print(f"{name}: crossover {rr['fc'] and rr['fc']/1e3:.1f} kHz, phase margin {rr['pm'] and round(rr['pm'], 1)} deg, "
              f"1 mA step dip {rr['dip']:.1f} uV")
    svg_plot(HERE / "bode_gain.svg", "Loop gain |T| (dB)", [(n, results[n]["f"], results[n]["mag"]) for n, *_ in CASES],
             True, "Frequency (Hz)", "dB", (-60, 120), hline=0)
    svg_plot(HERE / "bode_phase.svg", "Loop gain phase (deg); phase margin = 180 + phase at 0 dB",
             [(n, results[n]["f"], results[n]["ph"]) for n, *_ in CASES], True, "Frequency (Hz)", "deg", (-270, 0), hline=-180)
    def step_series(n):
        rr = results[n]
        pts = [(t * 1e3, (v - rr["v0"]) * 1e6) for t, v in zip(rr["t"], rr["v"]) if 0.98e-3 <= t <= 1.5e-3]
        stride = max(1, len(pts) // 1500)                     # keep the SVG small
        return n, [p[0] for p in pts[::stride]], [p[1] for p in pts[::stride]]
    svg_plot(HERE / "step.svg", "VREFHI change with a 1 mA load step at 1 ms (µV from its resting value)",
             [step_series(n) for n, *_ in CASES], False, "Time (ms)", "µV", (-300, 100), hline=0)
    md = ["# VREFHI buffer stability: results (generated)", "",
          "Generated by `run_vref_sim.py`. Re-run after changing the circuit; don't edit by hand.", "",
          "| Case | Description | Crossover | Phase margin | 1 mA step dip |", "|---|---|---|---|---|"]
    for name, desc, *_ in CASES:
        rr = results[name]
        fc = f"{rr['fc']/1e3:.1f} kHz" if rr["fc"] else "none"
        pm = f"**{rr['pm']:.0f}°**" if rr["pm"] is not None else "n/a"
        md.append(f"| `{name}` | {desc} | {fc} | {pm} | {rr['dip']:.0f} µV |")
    md += ["", "![Loop gain](bode_gain.svg)", "", "![Loop phase](bode_phase.svg)", "", "![Load step](step.svg)", ""]
    (HERE / "results.md").write_text("\n".join(md), encoding="utf-8")
    (OUT / "ngspice.log").write_text("".join(l + "\n" for l in ng.log), encoding="utf-8")


if __name__ == "__main__":
    main()
