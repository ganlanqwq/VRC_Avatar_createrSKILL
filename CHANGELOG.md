# 更新日志

## 2.1（2026-11-27）

- 新增 `references/add-outfit.md` 快速加衣服：
  - 查记录 → 选版本 → 「穿上并接换装菜单」脚本（带预演）→ 「体检」脚本 → 一次 Play「切换 + 六格图」验收 → 汇报模板。
  - 附省时间的经验：只整体缩放；数字筛查、截图定论；不手动烘焙；要用户拍板的一次问齐。
- 体检脚本一次给出：
  - MA 组件、控制这套衣服的菜单参数；
  - 会改身体的条目，兽耳、尾巴、内衣候选；
  - Hips 比值和建议缩放，骨骼偏差；
  - 每个网格的穿模率、间隙、最低点（2 cm 网格加速）。
- 新增 #10 本地素材库：`references/asset-library.md`（结构、分类、命名、说明.txt 模板、维护），`scripts/library_catalog.py`（生成目录总览、检查缺本体、缺说明、缺预览图的素材，不改库）。
- 新增 `asset-records/`：本机记录用过的素材在库里哪、在哪个工程、用的版本和设置、状态。仓库里只放说明和模板，记录本身被 `.gitignore` 挡在外面。
- 开工清单加第 0 步「先查 asset-records」；`fit-check.md` 的截图检查优先用 Play 六格图。
- 全流程实测：用一套 Chiffon 版水手服正式跑了穿上、体检、Play 验收，测完从磁盘重新载入场景还原（文件哈希一致）。补充：骨骼转角只作参考（轴向不同会显示 179°）。

## 2.0（2026-11-27）

- 改成任何 Avatar 都能用的通用版：正文和参考文件只写通用步骤（怎么找、怎么量），不再写死某个模型的数值和物体名。
- 新增「新 Avatar 开工清单」：认模型、认工具链、认结构（FX 层分类、开关方向、同步位）、认身体（非 0 形态键、内衣兽耳尾巴）、认场景、对一遍约定，结果写进项目记忆。
- 新增 `references/conventions.md`：作者的默认做法（穿衣不隐藏身体、配色先原厂、菜单分外观/功能/道具、原版菜单去掉、FaceEmo 原版表情组 + 标准表情组、标签全中文、工作方式），换 Avatar 时默认沿用，不清楚的先问。
- 新增 `references/examples/salt.md`：把散在各处的 Salt 专用内容集中成一个完整实例（素体比例、体型键、原版 FX 结构、FaceEmo 分配表、拍图参数、shader 缓存文件夹等）。
- #4.4 改成「整理菜单」的通用做法；#4.5 和 `faceemo.md` 加了「先认清原版 FX 结构」的步骤。
- `fit-check.md`、`photo-shoot.md` 里的代码改用占位名（`AvatarName`、套装名），具体数值移到实例文件。

## 1.5（2026-11-27）

- 新增 #4.4 菜单整理风格（外观/功能/道具、空壳分类菜单、原版菜单去掉、参数改不同步）和 #4.5 表情用 FaceEmo，以及 `references/faceemo.md`（代码导入和应用、原版表情组的手势分配、清理导入结果、构建插件源码、Play 验证）。
- 新增 `unity/FaceEmoMenuPlacer/`：把 FaceEmo 菜单装进子菜单的 NDMF 构建插件。
- 新增 #3.6 给 PhysBone 加碰撞体（先用半径 × 半径曲线查静止姿态是否已穿进碰撞体）。
- 新增 #5.6 插件 shader 编译失败被缓存导致进 Play / 上传中止的修法。
- #0.4 同素体版本的选法（例：Salt 用 Chiffon 版，Sio 不是 Salt）；#1.2 配色先给原厂款、衣服自带兽耳尾巴要主动提出；#8 lilToon 调亮色；#9 参考图要进 Play 截。
- #4.3：MA 菜单名看 `label` 不看 `Control.name`；翻译前看 `m_inverted`/`isDefault`；全量核对改成进 Play 读构建后的菜单。
- 约束 1、10 理顺：不改厂商原始资产、副本和自建资产可以改；不删文件、不进回收站，挪到 `备份/`。
- 前置检查：多个 Unity 先 `set_active_instance`；同一 Unity 有别的会话时先打招呼。
- #6.2 Gesture Manager：读值别看 Animator；窗口最小化和别的组件抢 Animator 会让测试失效。
- 陷阱：codedom 实测能用 lambda/Func/命名参数；`execute_code` 静默失败的处理；`replay` 重复执行。
- 整理成可公开的仓库：README、LICENSE（MIT）、本文件；去掉本机路径和私人工程名；3.4 / 3.5 顺序；AAO 里手动烘焙的矛盾说法；过时的工具名。

## 1.4

- 新增 #9 拍立绘 / 做海报，以及 `references/photo-shoot.md`、`scripts/matte.py`、`scripts/clean_cut.py`。
- 硬性约束 15：拍图只动克隆或副本，不动本体。
- 姿势用 HumanPoseHandler；脸对准镜头用量角度加网格搜索（实例：17.9° 降到 1.4°）。
- 抠图教训：PS 描边和外发光会在洞里描白边，像没抠干净，改成只描外轮廓。
- pen：阴影按方框算；`Insert` 不渲染时用 `Copy`；用 `Export` 检查效果。

## 1.3

- 硬性约束 13、14：「导入」不等于「穿上」；穿完必须做对齐检查才算完成。
- 约束 10：用户要求时可以给 prefab 加 MA 脚本，变体只加在底板上。
- 新增 #1.5 对齐检查和 `references/fit-check.md`：骨骼偏移代码、几何穿模和间隙代码、内外层检查、截图角度、达标标准。
- 新增 #1.6：Setup Outfit 遇到只有 Head 骨骼的头饰会失败，报错窗口会卡住 MCP。
- #5.5 补充：菜单版 Manual bake 能用，一次只烘一套。

## 1.2

- 硬性约束：不上传/不 commit/不改 Object Toggle；改材质仅在用户明确要求时；多 Avatar 副本与 Play 材质实例。
- #3.5：禁止编辑器破坏性合并 PhysBone（MultiChild Ignore / 改 prefab PB）；还原用 `PrefabUtility.Revert*Component`；只用已有 AAO T&O。
- #4.3：菜单翻错资产要还原，只改 MA 菜单项（当时写的是 `Control.name`，1.5 改为 `label`）。
- #5.3：高跟鞋用 ShapeChanger，不用 Object Toggle。
- 新增 #6 AFK 双 Action → T-pose；#7 MotionSetup 面瘫/空 Face 轨；#8 材质诊断（MatCap/主贴图/法线/反射）。
- codedom：禁止嵌套 `void`。

## 1.1

- 新增 #3 性能与限制：PhysBone 计数与 AAO 合并策略、同步参数位宽超限的省 bit 顺序。
- 新增 #4 换装同步与菜单翻译：MA 自动参数机制、参数压缩器导致"别人看到旧衣服"的定位与修复、菜单翻译。
- 新增 #5 常见故障修复：洋红材质恢复（`Transform.Find` 前导斜杠坑）、鞋子位置（骨骼两趟平移）、MA ShapeChanger 形态键联动、不要用代码跑 NDMF 烘焙（会卡死）。
- 补充陷阱：codedom 的 `Object` 歧义、CJK 路径、`BakeMesh` vs 过期 `bounds`、多套衣服叠加干扰判断、临时相机清理。
- 硬性约束新增第 8 条：重操作前先保存场景。

## 1.0

- 初版：MA 换装 / 加件 / 删件流程 + AAO 性能优化。
