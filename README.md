# Pyslvs-UI (revived)

[![Test](https://github.com/Terpsicle/Pyslvs-UI/actions/workflows/test.yaml/badge.svg)](https://github.com/Terpsicle/Pyslvs-UI/actions/workflows/test.yaml)

Design linkages, watch them move, check their speed, and export the parts for laser cutting.

> **This is a modified version.** [Yuan Chang (KmolYuan)](https://github.com/KmolYuan/Pyslvs-UI) wrote Pyslvs, and last updated it in July 2022.
> This version was modified in December 2026. Please report its problems here, not to the original author.

![The main window with Jansen's walking linkage](docs/img/revival-main.png)

## What changed

+ **Works again** on current Python (3.10 and 3.13), with NumPy 2.
+ **Correct motion:** the solvers were checked against exact formulas, and the errors were fixed. See the [engine](https://github.com/Terpsicle/pyslvs).
+ **Real speeds:** velocity and acceleration in mm/s and mm/s² at your motor's rpm.
+ **Transmission angle:** turns amber where friction could stop a real mechanism.
+ **Exports for making parts:** the DXF export works, is in millimetres, and has your bolt hole size and the fixed frame.
+ **Safe projects:** every file format saves and opens again, and a damaged file does not lose your work.
+ **New look:** a dark workspace with a large viewport.

![Velocity and acceleration plots of a crank](docs/img/revival-plots.png)

The full list is in the [changelog](docs/changelog.md).

## Install

**Windows:** download `Pyslvs.exe` from [Releases](https://github.com/Terpsicle/Pyslvs-UI/releases) and open it. It takes about 15 to 20 seconds to start. Windows may warn you, because the file is not signed.

**From source:** you need Git and a C++ compiler, see the [engine](https://github.com/Terpsicle/pyslvs#install).

```bash
git clone --recursive https://github.com/Terpsicle/pyslvs.git
git clone https://github.com/Terpsicle/Pyslvs-UI.git
pip install ./pyslvs
pip install ./Pyslvs-UI
pyslvs
```

`pip install pyslvs-ui` gives the original from 2022. Only Windows has been tested.

## First steps

1. **File > Example ...**, and choose "Jansen's linkage (Single)".
2. Press **Play** under the drawing.
3. **Inputs > Analysis**: set the input speed, tick Velocity and press **Plot**.
4. Export the parts as DXF from the **Project** tab.

The [original documentation](https://pyslvs-ui.readthedocs.io/en/stable/) explains the other tools. Its pictures show the old look.

## Limits

+ It works out motion only: not motor torque, friction, bending or strength.
+ Sliding joints export as round holes, not as slots.
+ The synthesis tools open and run, but they were not checked in full.

## Credits and license

Original work by Yuan Chang, 2016-2022, and the projects it is [powered by](docs/powered-by.md). To cite the original, see its [reference](https://pyslvs-ui.readthedocs.io/en/stable/references/#cite). This version was made together by Julian Hanks and Claude, an AI coding assistant. Julian set the goals and the design direction, made the decisions and tested the app. Claude wrote the code and the automated tests.

[AGPL-3.0](LICENSE), the same as the original.
