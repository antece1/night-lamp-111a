# Builds index.html (bilingual 中文 / English) plus standalone SVGs (for the PNG export) of the
# Physics 111A "Adaptive Spectrum Night Lamp" (Michael An & Jason Lei, demo 2025-12-11),
# redrawn from the schematics in the final presentation (partly hand-drawn, all hand-annotated).
#   Figure 1: the six modules, each in its own box (as on the slides).
#   Figure 2: the same circuit combined on one supply rail.
#   Blue dots: animated (conventional) current flow for the selected state.
# Solid lines = drawn on the slides. Dashed = not drawn clearly there; filled in by inference.
# Run:  python -I build_schematic.py      (PNG export: see README.md)
import html, json, os

out = []      # svg pieces of the figure being built
FL = []       # current-flow polylines of the figure being built (drawn on top)
PARTS = {}    # id -> bilingual info for the click panel


def esc(s):
    return html.escape(s, quote=True)


def add(s):
    out.append(s)


def pts_str(pts):
    return " ".join(f"{x},{y}" for x, y in pts)


def wire(pts, cls="w", dash=False):
    add(f'<polyline class="{cls}{" dash" if dash else ""}" points="{pts_str(pts)}"/>')


def flow(fid, pts, weak=False):
    FL.append(f'<polyline class="flow{" weak" if weak else ""}" data-flow="{fid}" points="{pts_str(pts)}"/>')


def dot(x, y):
    add(f'<circle class="dot" cx="{x}" cy="{y}" r="3.6"/>')


def T(x, y, zh, en=None, cls="t", anchor="start", attrs=""):
    """Text; with en given, writes a zh copy and an en copy (CSS shows one)."""
    if en is None:
        add(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{attrs}>{esc(zh)}</text>')
    else:
        add(f'<text class="{cls} zh" x="{x}" y="{y}" text-anchor="{anchor}"{attrs}>{esc(zh)}</text>')
        add(f'<text class="{cls} en" x="{x}" y="{y}" text-anchor="{anchor}"{attrs}>{esc(en)}</text>')


def part_open(pid, box):
    x0, y0, x1, y1 = box
    n = PARTS[pid]["name"]
    add(f'<g class="part" data-id="{pid}" tabindex="0" role="button" aria-label="{esc(n[0] + " / " + n[1])}">')
    add(f'<rect class="hit" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="6"/>')


def part_close():
    add('</g>')


# ---------- symbols ----------
def resistor_v(x, y1, y2, dash=False):
    h = (y2 - y1) / 6
    p = [(x, y1)] + [(x + (8 if i % 2 == 0 else -8), y1 + h * (i + 0.5)) for i in range(6)] + [(x, y2)]
    wire(p, dash=dash)


def resistor_h(x1, x2, y, dash=False):
    w = (x2 - x1) / 6
    p = [(x1, y)] + [(x1 + w * (i + 0.5), y + (-8 if i % 2 == 0 else 8)) for i in range(6)] + [(x2, y)]
    wire(p, dash=dash)


def pot_arrow(x1, y1, x2, y2, dash=False):
    add(f'<line class="w{" dash" if dash else ""}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#arr)"/>')


def led_v(x, ya, yk, color, lid, dash=False):
    """Anode at ya (top), cathode at yk (bottom); the triangle points in the current direction."""
    m = (ya + yk) / 2
    add(f'<circle class="halo" data-led="{lid}" cx="{x}" cy="{m}" r="17" style="--c:{color}"/>')
    add(f'<polygon class="ledbody" data-led="{lid}" style="--c:{color}" points="{x-10},{m-8} {x+10},{m-8} {x},{m+8}"/>')
    add(f'<line class="w" x1="{x-10}" y1="{m+8}" x2="{x+10}" y2="{m+8}"/>')
    wire([(x, ya), (x, m - 8)], dash=dash)
    wire([(x, m + 8), (x, yk)], dash=dash)
    for dy in (-6, 2):
        add(f'<line class="w thin" x1="{x+13}" y1="{m+dy}" x2="{x+24}" y2="{m+dy-8}" marker-end="url(#arrs)"/>')


def bjt(cx, cy, kind="npn", photo=False, qid=None, label=None):
    """Circle r=22. npn: C top, E bottom. pnp: E top, C bottom. Base lead starts at cx-30."""
    add(f'<circle class="body" cx="{cx}" cy="{cy}" r="22"/>')
    add(f'<line class="w thick" x1="{cx-8}" y1="{cy-14}" x2="{cx-8}" y2="{cy+14}"/>')
    add(f'<line class="w" x1="{cx-8}" y1="{cy-7}" x2="{cx+12}" y2="{cy-20}"/>')
    add(f'<line class="w" x1="{cx-8}" y1="{cy+7}" x2="{cx+12}" y2="{cy+20}"/>')
    wire([(cx + 12, cy - 20), (cx + 12, cy - 40)])
    wire([(cx + 12, cy + 20), (cx + 12, cy + 40)])
    if kind == "npn":   # arrow on the emitter leg, pointing out
        add(f'<polygon class="fill" points="{cx+12},{cy+20} {cx+1},{cy+19} {cx+7},{cy+11}"/>')
        letters = (("C", -27), ("E", 37))
    else:               # pnp with the emitter on top; arrow points in toward the base bar
        add(f'<polygon class="fill" points="{cx-6},{cy-8} {cx+2},{cy-17} {cx+5},{cy-9}"/>')
        letters = (("E", -27), ("C", 37))
    if photo:
        for dy in (-12, 0):
            add(f'<line class="w thin" x1="{cx-46}" y1="{cy+dy-14}" x2="{cx-26}" y2="{cy+dy-2}" marker-end="url(#arrs)"/>')
    else:
        wire([(cx - 30, cy), (cx - 8, cy)])
        T(cx - 27, cy - 5, "B", cls="pin", anchor="end")
    for k, dy in letters:
        T(cx + 16, cy + dy, k, cls="pin")
    if label:
        T(cx + 28, cy + 4, label[0], label[1], "lbl")
    if qid:
        add(f'<text class="badge" data-q="{qid}" x="{cx+28}" y="{cy+22}"></text>')


def q_tb(cx, cy):
    """Current path through a transistor from its top pin to its bottom pin."""
    return [(cx + 12, cy - 40), (cx + 12, cy - 20), (cx - 6, cy - 7), (cx - 6, cy + 7), (cx + 12, cy + 20), (cx + 12, cy + 40)]


def q_be(cx, cy):
    """NPN base current: base lead to the emitter (bottom)."""
    return [(cx - 30, cy), (cx - 8, cy), (cx + 12, cy + 20), (cx + 12, cy + 40)]


def cap_polar_v(x, ytop, ybot):
    m = (ytop + ybot) / 2
    wire([(x, ytop), (x, m - 4)])
    add(f'<line class="w thick" x1="{x-11}" y1="{m-4}" x2="{x+11}" y2="{m-4}"/>')
    add(f'<path class="w thick nofill" d="M{x-11},{m+7} Q{x},{m+1} {x+11},{m+7}"/>')
    wire([(x, m + 4), (x, ybot)])
    T(x - 20, m - 6, "+", cls="plus")


def cap_polar_h(x1, x2, y):
    m = (x1 + x2) / 2
    wire([(x1, y), (m - 4, y)])
    add(f'<line class="w thick" x1="{m-4}" y1="{y-11}" x2="{m-4}" y2="{y+11}"/>')
    add(f'<path class="w thick nofill" d="M{m+7},{y-11} Q{m+1},{y} {m+7},{y+11}"/>')
    wire([(m + 4, y), (x2, y)])
    T(m - 15, y - 12, "+", cls="plus")


def switch_v(x, y1, y2, dash=False):
    add(f'<circle class="pin-o" cx="{x}" cy="{y1+6}" r="3"/>')
    add(f'<circle class="pin-o" cx="{x}" cy="{y2-6}" r="3"/>')
    add(f'<line class="w{" dash" if dash else ""}" x1="{x}" y1="{y2-6}" x2="{x+1}" y2="{y1+9}"/>')   # drawn closed
    wire([(x, y1), (x, y1 + 3)], dash=dash)
    wire([(x, y2 - 3), (x, y2)], dash=dash)


def gnd(x, y, dash=False):
    wire([(x, y), (x, y + 8)], dash=dash)
    for i, w in enumerate((14, 9, 4)):
        add(f'<line class="w" x1="{x-w}" y1="{y+8+i*5}" x2="{x+w}" y2="{y+8+i*5}"/>')


def vcc(x, y, label):
    add(f'<polygon class="fill" points="{x-7},{y+2} {x+7},{y+2} {x},{y-9}"/>')
    T(x, y - 14, label, cls="rail", anchor="middle")


def box(ox, oy, w, h, mod, title, sub):
    add(f'<rect class="mod" x="{ox}" y="{oy}" width="{w}" height="{h}" rx="10" style="--m:var(--{mod})"/>')
    T(ox + 14, oy + 26, title[0], title[1], "mtitle", attrs=f' style="--m:var(--{mod})"')
    T(ox + 14, oy + 46, sub[0], sub[1], "msub")


def zone(x0, x1, mod, tag):
    add(f'<rect class="zone" x="{x0}" y="40" width="{x1-x0}" height="700" rx="12" style="--m:var(--{mod})"/>')
    T(x0 + 12, 66, tag[0], tag[1], "ztag", attrs=f' style="--m:var(--{mod})"')


# ---------- part descriptions (bilingual) ----------
SRC = {"orig": ("原图", "From the slides"), "mix": ("原图 + 推断", "Slides + inference"), "inf": ("推断", "Inference")}


def P(pid, name, looks, role, note=("", ""), src="orig"):
    PARTS[pid] = dict(name=name, looks=looks, role=role, note=note, src=SRC[src])


LOOK_PT = ("外形像一颗 LED，但是深色塑料壳；只有 2 条腿（C、E），没有基极腿——光就是它的“基极电流”。",
           "Looks like an LED but with a dark plastic body; only 2 legs (C and E), no base leg: light acts as its base current.")
LOOK_MJE = ("黑色扁平塑料方块（TO-126），一面有金属片和安装孔，3 条腿。印字面朝自己，从左到右是 E-C-B（第 9 页左上角画的就是它）。常见 TO-92 小管（比如 2N3904）是 E-B-C，顺序不一样，插错脚是常见错误。",
            "Flat black plastic package (TO-126) with a metal tab and a mounting hole, 3 legs. With the printed face toward you the pins read E-C-B, left to right (the sketch at the top left of slide 9). Many small TO-92 transistors (e.g. the 2N3904) use E-B-C instead, so mixing them up is a common mistake.")
LOOK_CAN = ("银色小金属罐（TO-39），底边有一个小凸舌，凸舌旁边那条腿是发射极 E。2N2219A 和 2N2905A 长得一模一样，只能看印字或用万用表二极管档分。",
            "Small silver metal can (TO-39) with a little tab on the rim; the leg next to the tab is the emitter E. The 2N2219A and 2N2905A look identical: read the marking or check with a multimeter's diode mode.")
LOOK_R = ("米色或蓝色小圆柱，两头各一条腿，身上有色环表示阻值。没有方向。",
          "Small beige or blue cylinder with a leg at each end and color bands for the value. No polarity.")
LOOK_POT = ("蓝色小方块微调电位器，顶上有一个可以用螺丝刀拧的旋钮，3 条腿，中间那条是滑动端（面包板照片里那几个蓝色方块）。",
            "Small blue square trimmer pot with a screwdriver knob on top and 3 legs; the middle leg is the wiper (the blue squares in the breadboard photo).")
LOOK_ECAP = ("黑色或蓝色小圆柱，侧面一条浅色带印着“−”；长脚是 +。有极性，接反会漏电甚至鼓包。",
             "Black or blue cylinder with a light stripe marked “−” down one side; the longer leg is +. Polarized: reversed, it leaks and can bulge.")
LOOK_LED_W = ("5 mm 圆头，2 条腿：长腿是 +（阳极），短腿或壳边平的那一侧是 −（阴极）。白光 LED 正向压降约 3 V。",
              "5 mm round LED with 2 legs: the long leg is + (anode), the short leg or the flat side of the rim is − (cathode). A white LED drops about 3 V.")
LOOK_LED_R = ("5 mm 圆头红色 LED，长腿 +，短腿 −。正向压降约 2 V。", "5 mm round red LED; long leg +, short leg −. Drops about 2 V.")
LOOK_DIP = ("拨码开关（DIP）：黑色小长方块，上面一排小拨杆。", "DIP switch: a small black block with a row of tiny levers.")
NOVAL = ("原图没写阻值。", "No value on the slide.")

P("m1_pt", ("模块 1 光敏三极管 PT1 · LTR-3208E", "Module 1 phototransistor PT1 · LTR-3208E"), LOOK_PT,
  ("把光变成电流：光照越强，C→E 的电流越大。它的 E 直接接第 1 颗管子的基极（node B），所以光电流就是第 1 颗的基极电流。PT1 加第 1 颗相当于一个“光控达林顿”，增益是两颗管子的 β 相乘，所以很灵敏。",
   "Turns light into current: the more light, the more current flows C→E. Its emitter feeds the base of the 1st transistor directly (node B), so the photocurrent is that transistor's base current. PT1 plus the 1st transistor act like a light-controlled Darlington pair: the gains multiply, so it is very sensitive."),
  ("LTR-3208E 是为红外设计的（940 nm 标定，深色壳挡掉可见光），对普通室内 LED 灯光不太敏感。展示第 4 页把 Sensitivity 列为难点之一，两者有没有关系是推断；第 14 页又说光敏管电路做起来很直接。",
   "The LTR-3208E is an infrared part (rated at 940 nm; the dark body blocks visible light), so it responds weakly to ordinary indoor LED lighting. Slide 4 lists sensitivity as a challenge; any link between the two is an inference. Slide 14 calls the phototransistor circuit straightforward."), "mix")
P("m1_r5k", ("模块 1 上拉电阻 5 kΩ", "Module 1 · 5 kΩ pull-up"), LOOK_R,
  ("第 1 颗截止时，电流经它流进第 2 颗的基极，约 (3 − 0.7) / 5 kΩ ≈ 0.46 mA，让第 2 颗饱和；第 1 颗导通时，这个电流被第 1 颗直接导到地，第 2 颗就关了。",
   "When the 1st transistor is off, current flows through this resistor into the 2nd transistor's base: about (3 − 0.7) V / 5 kΩ ≈ 0.46 mA, enough to saturate it. When the 1st transistor is on, it shunts this current to ground and the 2nd transistor turns off."))
P("m1_q1", ("模块 1 第 1 颗 · MJE340（NPN）", "Module 1 · 1st transistor · MJE340 (NPN)"), LOOK_MJE,
  ("反相器。天亮：光电流流进基极 → 饱和 → 集电极被拉到约 0.1 V → 第 2 颗拿不到基极电流。天暗：没有光电流 → 截止 → 5 kΩ 的电流流进第 2 颗的基极。",
   "Inverter. Bright: photocurrent flows into its base → it saturates → its collector drops to about 0.1 V → the 2nd transistor gets no base current. Dark: no photocurrent → it turns off → the 5 kΩ current flows into the 2nd transistor's base."),
  ("原图手写“fkc29 mje340”；fkc29 很可能是管壳上的其他印字（批号之类），型号按 MJE340 处理。第 9 页那句 “low light increases the base current” 指的是第 2 颗：天暗 → 第 1 颗截止 → 5 kΩ 的电流流进第 2 颗的基极。",
   "The slide is hand-labelled “fkc29 mje340”; “fkc29” is probably another marking on the case (a lot code or similar), so the part is treated as an MJE340. Slide 9's “low light increases the base current” refers to the 2nd transistor: darkness turns the 1st off, so the 5 kΩ current flows into the 2nd one's base."), "mix")
P("m1_q2", ("模块 1 第 2 颗 · MJE340（NPN）", "Module 1 · 2nd transistor · MJE340 (NPN)"), LOOK_MJE,
  ("白灯的低边开关（low-side switch）：白灯接在电源和它的集电极（node A）之间，它导通就把 node A 拉到地，白灯有电流。天暗时导通 → 白灯亮；天亮时截止 → 白灯灭。",
   "Low-side switch for the white LEDs: the LEDs sit between the supply and its collector (node A). When it conducts, node A is pulled to ground and the LEDs light. Dark → on → LEDs on; bright → off → LEDs off."),
  ("判断它是否真的饱和：I_B × β 要明显大于 I_C。按 3 V 电源、白灯 V_f ≈ 2.8 V、V_CE(sat) ≈ 0.1 V 算，每颗白灯最多约 (3 − 2.8 − 0.1) / 50 ≈ 2 mA，两颗合计几 mA；5 kΩ 给约 0.46 mA，β 只要 > 10 左右就够。",
   "To check saturation, I_B × β must be well above I_C. With a 3 V supply, white-LED V_f ≈ 2.8 V and V_CE(sat) ≈ 0.1 V, each LED gets at most about (3 − 2.8 − 0.1) / 50 ≈ 2 mA, a few mA for both; 0.46 mA of base current needs a β of only about 10."))
P("m1_r50", ("模块 1 限流电阻 50 Ω ×2", "Module 1 · 50 Ω resistors ×2"), LOOK_R,
  ("每颗白灯各串一颗，限制电流：I = (V电源 − V_f − V_CE(sat)) / R。", "One in series with each white LED to set its current: I = (V_supply − V_f − V_CE(sat)) / R."),
  ("白灯 V_f ≈ 2.8–3 V，而电源只有 3 V，余量很小，所以电流对电阻和 V_f 都非常敏感——这很可能就是展示第 14 页写“试电阻来调亮度”是难点的原因（推断）。",
   "A white LED drops about 2.8–3 V and the supply is only 3 V, so there is very little headroom and the current is very sensitive to R and V_f. That is probably why slide 14 lists “trying out resistors to control brightness” as tricky (inference)."), "mix")
P("m1_led", ("模块 1 白灯 ×2", "Module 1 · white LEDs ×2"), LOOK_LED_W,
  ("光控的输出。阳极各经 50 Ω 接电源，阴极连在一起，经亮度电位器（推断位置）接到第 2 颗的集电极（node A）；第 2 颗导通（天暗）时亮。",
   "Output of the light sensor. Anodes go to the supply through 50 Ω each; the cathodes are tied together and go through the brightness pot (position inferred) to the 2nd transistor's collector (node A). They light when the 2nd transistor is on (dark)."), src="mix")
P("m1_pot", ("模块 1 亮度电位器", "Module 1 · brightness pot"), LOOK_POT,
  ("原图在白灯阴极和 node A 之间的那段线上画了一个记号，引到一个框：“potentiometer to control brightness”。",
   "The slide marks the wire between the white-LED cathodes and node A and points to a box: “potentiometer to control brightness”."),
  ("原图没画它两端具体怎么接，所以用虚线，按记号的位置画成串在白灯电流的通路里：阻值调大 → 电流变小 → 白灯变暗。如果真是这样串联，它也会改变模块 3 从 node A 看到的电压（推断）。原图没有定下来。",
   "The slide doesn't show how its terminals connect, so it is dashed and drawn in series in the LED current path, where the mark is: more resistance → less current → dimmer. If it really is in series there, it also changes the node-A voltage that module 3 sees (inference). The slides don't settle this."), "inf")
P("m2_pt", ("模块 2 光敏三极管 PT2 · LTR-3208E", "Module 2 phototransistor PT2 · LTR-3208E"), LOOK_PT,
  ("和模块 1 的 PT1 一样：光 → 电流，E 直接接第 1 颗管子（2N2219A）的基极。模块 2 有自己的一颗光敏管（框图第 6 页：两个模块各有一个 PT）。",
   "Same as PT1: light → current; its emitter feeds the base of the 1st transistor (2N2219A). Module 2 has its own phototransistor (block diagram, slide 6: each module has a PT)."))
P("m2_r5k", ("模块 2 上拉电阻 5 kΩ", "Module 2 · 5 kΩ pull-up"), LOOK_R,
  ("第 1 颗（2N2219A）截止时，它把 PNP 的基极拉到电源电压。PNP 要导通，发射极得比基极高约 0.6 V，但发射极是经红灯和 50 Ω 从同一个电源供电的，到不了这么高，所以 E-B 结反偏，PNP 截止。",
   "When the 1st transistor (2N2219A) is off, this pulls the PNP's base up to the supply. To conduct, the PNP's emitter would have to sit about 0.6 V above its base, but the emitter is fed from the same supply through a red LED and 50 Ω and can't get that high, so the E-B junction is reverse-biased and the PNP is off."))
P("m2_q3", ("模块 2 第 1 颗 · 2N2219A（NPN）", "Module 2 · 1st transistor · 2N2219A (NPN)"), LOOK_CAN,
  ("反相器，和模块 1 的第 1 颗一样：天亮 → 导通 → 集电极约 0.1 V；天暗 → 截止 → 集电极被 5 kΩ 拉到电源电压。",
   "Inverter, like module 1's 1st transistor: bright → on → collector ≈ 0.1 V; dark → off → the 5 kΩ pulls the collector up to the supply."))
P("m2_q4", ("模块 2 第 2 颗 · 2N2905A（PNP）", "Module 2 · 2nd transistor · 2N2905A (PNP)"), LOOK_CAN,
  ("这是模式 2 的关键：PNP 是基极“低”才导通（和 NPN 相反）。天亮：第 1 颗导通把它的基极拉低 → 导通 → 红灯亮。天暗：5 kΩ 把基极拉高 → 截止 → 红灯灭。前级一样，第二颗换成 PNP，模式就反过来。",
   "The key to Mode 2: a PNP turns on when its base is pulled low (the opposite of an NPN). Bright: the 1st transistor pulls its base low → it conducts → red LEDs on. Dark: the 5 kΩ pulls the base high → off → red LEDs off. Same front end, but a PNP as the second stage reverses the mode."),
  ("按原图，它的发射极 E 接红灯阴极、集电极 C 接地，是“发射极跟随”的接法：导通时 E 大约比 B 高 0.7 V，所以红灯两端能分到的电压比模块 1 少一些。",
   "As drawn, its emitter goes to the red LEDs' cathodes and its collector to ground, an emitter follower: when on, E sits about 0.7 V above B, so the red LEDs get a little less voltage than in module 1."))
P("m2_r50", ("模块 2 限流电阻 50 Ω ×2", "Module 2 · 50 Ω resistors ×2"), LOOK_R,
  ("每颗红灯各串一颗，限流。", "One in series with each red LED to limit current."))
P("m2_led", ("模块 2 红灯 ×2（“BIG RED”）", "Module 2 · red LEDs ×2 (“BIG RED”)"), LOOK_LED_R,
  ("模式 2 的输出：天亮时亮。框图第 6 页写的 “BIG RED”。", "Mode 2 output: on when it's bright. Labelled “BIG RED” in the slide-6 block diagram."))
P("m2_note", ("原图上的标注 “LED Delay → To detect motion”", "Slide note “LED Delay → To detect motion”"),
  ("（这是原图上的一个手写框，不是元件。）", "(A handwritten note on the slide, not a component.)"),
  ("原图在红灯阴极和 PNP 发射极之间那段线上（图上 * 处）画了一个箭头，写 “LED Delay”，旁边红字 “To detect motion”。",
   "The slide draws an arrow at the wire between the red LEDs' cathodes and the PNP's emitter (marked * here), labelled “LED Delay”, with “To detect motion” in red."),
  ("原图没有画它具体接什么，可能是当时计划把延时或运动检测接到这里（推断）。",
   "The slide doesn't show what it connects to; perhaps a plan to add the delay or motion detection here (inference)."), "mix")
P("m6_pir", ("PIR 人体红外感应模块", "PIR motion-sensor module"),
  ("一块小电路板，上面一个白色半球（菲涅尔透镜），里面是热释电传感器；一般有 3 根针：VCC、OUT、GND。",
   "A small circuit board with a white dome (a Fresnel lens) over a pyroelectric sensor; usually 3 pins: VCC, OUT, GND."),
  ("感应人体（热源）移动：有人动时输出变高，约 3.3 V（展示第 10 页）。它是现成模块，只需要理解它并接进电路（第 14 页）。",
   "Detects a moving warm body: when someone moves, its output goes high, about 3.3 V (slide 10). It is a ready-made module, so the job was to understand it and wire it in (slide 14)."),
  ("原图把它画成两端元件：V →（+）PIR（−）→ 白灯 → 地（实线）。实物模块一般有 3 根针，常见的比如 HC-SR501，但原图没写型号；按 3 根针画的接法是推断（虚线）。上电后一般要等几十秒才稳定。第 10 页那张 Arduino 图只是接线示意，原理图里没有 Arduino。",
   "The slide draws it as a two-terminal part: V → (+)PIR(−) → white LED → ground (solid). Real modules usually have 3 pins (a common one is the HC-SR501, but the slides don't name the model), so the 3-pin wiring is inferred (dashed). These modules usually need tens of seconds to settle after power-up. The Arduino picture on slide 10 is only a wiring illustration; there is no Arduino in the schematic."), "mix")
P("m6_led", ("模块 6 白灯", "Module 6 · white LED"), LOOK_LED_W,
  ("PIR 的输出直接点亮它：有人动 → 输出 3.3 V → 白灯亮。", "Driven directly by the PIR output: motion → 3.3 V → LED on."))
P("m6_or", ("“或”逻辑（OR）", "OR logic"), ("（这是说明框，不是元件。）", "(An explanation box, not a component.)"),
  ("第 11 页 Dual Sensor Activation：光敏管（光控）或 PIR（运动）任何一个都能触发白灯。",
   "Slide 11, Dual Sensor Activation: either the phototransistor (light) or the PIR (motion) can trigger the white LED."),
  ("框图第 6 页把 PIR 连到模块 1 的 “White LED” 框，第 8 页说白灯直接响应传感器触发；模块 6 的原理图则是 PIR 单独驱动一颗白灯。所以是同一颗灯、还是两颗各走各的电流通路，原图没定。",
   "The slide-6 block diagram connects the PIR to module 1's “White LED” box and slide 8 says the white LED responds directly to the sensor triggers, while module 6's schematic shows the PIR driving its own white LED. Whether it is one lamp or two separate current paths isn't settled by the slides."), "mix")
P("m4_rin", ("模块 4 输入电阻 R", "Module 4 · input resistor R"), LOOK_R,
  ("从 node B 给电容充电、也给后面的三极管供电，同时限制从 node B 抽走的电流（不能把模块 1 第 1 颗的基极电流抢光）。",
   "Charges the capacitors from node B and feeds the transistor, while limiting the current it draws from node B (so it doesn't steal all of module 1's 1st-transistor base current)."), NOVAL)
P("m4_cap", ("模块 4 极性电容 ×2（并联）", "Module 4 · polarized capacitors ×2 (parallel)"), LOOK_ECAP,
  ("储能、计时。天亮时被充上电；光没了以后，它们经两颗 R 往三极管基极放电，红灯就慢慢变暗。两颗并联 = 容量相加，延时更长。原图：these 2 capacitors and 2 resistors decide LED fading duration。+ 极朝上（接充电的那一侧）。",
   "Energy storage and timing. They charge while it's bright; when the light goes away they discharge through the two resistors into the transistor's base, so the red LED fades. In parallel the capacitances add, so the delay is longer. Slide: “these 2 capacitors and 2 resistors decide LED fading duration”. + faces up (the charging side)."),
  ("推断：光没了以后，电容除了经 R R 放电，也可能经输入 R 倒流回模块 1 第 1 颗的基极，让白灯晚一点才亮；天由暗变亮时，电容也要先经 R 充电，红灯不会瞬间全亮。原图没写阻值和容量，没法定量。",
   "Inference: when the light goes away, the capacitors may also discharge back through the input R into module 1's 1st-transistor base, so the white LEDs could come on a little late; going from dark to bright, they must charge through R first, so the red LED doesn't come on instantly. No values on the slides, so none of this can be quantified."), "mix")
P("m4_rr", ("模块 4 放电电阻 R + R", "Module 4 · discharge resistors R + R"), LOOK_R,
  ("电容经这两颗电阻往三极管基极放电。电阻越大，放电越慢，红灯渐灭越久；也限制基极电流。",
   "The capacitors discharge through these into the transistor's base. Larger R → slower discharge → longer fade; they also limit the base current."), NOVAL)
P("m4_q", ("模块 4 三极管 Q（NPN）", "Module 4 · transistor Q (NPN)"),
  ("原图没写型号。如果和别的模块一样用 MJE340，就是黑色扁平方块、E-C-B。", "Type not given on the slide. If it's an MJE340 like the others: flat black package, E-C-B."),
  ("下面那颗红灯的开关：基极有电流（电容还有电）就导通，红灯亮；电容放完就截止。",
   "Switch for the lower red LED: on while its base gets current (the capacitors still hold charge), so the LED is lit; off once they're drained."))
P("m4_led", ("模块 4 下面那颗红灯", "Module 4 · lower red LED"), LOOK_LED_R,
  ("天亮时亮；天变暗后不是马上灭，而是随着电容放电慢慢变暗（框图第 6 页：bottom s. Red LED）。",
   "On when it's bright; when it gets dark it doesn't go out at once but fades as the capacitors discharge (block diagram, slide 6: bottom s. Red LED)."))
P("m4_rl", ("模块 4 红灯限流电阻 R", "Module 4 · LED resistor R"), LOOK_R, ("给红灯限流。", "Limits the red LED's current."), NOVAL)
P("m3_rb", ("模块 3 基极电阻 R", "Module 3 · base resistor R"), LOOK_R,
  ("把 node A 的电压变成这颗三极管的基极电流，并限制它。", "Turns the node-A voltage into base current for the transistor and limits it."), NOVAL)
P("m3_q", ("模块 3 三极管 Q（NPN）", "Module 3 · transistor Q (NPN)"), ("原图没写型号。", "Type not given on the slide."),
  ("反相：node A 低（白灯亮的时候）→ 截止 → 红灯灭；白灯灭的时候，node A 升到约一个 V_BE（≈ 0.6–0.8 V）→ 导通 → 红灯亮。所以这颗红灯总是和白灯反着亮，是一个状态指示灯，直接用模块 1 已经判断好的信号。",
   "Inverter: node A low (white LEDs on) → off → red LED off; white LEDs off → node A rises to about one V_BE (≈ 0.6–0.8 V) → on → red LED on. So this red LED always does the opposite of the white LEDs: a status indicator that reuses module 1's decision instead of another sensor."),
  ("推断：天亮时模块 1 第 2 颗截止，node A 只能经白灯那一路被拉上去，所以这颗管子的基极电流要先流过白灯（很小，图上是稀疏的蓝点），白灯此时是“几乎不亮”而不是完全不亮；驱动余量和模块 4 一样小。原图没写电阻值和型号。",
   "Inference: in bright light module 1's 2nd transistor is off, so node A can only be pulled up through the white LEDs, and this transistor's base current has to flow through them (it's small: the sparse blue dots). The white LEDs are “almost off”, not fully off, and the drive margin is as thin as module 4's. No resistor values or part number on the slide."), "mix")
P("m3_rl", ("模块 3 红灯限流电阻 R", "Module 3 · LED resistor R"), LOOK_R, ("给红灯限流。", "Limits the red LED's current."), NOVAL)
P("m3_led", ("模块 3 上面那颗红灯", "Module 3 · upper red LED"), LOOK_LED_R,
  ("和白灯反着亮：天亮时亮、天暗时灭（框图第 6 页：upper s. Red LED）。",
   "Does the opposite of the white LEDs: on when bright, off when dark (block diagram, slide 6: upper s. Red LED)."))
P("m5_ra", ("模块 5 R_A 电位器：调亮度（amplitude）", "Module 5 · R_A pot: brightness (amplitude)"), LOOK_POT,
  ("串在 +3.3 V 和整个 RGB 电路之间。拧大 → 总电流变小 → 三色一起变暗（原图：R_A control amplitude）。",
   "In series between +3.3 V and the whole RGB circuit. More resistance → less total current → all three colors dim (slide: “R_A control amplitude”)."),
  ("因为 R1–R3 也挂在这条线上，R_A 也会稍微改变节奏：亮度和频率不是完全独立的——这正是展示第 14 页说难懂的地方（推断）。",
   "R1–R3 hang from the same rail, so R_A also shifts the timing a little: brightness and frequency aren't fully independent, which is exactly what slide 14 calls hard to understand (inference)."), "mix")
P("m5_r", ("模块 5 偏置电阻 20 kΩ ×3（R1–R3）", "Module 5 · 20 kΩ bias resistors ×3 (R1–R3)"), LOOK_R,
  ("每一级的基极电阻。某一级被前一级“踢”到 0.6 V 以下截止后，就靠它把基极慢慢充回约 0.6 V，管子重新导通。所以它和电容一起决定每一步多长：R × C 的量级。",
   "Each stage's base resistor. After the previous stage kicks a base below 0.6 V and turns it off, this resistor slowly charges the base back to about 0.6 V and the transistor turns on again. With the capacitor it sets how long each step lasts: on the order of R × C."),
  ("教科书的 0.7 × R × C（= RC·ln2）假设集电极摆幅接近整个电源电压；这里集电极的负载只是一颗 LED、电源 3.3 V，摆幅小得多，每一步大约只有 0.2–0.5 × RC，而且三色 LED 的压降不同，三步本来就不完全一样长（推断）。原图没写电容值。",
   "The textbook 0.7 × R × C (= RC·ln2) assumes the collector swings almost the full supply. Here each collector load is just an LED on 3.3 V, so the swing is much smaller and each step is only about 0.2–0.5 × RC; the three LED colors drop different voltages, so the three steps aren't equal anyway (inference). Capacitor values aren't on the slide."), "mix")
P("m5_c", ("模块 5 耦合电容 C1–C3（极性电容）", "Module 5 · coupling capacitors C1–C3 (polarized)"), LOOK_ECAP,
  ("把前一级集电极的“突然下降”传到下一级基极，把它踢到 0.6 V 以下（可能略为负）、让它截止。三颗电容把三级连成一个环，这就是振荡的来源。+ 极朝前一级集电极。",
   "Pass the sudden drop at one stage's collector to the next stage's base, kicking it below 0.6 V (possibly slightly negative) so it turns off. The three capacitors close the three stages into a ring, which is what makes it oscillate. + faces the previous collector."),
  ("原图第三颗电容也写成 “C1”（笔误），这里改叫 C3。原图没写容量。", "The slide labels the third capacitor “C1” as well (a typo); it is C3 here. No values on the slide."))
P("m5_q", ("模块 5 三极管 Q1–Q3（MJE340）", "Module 5 · transistors Q1–Q3 (MJE340)"), LOOK_MJE,
  ("每一颗是一个开关，同时也是环里的一个反相器。导通时它那一色 LED 亮；被前一级踢到截止时那一色暗。",
   "Each is a switch and one inverter in the ring. When on, its color is lit; when the previous stage kicks it off, that color goes dark."),
  ("原图右边手写：transistors are fkc29 mje340（和模块 1 一样）。这里的 Q1–Q3 只指模块 5 的三颗。",
   "Handwritten on the slide: “transistors are fkc29 mje340” (same as module 1). Q1–Q3 refer only to module 5's three transistors."))
P("m5_led", ("模块 5 RGB LED（LED1 绿、LED2 蓝、LED3 红）", "Module 5 · RGB LED (LED1 green, LED2 blue, LED3 red)"),
  ("一颗雾面白色圆头，4 条腿，里面封着 R、G、B 三颗芯片（原图：LED1,2,3 are one component in physical circuit）。",
   "One diffused white dome with 4 legs, holding red, green and blue chips (slide: “LED1,2,3 are one component in physical circuit”)."),
  ("三颗芯片各由一级三极管控制，轮流亮灭就变色；两色同时亮会混出新颜色：红+蓝 = 紫，红+绿 = 黄，三色 = 白（第 11 页）。",
   "Each chip is driven by one stage, so switching them changes the color; two chips on together mix: red + blue = purple, red + green = yellow, all three = white (slide 11)."),
  ("共阳（common anode）是推断：原图三颗 LED 的阳极都接在顶上那条线上，最长那条腿应是公共 +。理想的三级环形振荡任何时刻是两色亮、一色暗，三色同时亮（白）需要环停下来；第 11 页写 White (All three ON)，第 12 页的表又不一样，原图没有定下来。页面上的动画演示的是理想的环形振荡（推断）。",
   "Common anode is an inference: all three anodes go to the top rail, so the longest leg should be the shared +. An ideal three-stage ring always has two colors on and one off; all three on (white) needs the ring to stop. Slide 11 says “White (All three ON)” and the slide-12 table differs again; the slides don't settle this. The page animation shows the ideal ring (inference)."), "mix")
P("m5_s3", ("模块 5 开关 switch3（红色那一路）", "Module 5 · switch3 (red channel)"), LOOK_DIP,
  ("原图画在 LED3（红）下面；照片上写 “S3 red RGB switch”。按图看是串在红色这一路：断开就切断红色。",
   "Drawn under LED3 (red) on the slide; the photo is labelled “S3 red RGB switch”. As drawn it is in series with the red channel: open it and red is cut."),
  ("第 12 页的选色表和这种“断开就灭”的简单模型对不上（原表 F = 关；比如表里要红色时三个开关都是 ON，“RBG circle”那一列红色开关是 F），所以开关到底怎么接、怎么用，原图没有定下来。",
   "The slide-12 color table doesn't fit this simple “open = off” model (F = off in the slide's table; for red, the table has all three switches ON; in the “RBG circle” column the red switch is F), so the slides don't settle how the switches were wired and used."), "mix")
P("m5_s12", ("模块 5 开关 S1、S2（绿、蓝）", "Module 5 · switches S1, S2 (green, blue)"), LOOK_DIP,
  ("照片上写 “S1 S2 green and blue RGB switch”，用来单独开关绿、蓝。", "The photo is labelled “S1 S2 green and blue RGB switch”: they switch green and blue on their own."),
  ("原理图没画 S1、S2 接在哪；这里照 switch3 的画法，推断它们串在 LED1、LED2 下面，所以用虚线。断开某一路时，那一级集电极就没有上拉，振荡会停或者变怪——这可能就是第 12 页白色要“先开 R 再关”的原因（推断）。第 12 页的表和简单的串联模型对不上，原图没有定下来。",
   "The schematic doesn't show where S1 and S2 go; following switch3, they're drawn in series under LED1 and LED2 (dashed). Opening one removes that stage's collector pull-up, so the oscillation can stop or misbehave, which may explain the slide-12 instruction to switch red “ON then OFF” for white (inference). The slide-12 table doesn't fit a simple series model; the slides don't settle this."), "inf")
P("m5_rb", ("模块 5 R_B 电位器：调频率", "Module 5 · R_B pot: frequency"), LOOK_POT,
  ("原图在红色那一级、Q3 集电极旁边写着 R_B control frequency。", "The slide writes “R_B control frequency” next to Q3's collector in the red stage."),
  ("原图那一段画得看不清，它到底串在哪没法确定，所以用虚线，按标注位置画在 switch3 和 Q3 集电极之间。如果真是串在 LED3 / 集电极这一路，它主要让红色变暗，并影响 C1 充电充得够不够，从而影响下一步（绿色熄灭那一步）的长短；如果它其实和 R3 串联在基极那一侧，就会直接拉长红色熄灭的那一步，约 (R3 + R_B) × C3 的量级。原图没法确定是哪一种。",
   "That part of the sketch is unclear, so where R_B really connects can't be settled; it's dashed and drawn between switch3 and Q3's collector, where the label is. If it is in series with LED3 on the collector side, it mainly dims red and changes how fully C1 recharges, which affects the next (green-off) step; if it's actually in series with R3 on the base side, it lengthens the red-off step directly, on the order of (R3 + R_B) × C3. The slides don't settle which."), "mix")

LED_W, LED_R = "#F4D35E", "#E5484D"


# =====================================================================
# Modules 1 and 2 (same geometry in both figures)
# =====================================================================
def draw_m1(ox, oy, combined):
    if not combined:
        box(ox, oy, 560, 520, "m1", ("模块 1 · 光控（Mode 1）", "Module 1 · light sensor (Mode 1)"),
            ("天暗 → 白灯亮；天亮 → 白灯灭（第 9 页）", "Dark → white LEDs on; bright → off (slide 9)"))
        vcc(ox + 40, oy + 82, "3 V")
        wire([(ox + 40, oy + 82), (ox + 40, oy + 90), (ox + 520, oy + 90)])
    R = oy + 90
    part_open("m1_pt", (ox + 40, oy + 200, ox + 135, oy + 300))
    bjt(ox + 95, oy + 250, photo=True, qid="m1_pt")
    part_close()
    T(ox + 12, oy + 302, "PT1", cls="lbl"); T(ox + 12, oy + 319, "LTR-3208E", cls="lbl")
    wire([(ox + 107, oy + 210), (ox + 107, R)]); dot(ox + 107, R)
    wire([(ox + 107, oy + 290), (ox + 107, oy + 360), (ox + 185, oy + 360)])
    dot(ox + 150, oy + 360)
    T(ox + 60, oy + 385, "node B", cls="node")
    add(f'<text class="nodev" data-node="B" x="{ox+60}" y="{oy+402}"></text>')
    part_open("m1_r5k", (ox + 205, oy + 135, ox + 270, oy + 230))
    wire([(ox + 227, R), (ox + 227, oy + 150)]); resistor_v(ox + 227, oy + 150, oy + 215)
    part_close()
    dot(ox + 227, R)
    T(ox + 240, oy + 188, "5 kΩ", cls="val")
    wire([(ox + 227, oy + 215), (ox + 227, oy + 320)])
    part_open("m1_q1", (ox + 180, oy + 315, ox + 330, oy + 405))
    bjt(ox + 215, oy + 360, qid="m1_q1", label=("第1颗 MJE340", "1st MJE340"))
    part_close()
    gnd(ox + 227, oy + 400)
    dot(ox + 227, oy + 300)
    wire([(ox + 227, oy + 300), (ox + 330, oy + 300)])
    part_open("m1_q2", (ox + 325, oy + 270, ox + 480, oy + 340))
    bjt(ox + 360, oy + 300, qid="m1_q2", label=("第2颗 MJE340", "2nd MJE340"))
    part_close()
    gnd(ox + 372, oy + 340)
    for X in (ox + 450, ox + 520):
        if X == ox + 450 or combined:
            dot(X, R)
        part_open("m1_r50", (X - 14, oy + 95, X + 14, oy + 148))
        wire([(X, R), (X, oy + 100)]); resistor_v(X, oy + 100, oy + 145)
        part_close()
        T(X - 12, oy + 128, "50 Ω", cls="val", anchor="end")
        part_open("m1_led", (X - 18, oy + 150, X + 30, oy + 200))
        led_v(X, oy + 145, oy + 205, LED_W, "m1w")
        part_close()
    T(ox + 432, oy + 180, "白灯 ×2", "white ×2", "lbl", "end")
    wire([(ox + 520, oy + 205), (ox + 372, oy + 205), (ox + 372, oy + 212)])
    dot(ox + 450, oy + 205)
    part_open("m1_pot", (ox + 352, oy + 208, ox + 395, oy + 246))
    resistor_v(ox + 372, oy + 212, oy + 242, dash=True)
    pot_arrow(ox + 358, oy + 240, ox + 388, oy + 213, dash=True)
    part_close()
    wire([(ox + 372, oy + 242), (ox + 372, oy + 260)])
    T(ox + 396, oy + 228, "亮度电位器", "brightness pot", "note")
    T(ox + 396, oy + 244, "（推断串在这里）", "(inferred, in series)", "note")
    dot(ox + 372, oy + 250)
    T(ox + 362, oy + 268, "node A", cls="node", anchor="end")
    add(f'<text class="nodev" data-node="A" x="{ox+316}" y="{oy+286}" text-anchor="end"></text>')
    if not combined:
        T(ox + 175, oy + 486, "亮：光电流 → 第 1 颗导通 → 第 2 颗截止 → 白灯灭",
          "Bright: photocurrent → 1st on → 2nd off → white off", "logic")
        T(ox + 175, oy + 506, "暗：第 1 颗截止 → 5 kΩ 的电流流进第 2 颗 → 白灯亮",
          "Dark: 1st off → 5 kΩ current into the 2nd → white on", "logic")
    pre = [(60, 102), (60, R)] if combined else [(ox + 40, oy + 82), (ox + 40, R)]   # from the supply arrow
    flow("m1_r5k_q1", pre + [(ox + 227, R), (ox + 227, oy + 320)] + q_tb(ox + 215, oy + 360))
    flow("m1_r5k_q2", pre + [(ox + 227, R), (ox + 227, oy + 300), (ox + 330, oy + 300)] + q_be(ox + 360, oy + 300))
    for X in (ox + 450, ox + 520):
        flow("m1_led", pre + [(X, R), (X, oy + 205), (ox + 372, oy + 205), (ox + 372, oy + 260)] + q_tb(ox + 360, oy + 300))
    pt_path = pre + [(ox + 107, R), (ox + 107, oy + 210)] + q_tb(ox + 95, oy + 250)[1:] + [(ox + 107, oy + 360), (ox + 150, oy + 360)]
    flow("m1_pt", pt_path + [(ox + 185, oy + 360)] + q_be(ox + 215, oy + 360)[1:], weak=True)
    weak_starts = [pre + [(X, R), (X, oy + 205), (ox + 372, oy + 205), (ox + 372, oy + 250)] for X in (ox + 450, ox + 520)]
    return dict(nodeA=(ox + 372, oy + 250), nodeB=(ox + 150, oy + 360), weak_starts=weak_starts, pt_path=pt_path)


def draw_m2(ox, oy, combined):
    if not combined:
        box(ox, oy, 560, 520, "m2", ("模块 2 · 光控（Mode 2）", "Module 2 · light sensor (Mode 2)"),
            ("天亮 → 红灯亮；天暗 → 红灯灭（第 9 页）", "Bright → red LEDs on; dark → off (slide 9)"))
        vcc(ox + 40, oy + 82, "3 V")
        wire([(ox + 40, oy + 82), (ox + 40, oy + 90), (ox + 520, oy + 90)])
    R = oy + 90
    part_open("m2_pt", (ox + 40, oy + 200, ox + 135, oy + 300))
    bjt(ox + 95, oy + 250, photo=True, qid="m2_pt")
    part_close()
    T(ox + 12, oy + 302, "PT2", cls="lbl"); T(ox + 12, oy + 319, "LTR-3208E", cls="lbl")
    wire([(ox + 107, oy + 210), (ox + 107, R)]); dot(ox + 107, R)
    wire([(ox + 107, oy + 290), (ox + 107, oy + 360), (ox + 185, oy + 360)])
    part_open("m2_r5k", (ox + 205, oy + 135, ox + 270, oy + 230))
    wire([(ox + 227, R), (ox + 227, oy + 150)]); resistor_v(ox + 227, oy + 150, oy + 215)
    part_close()
    dot(ox + 227, R)
    T(ox + 240, oy + 188, "5 kΩ", cls="val")
    wire([(ox + 227, oy + 215), (ox + 227, oy + 320)])
    part_open("m2_q3", (ox + 180, oy + 315, ox + 345, oy + 405))
    bjt(ox + 215, oy + 360, qid="m2_q3", label=("第1颗 2N2219A", "1st 2N2219A"))
    part_close()
    gnd(ox + 227, oy + 400)
    dot(ox + 227, oy + 300)
    wire([(ox + 227, oy + 300), (ox + 330, oy + 300)])
    part_open("m2_q4", (ox + 325, oy + 270, ox + 545, oy + 340))
    bjt(ox + 360, oy + 300, kind="pnp", qid="m2_q4", label=("第2颗 2N2905A（PNP）", "2nd 2N2905A (PNP)"))
    part_close()
    gnd(ox + 372, oy + 340)
    for X in (ox + 450, ox + 520):
        if X == ox + 450 or combined:
            dot(X, R)
        part_open("m2_r50", (X - 14, oy + 95, X + 14, oy + 148))
        wire([(X, R), (X, oy + 100)]); resistor_v(X, oy + 100, oy + 145)
        part_close()
        T(X - 12, oy + 128, "50 Ω", cls="val", anchor="end")
        part_open("m2_led", (X - 18, oy + 150, X + 30, oy + 200))
        led_v(X, oy + 145, oy + 205, LED_R, "m2r")
        part_close()
    T(ox + 432, oy + 180, "红灯 ×2", "red ×2", "lbl", "end")
    wire([(ox + 520, oy + 205), (ox + 372, oy + 205), (ox + 372, oy + 260)])
    dot(ox + 450, oy + 205)
    T(ox + 380, oy + 240, "*", cls="star")
    if not combined:
        part_open("m2_note", (ox + 330, oy + 370, ox + 556, oy + 452))
        add(f'<rect class="notebox" x="{ox+334}" y="{oy+374}" width="216" height="74" rx="6"/>')
        T(ox + 342, oy + 393, "原图在 * 处标注：", "Slide note at *:", "note")
        T(ox + 342, oy + 412, "LED Delay → To detect motion", cls="note")
        T(ox + 342, oy + 431, "原图没画它接什么", "(connection not shown)", "small")
        part_close()
        T(ox + 175, oy + 486, "亮：第 1 颗导通 → PNP 基极被拉低 → PNP 导通 → 红灯亮",
          "Bright: 1st on → PNP base pulled low → PNP on → red on", "logic")
        T(ox + 175, oy + 506, "暗：第 1 颗截止 → 5 kΩ 把 PNP 基极拉高 → 红灯灭",
          "Dark: 1st off → 5 kΩ pulls the PNP base high → red off", "logic")
    pre = [(60, 102), (60, R)] if combined else [(ox + 40, oy + 82), (ox + 40, R)]
    pt = pre + [(ox + 107, R), (ox + 107, oy + 210)] + q_tb(ox + 95, oy + 250)[1:] + [(ox + 107, oy + 360)]
    flow("m2_pt", pt + q_be(ox + 215, oy + 360), weak=True)
    flow("m2_r5k", pre + [(ox + 227, R), (ox + 227, oy + 320)] + q_tb(ox + 215, oy + 360))
    for X in (ox + 450, ox + 520):
        flow("m2_led", pre + [(X, R), (X, oy + 205), (ox + 372, oy + 205), (ox + 372, oy + 260)] + q_tb(ox + 360, oy + 300))
    # PNP base current leaves its base and sinks through the 1st transistor
    flow("m2_pnpb", [(ox + 372, oy + 260), (ox + 372, oy + 280), (ox + 352, oy + 300), (ox + 330, oy + 300),
                     (ox + 227, oy + 300), (ox + 227, oy + 320)] + q_tb(ox + 215, oy + 360)[1:], weak=True)


def draw_m5(sub_rail, bxs, gnd_y, loop_y, loop_x0, loop_x1, gtap, ra_x, src):
    """RGB ring oscillator. R_A spans ra_x..ra_x+60 on the sub-rail; src = flow points up to R_A's right end."""
    part_open("m5_ra", (ra_x - 8, sub_rail - 20, ra_x + 70, sub_rail + 20))
    resistor_h(ra_x, ra_x + 60, sub_rail)
    pot_arrow(ra_x + 8, sub_rail + 16, ra_x + 52, sub_rail - 18)
    part_close()
    wire([(ra_x + 60, sub_rail), (bxs[2] + 110, sub_rail)])
    stage = [("1", "G", "#2FA84F", "m5g", "m4"), ("2", "B", "#2F6FD6", "m5b", "m2"), ("3", "R", "#E5484D", "m5r", "m5")]
    y_base = sub_rail + 210
    ycol = y_base - 50
    for k, (n, col, color, lid, tok) in enumerate(stage):
        bx = bxs[k]
        lx = bx + 110
        dot(bx, sub_rail)
        part_open("m5_r", (bx - 14, sub_rail + 40, bx + 14, sub_rail + 120))
        wire([(bx, sub_rail), (bx, sub_rail + 50)]); resistor_v(bx, sub_rail + 50, sub_rail + 110)
        part_close()
        wire([(bx, sub_rail + 110), (bx, y_base), (bx + 20, y_base)])
        T(bx - 12, sub_rail + 75, f"R{n}", cls="val", anchor="end"); T(bx - 12, sub_rail + 92, "20 kΩ", cls="val", anchor="end")
        part_open("m5_q", (bx + 15, y_base - 45, bx + 110, y_base + 45))
        bjt(bx + 50, y_base, qid=f"m5q{n}", label=(f"Q{n}", f"Q{n}"))
        part_close()
        wire([(bx + 62, y_base + 40), (bx + 62, gnd_y)])
        dot(bx, y_base)
        if k < 2:
            dot(lx, sub_rail)
        part_open("m5_led", (lx - 18, sub_rail + 10, lx + 32, sub_rail + 60))
        led_v(lx, sub_rail, sub_rail + 60, color, lid)
        part_close()
        T(lx + 30, sub_rail + 28, f"LED{n}", cls="small")
        add(f'<text class="col" x="{lx+30}" y="{sub_rail+47}" style="fill:var(--{tok})">{col}</text>')
        if k < 2:
            part_open("m5_s12", (lx - 10, sub_rail + 60, lx + 28, sub_rail + 105))
            switch_v(lx, sub_rail + 60, sub_rail + 102, dash=True)
            part_close()
            T(lx + 18, sub_rail + 90, f"S{n}", cls="val")
            wire([(lx, sub_rail + 102), (lx, ycol)])
        else:
            part_open("m5_s3", (lx - 10, sub_rail + 60, lx + 28, sub_rail + 105))
            switch_v(lx, sub_rail + 60, sub_rail + 102)
            part_close()
            T(lx + 18, sub_rail + 90, "switch3", cls="val")
            part_open("m5_rb", (lx - 18, sub_rail + 102, lx + 30, sub_rail + 150))
            resistor_v(lx, sub_rail + 102, ycol - 10, dash=True)
            pot_arrow(lx - 14, ycol - 14, lx + 16, sub_rail + 110, dash=True)
            part_close()
            T(lx + 22, sub_rail + 132, "R_B 调频率", "R_B: freq.", "lbl")
            T(lx + 22, sub_rail + 150, "（位置推断）", "(inferred)", "small")
            wire([(lx, ycol - 10), (lx, ycol)])
        wire([(bx + 62, y_base - 40), (bx + 62, ycol), (lx, ycol)])
        dot(lx, ycol)
        if k < 2:
            wire([(lx, ycol), (bx + 150, ycol), (bx + 150, y_base), (bx + 158, y_base)])
            part_open("m5_c", (bx + 152, y_base - 20, bx + 196, y_base + 20))
            cap_polar_h(bx + 158, bx + 190, y_base)
            part_close()
            T(bx + 160, y_base + 33, f"C{k+2}", cls="val")
            wire([(bx + 190, y_base), (bxs[k + 1], y_base)])
        else:
            wire([(lx, ycol), (loop_x1, ycol), (loop_x1, loop_y), (loop_x0, loop_y), (loop_x0, y_base), (loop_x0 + 8, y_base)])
            part_open("m5_c", (loop_x0 + 2, y_base - 20, loop_x0 + 46, y_base + 20))
            cap_polar_h(loop_x0 + 8, loop_x0 + 40, y_base)
            part_close()
            T(loop_x0 + 12, y_base + 33, "C1", cls="val")
            wire([(loop_x0 + 40, y_base), (bxs[0], y_base)])
        tail = [(bx + 62, gnd_y), (gtap, gnd_y)]
        flow(f"m5_led{n}", src + [(lx, sub_rail), (lx, ycol), (bx + 62, ycol)] + q_tb(bx + 50, y_base) + tail)
        flow(f"m5_base{n}", src + [(bx, sub_rail), (bx, y_base)] + q_be(bx + 50, y_base) + tail, weak=True)
    wire([(bxs[0] + 62, gnd_y), (bxs[2] + 62, gnd_y)])
    dot(bxs[1] + 62, gnd_y); dot(gtap, gnd_y); gnd(gtap, gnd_y)
    # recharge current of the stage that is off: R_k -> its base node -> coupling capacitor
    # -> previous stage's collector (that stage is on) -> its C-E -> ground
    for k in range(3):
        prv = (k - 1) % 3
        bx, pb = bxs[k], bxs[prv]
        start = src + [(bx, sub_rail), (bx, y_base)]
        if k > 0:
            mid = [(pb + 190, y_base), (pb + 150, y_base), (pb + 150, ycol), (pb + 62, ycol)]
        else:
            mid = [(loop_x0 + 40, y_base), (loop_x0, y_base), (loop_x0, loop_y), (loop_x1, loop_y), (loop_x1, ycol), (pb + 62, ycol)]
        flow(f"m5_rc{k+1}", start + mid + q_tb(pb + 50, y_base) + [(pb + 62, gnd_y), (gtap, gnd_y)], weak=True)


# =====================================================================
# FIGURE 1: six module boxes
# =====================================================================
W1, H1 = 1700, 1290
out.clear(); FL.clear()
m1 = draw_m1(30, 40, False)
draw_m2(610, 40, False)

# ---- module 6 ----
ox, oy = 1190, 40
box(ox, oy, 480, 520, "m6", ("模块 6 · PIR 人体感应", "Module 6 · PIR motion sensor"),
    ("有人移动 → 白灯亮（第 7、10 页）", "Motion → white LED on (slides 7, 10)"))
vcc(ox + 100, oy + 100, "V")
wire([(ox + 100, oy + 100), (ox + 100, oy + 138)])
part_open("m6_pir", (ox + 70, oy + 136, ox + 135, oy + 184))
add(f'<circle class="body" cx="{ox+100}" cy="{oy+160}" r="22"/>')
T(ox + 100, oy + 165, "PIR", cls="lbl", anchor="middle")
T(ox + 72, oy + 146, "+", cls="pin"); T(ox + 72, oy + 186, "−", cls="pin")
part_close()
add(f'<text class="badge" data-q="m6_pir" x="{ox+128}" y="{oy+168}"></text>')
part_open("m6_led", (ox + 82, oy + 186, ox + 130, oy + 256))
led_v(ox + 100, oy + 182, oy + 262, LED_W, "m6w")
part_close()
gnd(ox + 100, oy + 262)
T(ox + 30, oy + 312, "原图画法（实线）：", "As on the slide (solid):", "small")
T(ox + 30, oy + 330, "V → PIR → 白灯 → 地", "V → PIR → LED → ground", "small")
flow("m6", [(ox + 100, oy + 100), (ox + 100, oy + 138)])
flow("m6", [(ox + 100, oy + 182), (ox + 100, oy + 262)])
part_open("m6_pir", (ox + 225, oy + 108, ox + 360, oy + 232))
add(f'<rect class="pcb" x="{ox+235}" y="{oy+135}" width="120" height="90" rx="6"/>')
add(f'<path class="dome" d="M{ox+265},{oy+142} A30,30 0 0 1 {ox+325},{oy+142} Z"/>')
T(ox + 295, oy + 190, "PIR 模块", "PIR module", "lbl", "middle")
part_close()
for name, y in (("VCC", 160), ("OUT", 185), ("GND", 210)):
    wire([(ox + 355, oy + y), (ox + 380, oy + y)], dash=True)
    T(ox + 358, oy + y - 4, name, cls="pin")
vcc(ox + 410, oy + 100, "V")
wire([(ox + 380, oy + 160), (ox + 410, oy + 160), (ox + 410, oy + 100)], dash=True)
wire([(ox + 380, oy + 185), (ox + 445, oy + 185), (ox + 445, oy + 196)], dash=True)
part_open("m6_led", (ox + 428, oy + 196, ox + 474, oy + 256))
led_v(ox + 445, oy + 196, oy + 262, LED_W, "m6w", dash=True)
part_close()
gnd(ox + 445, oy + 262, dash=True)
wire([(ox + 380, oy + 210), (ox + 395, oy + 210), (ox + 395, oy + 262)], dash=True)
gnd(ox + 395, oy + 262, dash=True)
T(ox + 235, oy + 312, "PIR 模块一般有 3 根针：", "PIR modules usually have 3 pins:", "small")
T(ox + 235, oy + 330, "OUT 驱动白灯（推断接法，虚线）", "OUT drives the LED (inferred, dashed)", "small")
flow("m6", [(ox + 410, oy + 100), (ox + 410, oy + 160), (ox + 380, oy + 160)])
flow("m6", [(ox + 380, oy + 185), (ox + 445, oy + 185), (ox + 445, oy + 262)])
part_open("m6_or", (ox + 20, oy + 352, ox + 460, oy + 508))
add(f'<rect class="notebox" x="{ox+24}" y="{oy+356}" width="432" height="148" rx="8"/>')
T(ox + 40, oy + 380, "“或”逻辑（第 11 页 Dual Sensor Activation）", "OR logic (slide 11, Dual Sensor Activation)", "lbl")
T(ox + 40, oy + 404, "光敏管 OR PIR，任何一个都能点亮白灯：", "Light sensor OR PIR: either one lights the white LED:", "note")
T(ox + 40, oy + 426, "天暗 OR 有人动 → 有白光", "dark OR motion → white light", "logic")
T(ox + 40, oy + 452, "框图把 PIR 连到模块 1 的白灯；模块 6 原图是 PIR 单独", "The block diagram links the PIR to module 1's white LED, but", "small")
T(ox + 40, oy + 470, "驱动一颗白灯。是不是同一颗灯，原图没定。", "module 6's sketch has its own LED; the slides don't say which.", "small")
T(ox + 40, oy + 492, "点这里看细节", "Click for details", "small ia")
part_close()

# ---- module 4 ----
ox, oy = 30, 600
box(ox, oy, 440, 590, "m4", ("模块 4 · 延时渐灭", "Module 4 · fade-out delay"), ("node B → RC → 下面那颗红灯", "node B → RC → lower red LED"))
T(ox + 20, oy + 172, "node B", cls="node")
T(ox + 20, oy + 190, "（来自模块 1，第 1 颗的基极）", "(from module 1: 1st transistor's base)", "small")
T(ox + 20, oy + 207, "原图：(act as switch)", "Slide: (act as switch)", "small")
part_open("m4_rin", (ox + 160, oy + 215, ox + 210, oy + 245))
resistor_h(ox + 160, ox + 205, oy + 230)
part_close()
T(ox + 176, oy + 212, "R", cls="val")
wire([(ox + 205, oy + 230), (ox + 262, oy + 230)])
dot(ox + 230, oy + 230)
part_open("m4_cap", (ox + 185, oy + 245, ox + 275, oy + 320))
wire([(ox + 230, oy + 230), (ox + 230, oy + 252)]); wire([(ox + 205, oy + 252), (ox + 255, oy + 252)])
cap_polar_v(ox + 205, oy + 252, oy + 300); cap_polar_v(ox + 255, oy + 252, oy + 300)
wire([(ox + 205, oy + 300), (ox + 255, oy + 300)])
part_close()
dot(ox + 230, oy + 252); dot(ox + 230, oy + 300)
wire([(ox + 230, oy + 300), (ox + 230, oy + 330)]); gnd(ox + 230, oy + 330)
T(ox + 250, oy + 346, "极性电容 ×2", "C ×2 (polarized)", "lbl")
part_open("m4_rr", (ox + 255, oy + 212, ox + 345, oy + 245))
resistor_h(ox + 262, ox + 297, oy + 230); wire([(ox + 297, oy + 230), (ox + 305, oy + 230)]); resistor_h(ox + 305, ox + 340, oy + 230)
part_close()
T(ox + 288, oy + 212, "R  R", cls="val")
wire([(ox + 340, oy + 230), (ox + 355, oy + 230)])
part_open("m4_q", (ox + 350, oy + 185, ox + 435, oy + 275))
bjt(ox + 385, oy + 230, qid="m4_q", label=("Q", "Q"))
part_close()
gnd(ox + 397, oy + 270)
vcc(ox + 397, oy + 72, "+3.3 V")
part_open("m4_rl", (ox + 383, oy + 82, ox + 411, oy + 132))
wire([(ox + 397, oy + 72), (ox + 397, oy + 85)]); resistor_v(ox + 397, oy + 85, oy + 128)
part_close()
T(ox + 410, oy + 112, "R", cls="val")
part_open("m4_led", (ox + 378, oy + 130, ox + 430, oy + 185))
led_v(ox + 397, oy + 128, oy + 190, LED_R, "m4r")
part_close()
T(ox + 268, oy + 160, "下面那颗红灯", "lower red LED", "lbl")
T(ox + 20, oy + 400, "亮：node B 经 R 给电容充电、给 Q 供电 → 红灯亮", "Bright: node B charges C via R and drives Q → red on", "logic")
T(ox + 20, oy + 422, "变暗：电容经 R R 放电进 Q 的基极 → 红灯慢慢变暗", "Dark: C discharges via R R into Q's base → red fades", "logic")
T(ox + 20, oy + 452, "推断：node B 被模块 1 第 1 颗的 B-E 结钳在约 0.6–0.7 V，", "Inference: node B sits near 0.6–0.7 V (clamped by the 1st", "small")
T(ox + 20, oy + 470, "而 Q 自己也要约 0.6 V 才导通，所以驱动余量很小。", "transistor's B-E junction) and Q needs ~0.6 V too: a thin margin.", "small")
T(ox + 20, oy + 488, "电容也可能经 R 倒流回第 1 颗的基极，让白灯晚一点亮。", "C may also discharge back into that base, delaying the white LEDs.", "small")
T(ox + 20, oy + 506, "原图没写阻值和容量，以上都没法定量。", "No values on the slides, so none of this can be quantified.", "small")
m4_in = [(ox + 160, oy + 230), (ox + 205, oy + 230), (ox + 355, oy + 230)] + q_be(ox + 385, oy + 230)[1:]
flow("m4_led", [(ox + 397, oy + 72), (ox + 397, oy + 190)] + q_tb(ox + 385, oy + 230))
flow("m4_dis", [(ox + 230, oy + 252), (ox + 230, oy + 230), (ox + 355, oy + 230)] + q_be(ox + 385, oy + 230)[1:], weak=True)

# ---- module 3 ----
ox, oy = 500, 600
box(ox, oy, 250, 590, "m3", ("模块 3 · 反相指示灯", "Module 3 · indicator"), ("node A → 上面那颗红灯（反相）", "Inverted: node A → upper red LED"))
T(ox + 18, oy + 172, "node A", cls="node")
T(ox + 18, oy + 190, "（来自模块 1，", "(module 1, 2nd", "small")
T(ox + 18, oy + 207, "第 2 颗的集电极）", "transistor's C)", "small")
part_open("m3_rb", (ox + 85, oy + 215, ox + 140, oy + 245))
resistor_h(ox + 90, ox + 135, oy + 230)
part_close()
T(ox + 108, oy + 256, "R", cls="val")
wire([(ox + 135, oy + 230), (ox + 150, oy + 230)])
part_open("m3_q", (ox + 145, oy + 185, ox + 245, oy + 275))
bjt(ox + 180, oy + 230, qid="m3_q", label=("Q", "Q"))
part_close()
gnd(ox + 192, oy + 270)
vcc(ox + 192, oy + 72, "+3.3 V")
part_open("m3_rl", (ox + 178, oy + 82, ox + 206, oy + 132))
wire([(ox + 192, oy + 72), (ox + 192, oy + 85)]); resistor_v(ox + 192, oy + 85, oy + 128)
part_close()
T(ox + 205, oy + 112, "R", cls="val")
part_open("m3_led", (ox + 173, oy + 130, ox + 225, oy + 185))
led_v(ox + 192, oy + 128, oy + 190, LED_R, "m3r")
part_close()
T(ox + 18, oy + 400, "白灯亮（暗）→ node A ≈ 0.1 V", "Dark: node A ≈ 0.1 V", "logic")
T(ox + 18, oy + 420, "→ Q 截止 → 红灯灭", "→ Q off → red off", "logic")
T(ox + 18, oy + 448, "白灯灭（亮）→ node A 升到", "Bright: node A rises to", "logic")
T(ox + 18, oy + 468, "约 0.7 V（推断，电流经白灯）", "≈ 0.7 V (est., via white LEDs)", "logic")
T(ox + 18, oy + 488, "→ Q 导通 → 红灯亮", "→ Q on → red on", "logic")
T(ox + 18, oy + 516, "推断：驱动余量和模块 4 一样小", "Inference: margin as thin as module 4", "small")
flow("m3_led", [(ox + 192, oy + 72), (ox + 192, oy + 190)] + q_tb(ox + 180, oy + 230))
m3_in = [(ox + 90, oy + 230), (ox + 150, oy + 230)] + q_be(ox + 180, oy + 230)[1:]

# ---- links between module 1 and modules 3/4 ----
nA, nB = m1["nodeA"], m1["nodeB"]
linkA = [nA, (578, nA[1]), (578, 580), (485, 580), (485, 830), (590, 830)]
linkB = [nB, (180, 580), (15, 580), (15, 830), (190, 830)]
wire(linkA, cls="w link"); wire(linkB, cls="w link")
for ws in m1["weak_starts"]:
    flow("m3_base", ws + linkA[1:] + m3_in[1:], weak=True)
flow("m4_charge", m1["pt_path"] + linkB[1:] + m4_in[1:], weak=True)

# ---- module 5 ----
ox, oy = 770, 600
box(ox, oy, 900, 590, "m5", ("模块 5 · RGB 三级环形振荡（和光控部分独立）", "Module 5 · RGB three-stage ring oscillator (independent of the light sensor)"),
    ("三颗 NPN + 三颗电容轮流开关，RGB 轮流变色（第 7、11、12 页）", "Three NPNs and three capacitors switch in turn, so the RGB LED cycles (slides 7, 11, 12)"))
vcc(ox + 50, oy + 82, "+3.3 V")
wire([(ox + 50, oy + 82), (ox + 50, oy + 90), (ox + 70, oy + 90)])
draw_m5(oy + 90, [ox + 170, ox + 420, ox + 670], oy + 400, oy + 460, ox + 100, ox + 820, ox + 357, ox + 70,
        [(ox + 50, oy + 82), (ox + 50, oy + 90), (ox + 130, oy + 90)])
T(ox + 16, oy + 128, "R_A 调亮度", "R_A: brightness", "lbl")
T(ox + 600, oy + 428, "Q1–Q3 都是 MJE340（原图手写）", "Q1–Q3: MJE340 (slide)", "small")
T(ox + 600, oy + 446, "S1–S3 画成闭合（三色都打开）", "S1–S3 drawn closed (all colors on)", "small")
T(ox + 380, oy + 482, "Q3 的集电极经 C1 回到 Q1 的基极：三级连成一个环", "Q3's collector feeds Q1's base through C1, closing the ring", "small", "middle")
T(ox + 30, oy + 512, "某一级导通 → 集电极突然下降 → 经电容把下一级基极踢到 0.6 V 以下 → 下一级截止（那一色灭）",
  "A stage turns on → its collector drops → the capacitor kicks the next base below 0.6 V → that stage turns off (its color goes dark)", "logic")
T(ox + 30, oy + 532, "→ 它的基极经 20 kΩ 慢慢充回约 0.6 V → 重新导通，再去踢再下一级。理想情况下暗的那一色按 G → B → R 轮流。",
  "→ its base recharges through 20 kΩ to ≈ 0.6 V → it turns back on and kicks the next one. Ideally the dark color steps G → B → R.", "logic")
T(ox + 30, oy + 552, "每一步是 R × C 的量级（满幅时约 0.7RC；这里 LED 当负载、电源只有 3.3 V，推断会更短，三色也不完全一样）。",
  "Each step is of order R × C (≈ 0.7RC for a full swing; with LED loads on 3.3 V it is probably shorter and differs by color).", "logic")
T(ox + 30, oy + 572, "R_A 调三色亮度（也会稍微影响节奏）；R_B 的接法原图看不清，它具体改哪一步要看实物。",
  "R_A sets the brightness of all three (and nudges the timing); R_B's wiring is unclear on the slide, so which step it changes is uncertain.", "logic")

T(30, H1 - 62, "实线 = 展示原图画了的；虚线 = 原图没画清、按推断补的。框的颜色和展示里的模块颜色一致。Q1–Q3 只指模块 5；模块 1、2 的管子按原图叫“第 1 颗 / 第 2 颗”。",
  "Solid = drawn on the slides; dashed = unclear there, filled in by inference. Box colors match the slides. Q1–Q3 mean module 5 only; modules 1–2 use “1st / 2nd” as on the slides.", "small")
T(30, H1 - 42, "电源：模块 1、2 原图画的是 3 V 电池，模块 3–5 写 +3.3 V，模块 6 写 V；推测实物都由 Analog Discovery Studio（ADS）供电并且共地（node A、B 连到模块 3、4，至少这几个模块必须共地）。",
  "Supply: the slides draw modules 1–2 with a 3 V battery, modules 3–5 at +3.3 V and module 6 at “V”; presumably all from the Analog Discovery Studio (ADS), with a common ground (node A/B tie modules 1, 3, 4 together, so those must share it).", "small")
T(30, H1 - 22, "来源：111a Final Presentation（Michael An & Jason Lei，2025-12-11）第 4、6–12、14 页。没写阻值、容量、型号的元件，图上就不写。",
  "Source: 111a Final Presentation (Michael An & Jason Lei, 2025-12-11), slides 4, 6–12, 14. Values and part numbers not on the slides are left blank.", "small")
fig1 = "\n".join(out) + "\n" + "\n".join(FL)

# =====================================================================
# FIGURE 2: everything on one supply rail
# =====================================================================
W2, H2 = 2800, 840
out.clear(); FL.clear()
RY = 110
PRE = [(60, RY - 8), (60, RY)]   # supply arrow -> main rail
zone(40, 600, "m1", ("模块 1 · 光控 Mode 1（暗 → 白灯亮）", "Module 1 · light, Mode 1 (dark → white on)"))
zone(620, 840, "m3", ("模块 3 · 反相指示", "Module 3 · indicator"))
zone(860, 1200, "m4", ("模块 4 · 延时渐灭", "Module 4 · fade delay"))
zone(1220, 1780, "m2", ("模块 2 · 光控 Mode 2（亮 → 红灯亮）", "Module 2 · light, Mode 2 (bright → red on)"))
zone(1795, 1945, "m6", ("模块 6 · PIR", "Module 6 · PIR"))
zone(1955, 2790, "m5", ("模块 5 · RGB 环形振荡", "Module 5 · RGB ring oscillator"))
vcc(60, RY - 8, "+3.3 V")
wire([(60, RY - 8), (60, RY), (1960, RY)])
c1 = draw_m1(40, 20, True)
draw_m2(1220, 20, True)
T(205, 690, "node B（PT1 发射极 = 第 1 颗基极）→ 模块 4", "node B (PT1 emitter = 1st transistor's base) → module 4", "small")
T(470, 290, "node A → 模块 3", "node A → module 3", "small")
# module 3
dot(752, RY)
wire([(412, 270), (650, 270)])
part_open("m3_rb", (645, 255, 700, 285)); resistor_h(650, 695, 270); part_close()
T(667, 297, "R", cls="val")
wire([(695, 270), (710, 270)])
part_open("m3_q", (705, 225, 805, 315)); bjt(740, 270, qid="m3_q", label=("Q", "Q")); part_close()
gnd(752, 310)
part_open("m3_rl", (738, 112, 766, 162)); wire([(752, RY), (752, 115)]); resistor_v(752, 115, 158); part_close()
T(765, 142, "R", cls="val")
part_open("m3_led", (733, 160, 785, 226)); led_v(752, 158, 230, LED_R, "m3r"); part_close()
T(735, 200, "上面那颗红灯", "upper red LED", "lbl", "end")
flow("m3_led", PRE + [(752, RY), (752, 230)] + q_tb(740, 270))
for ws in c1["weak_starts"]:
    flow("m3_base", ws + [(412, 270), (710, 270)] + q_be(740, 270)[1:], weak=True)
# module 4
busB = [c1["nodeB"], (190, 700), (900, 700), (900, 470)]
wire(busB)
part_open("m4_rin", (895, 455, 950, 485)); resistor_h(900, 945, 470); part_close()
T(917, 452, "R", cls="val")
wire([(945, 470), (1000, 470)]); dot(975, 470)
part_open("m4_cap", (925, 488, 1025, 560))
wire([(975, 470), (975, 492)]); wire([(950, 492), (1000, 492)])
cap_polar_v(950, 492, 540); cap_polar_v(1000, 492, 540); wire([(950, 540), (1000, 540)])
part_close()
dot(975, 492); dot(975, 540)
wire([(975, 540), (975, 570)]); gnd(975, 570)
T(1018, 556, "极性电容 ×2", "C ×2 (polarized)", "lbl")
part_open("m4_rr", (995, 452, 1085, 485))
resistor_h(1000, 1035, 470); wire([(1035, 470), (1043, 470)]); resistor_h(1043, 1078, 470)
part_close()
T(1030, 452, "R  R", cls="val")
wire([(1078, 470), (1095, 470)])
part_open("m4_q", (1090, 425, 1190, 515)); bjt(1125, 470, qid="m4_q", label=("Q", "Q")); part_close()
gnd(1137, 510)
dot(1137, RY)
part_open("m4_rl", (1123, 112, 1151, 162)); wire([(1137, RY), (1137, 115)]); resistor_v(1137, 115, 158); part_close()
T(1150, 142, "R", cls="val")
part_open("m4_led", (1118, 160, 1170, 226)); led_v(1137, 158, 230, LED_R, "m4r"); part_close()
wire([(1137, 230), (1137, 430)])
T(1120, 200, "下面那颗红灯", "lower red LED", "lbl", "end")
flow("m4_led", PRE + [(1137, RY), (1137, 430)] + q_tb(1125, 470))
flow("m4_dis", [(975, 492), (975, 470), (1095, 470)] + q_be(1125, 470)[1:], weak=True)
flow("m4_charge", c1["pt_path"] + busB[1:] + [(1095, 470)] + q_be(1125, 470)[1:], weak=True)
# module 6 (the slide's two-terminal drawing)
dot(1840, RY)
wire([(1840, RY), (1840, 138)])
part_open("m6_pir", (1810, 136, 1870, 184))
add('<circle class="body" cx="1840" cy="160" r="22"/>')
T(1840, 165, "PIR", cls="lbl", anchor="middle"); T(1812, 146, "+", cls="pin"); T(1812, 186, "−", cls="pin")
part_close()
add('<text class="badge" data-q="m6_pir" x="1868" y="168"></text>')
part_open("m6_led", (1822, 186, 1870, 256)); led_v(1840, 182, 262, LED_W, "m6w"); part_close()
gnd(1840, 262)
T(1874, 232, "白灯", "white", "lbl")
T(1806, 320, "原图两端画法", "slide's 2-pin form", "small")
T(1806, 338, "（3 针接法见图一）", "(3-pin: Figure 1)", "small")
flow("m6", PRE + [(1840, RY), (1840, 138)])
flow("m6", [(1840, 182), (1840, 262)])
# module 5 hangs from the same rail through R_A
wire([(1960, RY), (1960, 150), (1980, 150)])
draw_m5(150, [2060, 2290, 2520], 450, 520, 1990, 2670, 2237, 1980, PRE + [(1960, RY), (1960, 150), (2040, 150)])
T(1965, 185, "R_A 调亮度", "R_A: brightness", "lbl")
T(2380, 492, "Q1–Q3 都是 MJE340", "Q1–Q3 are MJE340", "small")
T(2380, 510, "S1–S3 画成闭合（三色都打开）", "S1–S3 drawn closed (all colors on)", "small")
T(40, H2 - 50, "合成总图：所有模块接同一条电源线（原图模块 1、2 画 3 V 电池，模块 3–5 写 +3.3 V，模块 6 写 V；这里合成一条 +3.3 V，推断都由 ADS 供电）；所有接地符号是同一个地。",
  "Combined view: every module hangs from one supply rail (the slides draw modules 1–2 with a 3 V battery, modules 3–5 at +3.3 V and module 6 at “V”; one +3.3 V rail here, assumed to come from the ADS). Every ground symbol is the same ground.", "small")
T(40, H2 - 28, "node A、node B 直接连线；模块 5 经 R_A 接在同一条电源线上；模块 6 按原图的两端画法（3 针接法见图一）；* = 原图标注 LED Delay → To detect motion（没画接什么）。实线 / 虚线的含义同图一。",
  "Node A and node B are wired directly; module 5 hangs from the same rail through R_A; module 6 follows the slide's two-terminal drawing (3-pin wiring: Figure 1); * = slide note “LED Delay → To detect motion” (connection not shown). Solid and dashed lines mean the same as in Figure 1.", "small")
fig2 = "\n".join(out) + "\n" + "\n".join(FL)

# =====================================================================
# page
# =====================================================================
THEME_LIGHT = """--bg:#F4F2EC; --panel:#FFFFFF; --ink:#1D1F21; --muted:#5A5F66; --rule:#D9D5CB; --wire:#26292C;
  --note:#5F646B; --hit:rgba(47,111,214,.10); --sel:rgba(47,111,214,.18); --flow:#1677E5;
  --ledoff:#FFFFFF; --pcb:#2E7D4F; --dome:#F7F7F2; --badge-on:#1C7C3C; --badge-off:#A13A3A; --alert:#C42F2F;
  --m1:#A9580A; --m2:#2459B8; --m3:#A8378F; --m4:#23803D; --m5:#C42F2F; --m6:#0B7A8A;"""
THEME_DARK = """--bg:#121416; --panel:#1B1E21; --ink:#E6E8EA; --muted:#A9AFB5; --rule:#30353A; --wire:#D6DADE;
  --note:#AEB3BA; --hit:rgba(134,180,240,.10); --sel:rgba(134,180,240,.22); --ledoff:#1B1E21; --flow:#4DA6FF;
  --pcb:#2E6B49; --dome:#DADAD2; --badge-on:#5FD08A; --badge-off:#F59A9A; --alert:#FF8A8A;
  --m1:#F0A24F; --m2:#8AB2F5; --m3:#EE8FDE; --m4:#6AD58A; --m5:#FF8A8A; --m6:#5FD3E4; color-scheme:dark;"""

SVG_CSS = r"""
.w{fill:none;stroke:var(--wire);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.w.thin{stroke-width:1.4}
.w.thick{stroke-width:3}
.w.dash{stroke-dasharray:3 3}
.w.link{stroke-width:2.6}
.nofill{fill:none}
.fill{fill:var(--wire)}
.dot{fill:var(--wire)}
.pin-o{fill:var(--panel);stroke:var(--wire);stroke-width:1.6}
.body{fill:none;stroke:var(--wire);stroke-width:1.6}
.mod{fill:none;stroke:var(--m);stroke-width:2.4}
.zone{fill:var(--m);fill-opacity:.06;stroke:var(--m);stroke-opacity:.35;stroke-width:1.2}
.mtitle{fill:var(--m);font-size:17px;font-weight:700}
.ztag{fill:var(--m);font-size:15px;font-weight:700}
.msub{fill:var(--muted);font-size:13px}
.t,.lbl{fill:var(--ink);font-size:13px}
.lbl{font-weight:600}
.val{fill:var(--ink);font-size:13px}
.pin{fill:var(--muted);font-size:12px}
.rail{fill:var(--ink);font-size:13px;font-weight:700}
.node{fill:var(--alert);font-size:15px;font-weight:700}
.nodev{fill:var(--muted);font-size:12.5px}
.note{fill:var(--note);font-size:13px}
.small{fill:var(--muted);font-size:12.5px}
.logic{fill:var(--ink);font-size:13px}
.plus{fill:var(--alert);font-size:13px;font-weight:700}
.star{fill:var(--alert);font-size:18px;font-weight:700}
.col{font-size:14px;font-weight:700}
.notebox{fill:var(--bg);stroke:var(--rule)}
.pcb{fill:var(--pcb);opacity:.25;stroke:var(--pcb);stroke-width:1.5;stroke-dasharray:3 3}
.dome{fill:var(--dome);stroke:var(--wire);stroke-width:1.2}
.badge{font-size:12px;font-weight:700}
.badge.on{fill:var(--badge-on)} .badge.off{fill:var(--badge-off)}
.ledbody{fill:var(--ledoff);stroke:var(--wire);stroke-width:1.6;transition:fill .25s}
.ledbody.on{fill:var(--c)}
.halo{fill:var(--c);opacity:0;transition:opacity .25s}
.halo.on{opacity:.35}
.halo.fade,.ledbody.fade{transition:opacity 3s linear, fill 3s linear}
.flow{fill:none;stroke:var(--flow);stroke-width:5.5;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:0.1 13;
  opacity:0;pointer-events:none;transition:opacity .35s}
.flow.on{opacity:.95;animation:flow .75s linear infinite}
.flow.weak{stroke-width:3.4;stroke-dasharray:0.1 25}
.flow.weak.on{opacity:.8;animation:flowweak 2.4s linear infinite}
.flow.on.fadeout{transition:opacity 3s linear;opacity:0}
@keyframes flow{to{stroke-dashoffset:-26.2}}
@keyframes flowweak{to{stroke-dashoffset:-25.1}}
.part{cursor:pointer;outline:none}
.part .hit{fill:transparent}
.part:hover .hit,.part:focus-visible .hit{fill:var(--hit)}
.part.sel .hit{fill:var(--sel)}
"""

PAGE_CSS = """
:root{""" + THEME_LIGHT + """}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){""" + THEME_DARK + """} }
:root[data-theme="dark"]{""" + THEME_DARK + """}
.lang-zh .en, .lang-en .zh{display:none}
.lang-en body{font-family:"Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,"Microsoft YaHei",sans-serif}
.grp{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}
.noflow .flow{display:none}
@media (prefers-reduced-motion: reduce){ .flow.on, .flow.weak.on{animation:none} }
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC","Noto Sans SC",system-ui,sans-serif;line-height:1.6}
header,.bar,.wrap,section.tbl,footer{max-width:1760px;margin:0 auto;padding-left:16px;padding-right:16px}
header{padding-top:20px;padding-bottom:4px}
.toprow{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:8px 16px}
h1{font-size:22px;margin:0 0 4px}
h2{font-size:18px;margin:22px 0 8px}
.sub{color:var(--muted);font-size:14px;margin:0;max-width:1100px}
.bar{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding-top:10px;padding-bottom:10px;font-size:14px;position:sticky;top:0;background:var(--bg);z-index:4}
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:8px;overflow:hidden;background:var(--panel)}
.seg button{border:0;background:transparent;color:var(--ink);padding:6px 12px;font:inherit;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--ink);color:var(--bg)}
.legend{font-size:13px;color:var(--muted);display:flex;align-items:center;gap:6px}
.legend i{flex:none;display:inline-block;width:27px;height:6px;background:radial-gradient(circle,var(--flow) 2.6px,transparent 3px) 0 0/9px 6px repeat-x}
.fig{background:var(--panel);border:1px solid var(--rule);border-radius:12px;overflow:auto}
.fig svg{display:block;width:100%;min-width:1300px;height:auto}
.fig.big svg{min-width:2300px}
.hint{font-size:13px;color:var(--muted);margin:6px 0 0}
aside{position:fixed;right:16px;bottom:16px;width:min(380px,calc(100vw - 32px));max-height:min(62vh,600px);overflow:auto;
  background:var(--panel);border:1px solid var(--rule);border-radius:12px;padding:12px 16px;font-size:14px;
  box-shadow:0 10px 30px rgba(0,0,0,.22);z-index:5}
aside .top{display:flex;justify-content:space-between;align-items:center;gap:8px}
aside button{border:1px solid var(--rule);background:var(--bg);color:var(--ink);border-radius:8px;padding:2px 10px;font:inherit;font-size:13px;cursor:pointer}
aside.min{width:auto;max-height:none}
aside.min .pbody{display:none}
aside h3{font-size:16px;margin:6px 0}
aside .src{display:inline-block;font-size:12px;padding:1px 8px;border-radius:999px;border:1px solid var(--rule);color:var(--muted)}
aside dt{font-weight:700;margin-top:8px}
aside dd{margin:2px 0 0}
#state{margin:8px 0 6px;padding-bottom:8px;border-bottom:1px solid var(--rule)}
#state ul{padding-left:18px;margin:4px 0 0}
#state li{margin:2px 0}
table{border-collapse:collapse;width:100%;font-size:14px;background:var(--panel)}
th,td{border:1px solid var(--rule);padding:6px 8px;vertical-align:top;text-align:left}
th{background:var(--bg)}
.tablewrap{overflow-x:auto}
footer{padding-top:8px;padding-bottom:140px;font-size:13px;color:var(--muted)}
footer a{color:inherit}
""" + SVG_CSS

UI = {
    "title": ("111A Adaptive Spectrum Night Lamp · 完整电路图", "111A Adaptive Spectrum Night Lamp · Full Schematic"),
    "intro": ("UC Berkeley Physics 111A（电子仪器实验课）期末项目，Michael An 和 Jason Lei 制作，2025-12-11 展示。按期末展示里的原理图重画（部分手绘，全部有手写标注）：实线是原图画了的，虚线是原图没画清、按推断补的。点任何元件看它长什么样、在电路里干什么；用下面的开关看电流怎么走。",
              "Final project for UC Berkeley Physics 111A (the electronics instrumentation lab) by Michael An and Jason Lei, demoed 2025-12-11. Redrawn from the schematics in the final presentation (partly hand-drawn, all hand-annotated): solid lines are drawn on the slides, dashed lines are inferred where the slides are unclear. Click any part to see what it looks like and what it does; use the switches below to watch the current."),
    "light": ("环境光", "Ambient light"), "bright": ("亮", "Bright"), "dark": ("暗", "Dark"),
    "motion": ("有人移动", "Motion"), "none": ("没有", "None"), "yes": ("有", "Yes"),
    "rgb": ("RGB 动画", "RGB animation"), "play": ("播放", "Play"), "pause": ("暂停", "Pause"), "flow": ("电流动画", "Current flow"), "on": ("开", "On"), "off": ("关", "Off"),
    "legend": ("蓝点 = 电流（常规电流方向：从 + 流向地；电子实际反方向走）。稀疏的蓝点 = 很小的电流。",
               "Blue dots = current (conventional direction, + to ground; electrons actually move the other way). Sparse dots = a tiny current."),
    "h_mod": ("一、六个模块（按展示原图分开画）", "1. The six modules (drawn separately, as on the slides)"),
    "h_comb": ("二、合成总图：所有模块接在同一条电源线上", "2. Combined schematic: every module on one supply rail"),
    "comb_hint": ("这张图很宽，可以左右滑动。", "This drawing is wide; scroll sideways."),
    "h_tbl": ("三、全部元件一览", "3. Parts list"),
    "looks": ("长什么样", "What it looks like"), "role": ("在这个电路里干什么", "What it does here"),
    "note": ("注意 / 推断", "Notes / inferences"), "state": ("现在的状态", "Current state"),
    "foot": ("源文件和 PNG 图：", "Source and PNG images: "),
}
TH = (("元件", "长什么样", "在这个电路里干什么", "注意 / 推断"), ("Part", "What it looks like", "What it does here", "Notes / inferences"))


def ui(k):
    zh, en = UI[k]
    return f'<span class="zh">{esc(zh)}</span><span class="en">{esc(en)}</span>'


def seg(key, opts):
    b = "".join(f'<button data-k="{key}" data-v="{v}" aria-pressed="{"true" if d else "false"}">{ui(lbl)}</button>' for v, lbl, d in opts)
    return f'<span class="seg">{b}</span>'


def cell(pair):
    if not (pair[0] or pair[1]):
        return "<td>—</td>"
    return f'<td><span class="zh">{esc(pair[0])}</span><span class="en">{esc(pair[1])}</span></td>'


rows = "\n".join("<tr>" + "".join(cell(p[f]) for f in ("name", "looks", "role", "note")) + "</tr>" for p in PARTS.values())
th = "<tr>" + "".join(f'<th><span class="zh">{a}</span><span class="en">{b}</span></th>' for a, b in zip(*TH)) + "</tr>"

JS = r"""
const PARTS = __PARTS__;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const TXT = {
  on:['导通','on'], off:['截止','off'], pton:['有光电流','lit'], ptoff:['无光电流','no light'],
  pir1:['输出 3.3 V','out 3.3 V'], pir0:['输出 0 V','out 0 V'],
  hide:['收起','Hide'], show:['展开说明','Show details'], src:['来源：','Source: '],
  nA1:['≈ 0.7 V（估）','≈ 0.7 V (est.)'], nA0:['≈ 0.1 V','≈ 0.1 V'], nB1:['≈ 0.6–0.7 V','≈ 0.6–0.7 V'], nB0:['≈ 0 V','≈ 0 V']
};
const guess = () => (navigator.language||'').toLowerCase().startsWith('zh') ? 'zh' : 'en';
let lang;
try { const s = localStorage.getItem('nl111a-lang'); lang = (s==='zh'||s==='en') ? s : guess(); } catch(e) { lang = guess(); }
const L = a => a[lang==='zh'?0:1];
let st = {light:'dark', motion:false, playing:true}, step = 0, timer = null, fadeUntil = 0, fadeTimer = null, current = 'm1_pt';
const FADE_MS = 3000, FADE_IDS = new Set(['m4_led','m4_dis']);
function setLED(id, on, fade){ $$(`[data-led="${id}"]`).forEach(el=>{ el.classList.toggle('fade', !!fade); el.classList.toggle('on', on); }); }
function badge(q, on, a='on', b='off'){ $$(`[data-q="${q}"]`).forEach(el=>{ el.textContent = L(TXT[on?a:b]); el.classList.toggle('on',on); el.classList.toggle('off',!on); }); }
function node(n, k){ $$(`[data-node="${n}"]`).forEach(el=> el.textContent = L(TXT[k])); }
const isFading = () => st.light==='dark' && Date.now() < fadeUntil;
function activeNow(){
  const a = new Set();
  if (st.light==='bright') ['m1_pt','m1_r5k_q1','m3_base','m2_pt','m2_r5k','m2_pnpb','m2_led','m3_led','m4_charge','m4_led'].forEach(x=>a.add(x));
  else ['m1_r5k_q2','m1_led'].forEach(x=>a.add(x));
  if (st.motion) a.add('m6');
  const dark = step % 3;
  [1,2,3].forEach(i=>{ if (i-1 !== dark){ a.add('m5_led'+i); a.add('m5_base'+i); } else a.add('m5_rc'+i); });
  return a;
}
function flows(){
  const active = activeNow(), fading = isFading();
  $$('.flow').forEach(el=>{
    const id = el.dataset.flow;
    if (fading && FADE_IDS.has(id) && !active.has(id)) {
      if (!el.classList.contains('fadeout')) {     // start the fade once; later re-renders leave it running
        el.classList.add('on');
        requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('fadeout')));
      }
      return;
    }
    el.classList.remove('fadeout');
    el.classList.toggle('on', active.has(id));
  });
}
function render(){
  const bright = st.light==='bright', fading = isFading(), Z = lang==='zh';
  badge('m1_pt', bright, 'pton', 'ptoff'); badge('m2_pt', bright, 'pton', 'ptoff');
  badge('m1_q1', bright); badge('m1_q2', !bright); setLED('m1w', !bright);
  badge('m2_q3', bright); badge('m2_q4', bright); setLED('m2r', bright);
  badge('m3_q', bright); setLED('m3r', bright);
  badge('m4_q', bright || fading); setLED('m4r', bright, fading);
  badge('m6_pir', st.motion, 'pir1', 'pir0'); setLED('m6w', st.motion);
  node('A', bright ? 'nA1' : 'nA0'); node('B', bright ? 'nB1' : 'nB0');
  rgb(false);
  flows();
  const lines = bright ? (Z ? [
    '光照 → PT1、PT2 有光电流（稀疏蓝点：光电流很小）',
    '模块 1：第 1 颗导通 → 第 2 颗截止 → 白灯灭',
    '模块 2：第 1 颗导通 → PNP 基极被拉低 → PNP 导通 → 红灯亮',
    '模块 3：node A 升到约 0.7 V（估计；电流经白灯过来）→ 上面那颗红灯亮',
    '模块 4：电容已充好；node B 经 R 给 Q 供电 → 下面那颗红灯亮'] : [
    'Light → PT1 and PT2 conduct (sparse dots: the photocurrent is small)',
    'Module 1: 1st on → 2nd off → white LEDs off',
    'Module 2: 1st on → PNP base pulled low → PNP on → red LEDs on',
    'Module 3: node A rises to ≈ 0.7 V (estimate; fed through the white LEDs) → upper red LED on',
    'Module 4: C is charged; node B feeds Q through R → lower red LED on'])
  : (Z ? [
    '没光 → PT1、PT2 没有光电流',
    '模块 1：第 1 颗截止 → 5 kΩ 的电流流进第 2 颗 → 白灯亮（模块 4 的电容可能让它晚一点，推断）',
    '模块 2：第 1 颗截止 → PNP 基极被拉高 → 红灯灭',
    '模块 3：node A ≈ 0.1 V → 上面那颗红灯灭',
    fading ? '模块 4：电容放电进 Q 的基极 → 下面那颗红灯慢慢变暗（时长只是示意）' : '模块 4：电容放完了 → 下面那颗红灯灭'] : [
    'No light → PT1 and PT2 carry no photocurrent',
    'Module 1: 1st off → 5 kΩ current into the 2nd → white LEDs on (module 4\'s capacitors may delay this; inference)',
    'Module 2: 1st off → PNP base pulled high → red LEDs off',
    'Module 3: node A ≈ 0.1 V → upper red LED off',
    fading ? 'Module 4: C discharges into Q\'s base → lower red LED fades (timing is illustrative)' : 'Module 4: C is drained → lower red LED off']);
  lines.push(st.motion ? (Z?'模块 6：有人动 → PIR 输出 3.3 V → 白灯亮（或逻辑）':'Module 6: motion → PIR outputs 3.3 V → white LED on (OR logic)')
                       : (Z?'模块 6：没人动 → PIR 的白灯灭':'Module 6: no motion → PIR LED off'));
  const names = Z ? ['绿','蓝','红'] : ['green','blue','red'], d = step % 3;
  lines.push(st.playing
    ? (Z?`模块 5（独立）：理想的环形振荡，两色亮一色暗；现在${names[d]}色那一级截止，它的 20 kΩ 正经电容给基极充电（稀疏蓝点）`
        :`Module 5 (independent): ideal ring, two colors on and one off; now the ${names[d]} stage is off and its 20 kΩ is recharging its base through the capacitor (sparse dots)`)
    : (Z?`模块 5：动画暂停在这一步（${names[d]}色那一级截止）；真实电路会一直振荡`
        :`Module 5: animation paused at this step (${names[d]} stage off); the real circuit keeps oscillating`));
  $('#state ul').innerHTML = lines.map(x=>`<li>${x}</li>`).join('');
}
function rgb(withFlows=true){
  const dark = step % 3;
  ['m5g','m5b','m5r'].forEach((id,i)=>setLED(id, i!==dark));
  ['m5q1','m5q2','m5q3'].forEach((q,i)=>badge(q, i!==dark));
  if (withFlows) render();
}
function setRGB(on){ st.playing = on; clearInterval(timer); if(on) timer=setInterval(()=>{ step++; rgb(); }, 1400); }
function setLang(l){
  lang = l;
  const h = document.documentElement;
  h.lang = l==='zh' ? 'zh-CN' : 'en';
  h.classList.toggle('lang-zh', l==='zh'); h.classList.toggle('lang-en', l==='en');
  try { localStorage.setItem('nl111a-lang', l); } catch(e) {}
  $$('[data-k="lang"]').forEach(b=>b.setAttribute('aria-pressed', String(b.dataset.v===l)));
  document.title = l==='zh' ? '111A 小夜灯电路图' : '111A Night Lamp Schematic';
  render(); show(current, true);
  $('#pmin').textContent = L($('aside').classList.contains('min') ? TXT.show : TXT.hide);
}
$$('.seg button').forEach(b=>b.addEventListener('click',()=>{
  const k=b.dataset.k, v=b.dataset.v;
  if (k==='lang') return setLang(v);
  b.parentElement.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed', String(x===b)));
  if (k==='light') {
    if (st.light==='bright' && v==='dark') {
      fadeUntil = Date.now() + FADE_MS;
      clearTimeout(fadeTimer); fadeTimer = setTimeout(render, FADE_MS + 100);
    }
    st.light = v;
  }
  if (k==='motion') st.motion = v==='1';
  if (k==='rgb') setRGB(v==='1');
  if (k==='flow') document.documentElement.classList.toggle('noflow', v==='0');
  render();
}));
function show(id, quiet){
  const p = PARTS[id]; if(!p) return; current = id;
  $$('.part').forEach(g=>g.classList.toggle('sel', g.dataset.id===id));
  $('#pname').textContent = L(p.name);
  $('#psrc').textContent = L(TXT.src) + L(p.src);
  $('#plooks').textContent = L(p.looks);
  $('#prole').textContent = L(p.role);
  $('#pnote').textContent = L(p.note) || '—';
  if (!quiet && $('aside').classList.contains('min')) toggle();
}
function toggle(){
  const a = $('aside'), b = $('#pmin');
  a.classList.toggle('min');
  const min = a.classList.contains('min');
  b.textContent = L(min ? TXT.show : TXT.hide);
  b.setAttribute('aria-expanded', String(!min));
}
$('#pmin').addEventListener('click', toggle);
$$('.part').forEach(g=>{
  g.addEventListener('click',()=>show(g.dataset.id));
  g.addEventListener('keydown',e=>{ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); show(g.dataset.id); } });
});
if (window.innerWidth < 1500) toggle();   // start collapsed unless there is room beside the figures
setRGB(true); setLang(lang);
"""

DEFS = """<defs>
<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--wire)"/></marker>
<marker id="arrs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--wire)"/></marker>
</defs>"""

REPO = "https://github.com/antece1/night-lamp-111a"
page = f"""<!doctype html>
<html lang="zh-CN" class="lang-zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>111A Night Lamp Schematic</title>
<meta name="description" content="Interactive bilingual (Chinese/English) schematic of a UC Berkeley Physics 111A final project, the Adaptive Spectrum Night Lamp, with animated current flow.">
<style>{PAGE_CSS}</style></head>
<body>
<header>
<div class="toprow"><h1>{ui("title")}</h1>
<span class="seg" aria-label="Language"><button data-k="lang" data-v="zh" aria-pressed="true">中文</button><button data-k="lang" data-v="en" aria-pressed="false">English</button></span></div>
<p class="sub">{ui("intro")}</p>
</header>
<div class="bar">
  <span class="grp"><span>{ui("light")}</span>{seg("light", [("bright", "bright", False), ("dark", "dark", True)])}</span>
  <span class="grp"><span>{ui("motion")}</span>{seg("motion", [("0", "none", True), ("1", "yes", False)])}</span>
  <span class="grp"><span>{ui("rgb")}</span>{seg("rgb", [("1", "play", True), ("0", "pause", False)])}</span>
  <span class="grp"><span>{ui("flow")}</span>{seg("flow", [("1", "on", True), ("0", "off", False)])}</span>
  <span class="legend"><i></i>{ui("legend")}</span>
</div>
<div class="wrap">
<h2>{ui("h_mod")}</h2>
<div class="fig"><svg viewBox="0 0 {W1} {H1}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Six modules">{DEFS}
{fig1}
</svg></div>
<h2>{ui("h_comb")}</h2>
<div class="fig big"><svg viewBox="0 0 {W2} {H2}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Combined schematic">{DEFS}
{fig2}
</svg></div>
<p class="hint">{ui("comb_hint")}</p>
</div>
<section class="tbl">
<h2>{ui("h_tbl")}</h2>
<div class="tablewrap"><table>
{th}
{rows}
</table></div>
</section>
<footer>{ui("foot")}<a href="{REPO}">{REPO}</a></footer>
<aside>
<div class="top"><span class="src" id="psrc"></span><button id="pmin" aria-expanded="true">收起</button></div>
<div class="pbody">
<div id="state"><strong>{ui("state")}</strong><ul></ul></div>
<h3 id="pname"></h3>
<dl>
<dt>{ui("looks")}</dt><dd id="plooks"></dd>
<dt>{ui("role")}</dt><dd id="prole"></dd>
<dt>{ui("note")}</dt><dd id="pnote"></dd>
</dl>
</div>
</aside>
<script>{JS.replace('__PARTS__', json.dumps(PARTS, ensure_ascii=False))}</script>
</body></html>
"""

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)

# standalone SVGs (light theme, no states, no flows, no click hints), one per figure and language
FONT = {"zh": '"Microsoft YaHei","PingFang SC","Noto Sans SC",sans-serif',
        "en": '"Segoe UI","Helvetica Neue",Arial,"Microsoft YaHei",sans-serif'}
for name, body, w, h in (("modules", fig1, W1, H1), ("combined", fig2, W2, H2)):
    for lg, hide in (("zh", "en"), ("en", "zh")):
        title = ("111A Adaptive Spectrum Night Lamp · 按期末展示原图重画" if lg == "zh"
                 else "111A Adaptive Spectrum Night Lamp · redrawn from the final presentation")
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>svg{{{THEME_LIGHT} font-family:{FONT[lg]}}} {SVG_CSS} .ia,.flow,.{hide}{{display:none}}</style>
{DEFS}
<rect width="{w}" height="{h}" fill="#FFFFFF"/>
<text x="{w-30}" y="26" text-anchor="end" style="fill:#5A5F66;font-size:13px">{esc(title)}</text>
{body}
</svg>"""
        with open(os.path.join(here, f"schematic-{name}-{lg}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)
print("wrote index.html and 4 SVGs;", len(PARTS), "parts")
