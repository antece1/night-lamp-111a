# 111A Adaptive Spectrum Night Lamp · Full Schematic / 完整电路图

**Live page / 网页：** https://antece1.github.io/night-lamp-111a/

![Combined schematic](schematic-combined-en.png)

## English

Final project for UC Berkeley Physics 111A (the electronics instrumentation lab) by Michael An and Jason Lei, demoed 2025-12-11: a night lamp that senses light and motion and cycles an RGB LED. This repository redraws the hand-drawn schematics from the final presentation as one interactive page.

What the page has:

- **Figure 1:** the six modules, each in its own box, as on the slides (light sensor Mode 1 and Mode 2, inverted indicator, fade-out delay, RGB ring oscillator, PIR motion sensor).
- **Figure 2:** the same circuit combined on one supply rail, with node A and node B wired directly.
- **Current flow:** blue dots move along every path that carries current in the selected state (bright or dark room, motion or none, each step of the RGB oscillator). Dots show conventional current, from + to ground; sparse dots mark a very small current.
- **Parts:** click any component to see what it looks like and what it does in this circuit. A full parts list is at the bottom.
- **Languages:** switch between Chinese and English at the top right.

How to read it: solid lines are drawn on the slides; dashed lines are inferred where the slides are unclear. Values and part numbers the slides don't give are left blank.

Files:

| File | What it is |
|---|---|
| `index.html` | The page (no build step, no external libraries) |
| `build_schematic.py` | Generates `index.html` and the four SVGs; every coordinate and every label lives here |
| `schematic-modules-{zh,en}.svg/.png` | Figure 1 as a static image |
| `schematic-combined-{zh,en}.svg/.png` | Figure 2 as a static image |

Rebuild:

```
python build_schematic.py
msedge --headless=new --hide-scrollbars --force-device-scale-factor=2 --window-size=1700,1290 --screenshot=schematic-modules-en.png schematic-modules-en.svg
msedge --headless=new --hide-scrollbars --force-device-scale-factor=2 --window-size=2800,840 --screenshot=schematic-combined-en.png schematic-combined-en.svg
```

(Same for the `-zh` files; Chrome takes the same flags.)

## 中文

UC Berkeley Physics 111A（电子仪器实验课）期末项目，Michael An 和 Jason Lei 制作，2025-12-11 展示：一个能感应光线和人体移动、还能让 RGB 灯轮流变色的小夜灯。这个仓库把期末展示里的手绘原理图重画成一个可以互动的网页。

网页里有：

- **图一：** 六个模块，按展示原图各画在自己的框里（光控模式 1 和模式 2、反相指示灯、延时渐灭、RGB 环形振荡、PIR 人体感应）。
- **图二：** 同一个电路合成在一条电源线上，node A、node B 直接连线。
- **电流动画：** 蓝色小点沿着当前状态下有电流的每一条路径流动（环境亮或暗、有人或没人、RGB 振荡的每一步）。蓝点画的是常规电流方向，从 + 流向地；稀疏的蓝点表示很小的电流。
- **元件说明：** 点任何元件，看它长什么样、在这个电路里干什么。页面最下面有全部元件一览。
- **语言：** 右上角切换中文 / English。

怎么读：实线是展示原图画了的；虚线是原图没画清、按推断补的。原图没写的阻值、容量和型号，图上就不写。
