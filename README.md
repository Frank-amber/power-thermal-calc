# power-thermal-calc

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](pyproject.toml)

Zero-dependency Python library and CLI for **power-electronics electro-thermal loss estimation** (temperature-coupled $R_{DS(on)}$ conduction + switching losses) and **forced-convection finned heatsink thermal resistance** modeling.

零依赖电力电子损耗与热网络计算工具，支持 SiC/MOSFET 结温迭代求解与强迫风冷翅片散热器热阻估算。

## Quick Start

```bash
pip install -e .
thermal-calc solve --preset SIC_1200V_40MOHM --i-rms 15 --v-bus 540 --f-sw 16000 --rth-sa 0.22
thermal-calc heatsink --fins 16 --height 30 --length 140 --gap 5 --velocity 3.5
```

## Testing

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Related Projects

Part of the [Frank-amber/bsp](https://github.com/Frank-amber/bsp) open-source engineering suite.

## License

MIT License — see [LICENSE](LICENSE).
