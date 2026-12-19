# 《辐射：新维加斯》（OpenBryo 启动壳）

基于共享纯净室 Rust 引擎运行时 [`github.com/gizlet/openbryo`](https://github.com/gizlet/openbryo)（`io.gizlet.runtime-openbryo`）的 Gizlet OS Schema 5 掌机启动壳。

> **零版权素材声明**：本启动壳不包含任何受版权保护的游戏数据、脚本、音频、模型、贴图或官方美术资源。你需要自备合法拥有的 PC（Steam / GOG）版游戏数据。

## 如何准备游戏数据

将你的游戏数据放入 TF2 卡（推荐路径 `ports/fallout-new-vegas/`）或 TF1 用户分区，然后在掌机进入 **设置 → 资源扫描 → 建立 / 更新索引**，系统即可自动识别并只读挂载为 `Data/`：

1. **OpenBryo 离线优化包（推荐，最省内存与加载最快）**：
   用 `openbryo pack` 从你自备的 PC `Data/` 烘焙出掌机优化包（ETC2 压缩贴图、Havok 碰撞、流式区块、语音与电台），将整个目录放进 `ports/fallout-new-vegas/`（内含 `.openbryo/pack.json` 与 `.openbryo/index.obidx`）。
2. **PC / Steam / GOG 原版目录**：
   直接放入包含 `Data/FalloutNV.esm` 与 `.bsa` 的原版游戏目录，或将原版 `Data/` 内容放入 `ports/fallout-new-vegas/`。

## 引擎特性

- 108/108 ESM 全记录解析与 328/328 SCDA 脚本指令覆盖。
- Havok 碰撞物理、第一人称蒙皮双臂/护甲袖与哔哔小子 3000、平开/滑门动画、GPU 硬件蒙皮与 Mali-G31 零 `discard` 高帧管线。
- 四模式动态灯光、哔哔小子照明、第一人称弹簧后坐力/硝烟/抛壳、3D 物理断肢血迹，以及按用户档案隔离的独立存档。
