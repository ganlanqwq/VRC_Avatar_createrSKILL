---
name: vrc-avatar-creater
metadata:
  version: "2.1"
description: 通用的 VRChat Avatar 修改技能，适用于任何 Avatar：使用 Modular Avatar (MA) 和 UnityMCP 帮助用户修改 Avatar（快速加衣服、添加头发/尾巴/装饰、建立和整理本地素材库、穿完对齐与穿模检查、删除组件、优化性能、修同步问题、整理和翻译菜单、表情改用 FaceEmo、AFK/动作冲突、面捕空轨、水晶/特效材质），以及给 Avatar 摆姿势、拍立绘、抠图做海报。只要用户提到改 Avatar、换衣服、穿衣服、加头发、加减装饰、衣服/帽子/鞋对不齐或位置不对、穿模、删组件、动骨/PhysBone 超限、裙子乱动、参数超限/上传被拒、换装别人看不到、菜单翻译、重建/整理菜单、FaceEmo、手势表情、表情组、材质变洋红、脚从鞋子里露出来、高跟鞋形态键、AFK T-pose、跳舞面瘫、水晶颜色不对，或想让 Avatar 更好看/更流畅，就应该使用。用户说"给角色摆个动作""拍张图/立绘/宣传图""做海报""脸对着镜头""抠图不干净""换几种风格"时也用本 skill（见 #9）。同样适用于用户说"帮我穿这套衣服""加上这个猫耳""换发型""删掉某个部件""优化一下性能"等场景。需要 UnityMCP、Modular Avatar、NDMF 环境。
---

# VRChat Avatar 修改助手

使用 **Modular Avatar (MA)** 配合 **UnityMCP** 帮用户修改 VRChat Avatar。辅助使用 **Avatar Optimizer (AAO)** 优化性能。

> v2.1：加衣服走快速流程 `references/add-outfit.md`（三段脚本：穿上并接菜单 → 体检 → 一次 Play 拍六格图验收）；新增 #10 本地素材库（`references/asset-library.md`、`scripts/library_catalog.py`）和 `asset-records/`（本机记录用过的素材在哪、怎么用的，开工先查）。v2.0 起正文只写通用步骤，默认做法在 `references/conventions.md`，具体 Avatar 的数值在 `references/examples/`。

**参考文件**：快速加衣服 `references/add-outfit.md`，素材库 `references/asset-library.md`，用过的素材记录 `asset-records/`（只在本机），默认约定 `references/conventions.md`，实例 `references/examples/`，穿完检查 `references/fit-check.md`，拍图做海报 `references/photo-shoot.md`，FaceEmo `references/faceemo.md`；FaceEmo 菜单位置插件源码 `unity/FaceEmoMenuPlacer/`。

## 硬性约束（必须遵守）

1. **不改厂商的原始资产**（FBX、原版材质 / prefab / 动画 / 菜单 / 控制器）。能在场景层级里做的就在层级里做（实例化、`DestroyImmediate` 删场景子物体）；必须改资产时先复制一份，改副本（菜单副本放 `Assets/菜单/`，材质、贴图副本放 `贴图&材质/`）。哪些资产可以直接改见约束 10。
   - **不删文件**：不用 `AssetDatabase.DeleteAsset`，也不要送进回收站（有的 Windows 环境里从工具「送进回收站」实际是直接永久删除，曾因此丢过整个工程）。不要的资产挪到项目根的 `备份/` 文件夹（在 Assets 外面，不会出现重复 GUID）。
2. **导入任何包后要主动刷新** Unity，不要让用户刷新。用 `refresh_unity(mode="force", wait_for_ready=true)`。
3. **尽量减少用户手动操作 Unity**，你来动手。但**要多问用户问题**，尤其涉及配色、取舍、是否删除这类主观决定时。
4. **适当用截图获取信息**。用 `manage_camera screenshot` 看效果。如果当前模型/环境无图形模态，则让用户手动操作并说明。
5. **删除组件时必须连带删除该组件的骨骼**（骨骼根节点及其所有子骨骼），以及与之配套的 PhysBone。这是最重要的经验，很多用户会遗漏。
6. 优先选择**适配用户原 Avatar** 的组件/预制件；如果没有，才询问用户是否使用"与原 Avatar 同一身体素材"的其他 Avatar 的组件。
7. 涉及包安装（如 AAO）时**不要擅自安装**，必须先询问用户。
8. **重操作前先保存场景**。Unity 卡死/崩溃会丢掉未保存改动（见 #5.5）。做耗时/危险操作（烘焙、批量改层级）前，先 `manage_scene save` 或提醒用户保存。
9. **未经用户明确要求：不上传 Avatar、不 git commit、不改 Object Toggle。** 用户说「改这个菜单 / 把上一步还原」时，只改他指的那一层（常见：只改 MA 菜单项的 `label`，还原误改的 `VRCExpressionsMenu` 资产）。
10. **哪些资产可以改**：
    - 副本和自己建的资产（`Assets/菜单/` 里的菜单和参数条、复制出来的材质和动画、自己写的工具）可以直接改。
    - 用户明确要求改材质 / 贴图槽 / 动画片段时，可以改对应 `.mat` 的贴图引用和颜色。
    - 用户明确要求「给预制件加 MA 脚本」时，可以改 prefab。用 `PrefabUtility.LoadPrefabContents` / `SaveAsPrefabAsset`。多个颜色款是同一个底板的变体时，只加在底板上，让变体继承，不要每款各加一份。
    - 仍然禁止：改 FBX、`AssetDatabase.DeleteAsset`、在 prefab 上破坏性增删 PhysBone（见 #3.5）。
11. **场景里可能有多个 Avatar 副本**（如 `<名字>` 与面捕版 `<名字>_FT`）。先确认 Gesture Manager / 用户正在看的是哪一个；改材质或组件时两边都查，避免改了 A、用户盯着 B。
12. **Play 模式下看到的可能是材质实例**。改完 `.mat` 若颜色没变，先停 Play 再看；截图前确认看的是 Scene 还是 Game。
13. **「导入」不等于「穿上」**。用户只说导入 / 整理时，只导入资产、整理文件夹，不往 Avatar 上穿。用户明确说「穿上」「给 xx 换上」时才穿。
14. **穿上任何东西后，必须做完 #1.5 的对齐检查才算完成**。适用于衣服、帽子、鞋、配饰。骨骼偏移、穿模、多角度截图都达标，才能汇报「穿好了」。没达标的，要在汇报里写清楚。
15. **拍图只动克隆，不动本体**（#9）。换衣服拍、换表情拍、去掉配饰拍，都在临时副本上改完再烘焙；拍完删掉克隆和副本，保存场景，确认 `dirty=False`。

## 前置环境检查（每次开始前）

- 确认 UnityMCP 已连接：读 `mcpforunity://instances`。经常同时开着几个 Unity 工程，**每次先 `set_active_instance` 指定工程**，否则会改错。
- 同一个 Unity 可能有别的会话也在改。动场景前看一眼 `isDirty`，保存、进 Play 之前和对方打招呼。
- 确认 `mcpforunity://editor/state` 的 `data.advice.ready_for_tools` 为 true，否则等待。
- 确认项目里有 MA 和 NDMF：场景根应有 `nadena.dev.ndmf__Activator` 或类似对象，Avatar 身上有 MA 组件。
- 若检查环境时正处于 Play 模式，先 `manage_editor stop` 退出再操作。
- 每次动手前先截图记录当前状态，便于对比。

## 新 Avatar 开工清单（第一次接手某个 Avatar 时）

先把下面几项查清楚，结果写进项目记忆，之后每次开工读记忆就行，不用重查。

0. **查记录**：`asset-records/` 里有没有这个工程、这个 Avatar 的记录（用过哪些素材、在哪、怎么调的），有就先读。
1. **认模型**（#0.1）：FBX 路径 → 作者、模型名、素体。查有哪些同素体模型（#0.4），并量出 Hips 高度，以后选衣服版本和缩放都用得上。
2. **认工具链**：看 `Packages/` 和 Avatar 上的组件，确认装了哪些：MA、NDMF、AAO、VRCFury、FaceEmo、Gesture Manager、lilToon，以及 TightsTailor、BodyPen 这类会在构建时生成东西的插件。缺的不要自己装（约束 7）。
3. **认结构**：
   - Descriptor 的菜单、参数条、各层控制器；
   - FX 每层用到的参数，分出手势表情层、表情选项层、开关层；
   - 每个原版开关是「打开显示」还是「打开隐藏」；
   - 同步位总数（#3.4）。
4. **认身体**：
   - 脸部网格（视位网格）和身体网格；
   - 身体上所有非 0 的形态键（体型调整键会影响穿衣，见 `fit-check.md` C）；
   - 内衣、兽耳、尾巴各是哪个物体。
5. **认场景**：同一个 Avatar 有没有多个副本（约束 11），有没有别的组件会抢 Animator（例：舞蹈播放器开着自动播放）。
6. **对一遍约定**：按 `references/conventions.md` 逐条确认哪些要沿用。和这个 Avatar 有关的取舍先问一次，记下来。例：底层内裤留不留、FaceEmo 菜单放哪、哪些原版功能要保留。

做法可以参考 `references/examples/salt.md`，那是按这份清单整理出来的一个完整实例。

---

## #0 核心流程

### 0.1 检查 Avatar 的 FBX / Avatar 信息

目标：搞清楚原 Avatar 是什么模型、作者是谁、用什么身体素材，方便选择适配的服装/配件。

做法：
1. 在场景里找到 Avatar 根对象（带 `VRCAvatarDescriptor` / `Animator` / `PipelineManager` 的那个，可能有 `GesturerManager`、NDMF 激活器在旁边）。用 `find_gameobjects` 或 `manage_scene get_hierarchy` 定位。
2. 读 `mcpforunity://scene/gameobject/{id}/components`（`include_properties=true`）拿 `Animator.avatar` 字段 → 这就是 FBX 资产路径。
3. 从路径推断模型来源（如 `Assets/原版/Amatousagi/Chocolat/FBX/Chocolat.fbx` → 作者 Amatousagi/あまとうさぎ，模型 Chocolat）。记录：作者 / 模型名 / Humanoid 类型 / humanScale / 骨骼结构 / 是否带 kisekae 换装。
4. 记录 Avatar 的 animator controller、expression menu / parameters，以及 Body SkinnedMesh（elid/viseme 指向它）。
5. 输出给用户：这个 Avatar 是什么，方便用户选择服装。

### 0.2 导入资产包后检查材质

1. 导入包后**立即刷新 Unity**（约束 2）。
2. 检查核心资源（服装 prefab 等）是否有材质：搜 `Assets/.../Material` 目录下的 `.mat` 文件（`manage_asset search filter_type="Material"`）。
3. 如果没找到材质，**先在原包的位置（FBX 同目录）搜寻材质包**。
4. 如果原位置也没有，**询问用户**材质在哪。

### 0.3 删除组件/部件

用户要求删除任何组件/部件时：
1. 先定位要删的对象（SMR 网格、骨骼根、PhysBone 组）。用 `execute_code` 列出 `GetComponent<SkinnedMeshRenderer>`、骨骼 `Find(...)`、`GetComponent<VRCPhysBone>` 等，拿到精确 instanceID 和父子关系。
2. 删除范围（**连带骨骼**）：
   - 该部件的 **SkinnedMeshRenderer 所在的 GameObject**
   - 该部件绑定的**骨骼根节点**（如 `Head/Hair_Root`、`Head/Ear_Root`、`Hips` 下的尾巴根），连带所有子骨骼
   - 配套的 **PhysBone**（如 `AvatarDynamics/PB/xxx`）及其子对象
3. 删除前**先确认要删的对象**，不确定时列出候选让用户拍板（例如"新发型自带的耳饰" vs "原模型的兽耳"）。
4. 用 `GameObject.DestroyImmediate(obj)` 删除场景对象，`EditorUtility.SetDirty(avatarRoot)` 标记场景脏。**只删层级，不删资产。**
5. 删完后进 Play 截图验证：无穿模、无残留、无关部件（尾巴/翅膀/其它衣服件/新发型的发丝物理骨）完好。
6. **删完必须复查性能计数**（PhysBone / 参数位宽 / Collider），因为用户删东西常是为了过限制（见 #3）。

### 0.4 查询与原 Avatar 同身体素材的其它 Avatar

当没有直接适配用户原 Avatar 的组件，需要"借用"同一身体素材的其它 Avatar 的配件时：
- 上网查询（如 booth.pm）：用网页搜索搜作者名 + 配件关键词，或直接找出该身体素材对应的其它模型。
- 把结果告知用户，让用户决定是否选用。
- **按模型分版本的衣服包，没有这个 Avatar 的版本时**：用同素体的版本，并且量 Hips 高度确认比例，穿完照样做 #1.5。**名字像的不一定是同一个模型**，以实测比例为准。按模型分包的只导入材质和要用的那一版。实例（Salt 用 Chiffon 版、Sio 不是 Salt）见 `references/examples/salt.md`。

---

## #1 添加外观组件（衣服/尾巴/头发/小装饰）

**加衣服先走快速流程 `references/add-outfit.md`**：先查 `asset-records/` → 选版本 → 一段脚本穿上并接进换装菜单（可先预演）→ 一段脚本体检 → 进一次 Play 切到这套拍六格图 → 汇报并更新记录。下面 1.1–1.6 是细节和出问题时的查法。头发、尾巴、小配件也可以照这个流程，只是不接换装菜单。

### 1.1 检查 MA 适配（关键步骤）

1. 检查要导入的包（或已导入的包）里的核心资源（服装 prefab 等）**是否包含 MA 相关脚本**。
2. 扫描方式：搜索 prefab 源文件（YAML）里是否有 MA 组件。MA 组件以 guid 形式存储在 `m_Script`，常见包含：
   - `ModularAvatarMergeArmature`（骨架合并）
   - `ModularAvatarMergeAnimator`（动画合并）
   - `ModularAvatarMenuInstaller` / `MenuItem` / `MenuGroup`（菜单）
   - `ModularAvatarBlendshapeSync`（表情同步）
   - `ModularAvatarBoneProxy`（骨骼代理）
   - `ModularAvatarShapeChanger` / `ObjectToggle` / `MaterialSetter` / `MaterialSwap`（响应式组件）
   - `ModularAvatarMeshSettings` / `Parameters` / `OutfitRoot`（辅助）
   **注意：不需要详细检查每个组件，能扫描到任何 MA 脚本即视为有 MA 适配。**
   - 可直接用 `manage_asset search filter_type="Prefab"` 找到包目录，再用 explore agent 或 grep 源 prefab 的 `m_Script` guid 反解组件名。
3. **有 MA 适配** → 直接把 prefab 实例化到 Avatar 下（`Instantiate` + `SetParent(avatar, true)` + local 归零），MA 会在 build/play 时自动合并骨骼、处理适配。
4. **没有 MA 适配** → 自己做 MA 适配：
   - 优先用 **MA 快捷穿衣**（`Setup Outfit` 菜单：自动加 MergeArmature + OutfitRoot）。
   - 或手动添加 MA 组件（MergeArmature / BoneProxy 等）。
   - **根据组件类型选择绑定的骨骼**（若无 MA 适配时手动指定）：
     - 头发、发卡、帽子、头饰 → 绑 `Head`
     - 尾巴、下半身裙类 → 绑 `Hips`
     - 衣服躯干 → 绑 `Chest` / `Spine`
     - 手部装饰/武器 → 绑 `Hand.L` / `Hand.R`
     - 其它按 humanoid 骨骼合理分配
5. 若包内只适配了"与原 Avatar 同身体素材"的其它模型：告知用户，请其决定是否使用。

### 1.2 询问配色要求

1. 添加前**先询问用户的配色要求**（要什么颜色）。
2. **先给原厂配色**，自己调的颜色作为额外选项并排给用户看。实例：用户三次都在看完自调色后选回了原厂色（奶茶色、紫色款、直接不用）。
   - 要自调色时，对照用户已经喜欢的那件衣服，量它渲染出来的颜色去配，效果最好。
   - 调色一律复制材质再改，原材质不动。lilToon 调法见 #8。
3. 一个包内常有多个颜色 prefab（如 `1.Main`…`10.Pink`），**逐套测量后再选**（见 1.3）。
4. **衣服自带兽耳、尾巴时**：会和 Avatar 自己的耳朵尾巴叠在一起。在穿衣汇报里主动提出，问用户要不要删；删时连同只被它使用的骨骼和 PhysBone 一起删（约束 5）。

### 1.3 放置与校验

1. 实例化到 Avatar 下后，按 **#1.5 对齐检查**逐项做完，不要只截一张图就算过。
2. 如果位置不对 → 用 MA **对齐骨骼**（`Merge Armature` 的 Reset position / Position Lock / 调整骨骼名匹配 / Scale Adjuster 匹配；或 `Move To`、`Scale Adjuster`、`Floor Adjuster` 修位置）。
3. **不要套用统一缩放修正**（例如「某作者的衣服统一乘 1.05」）。**必须逐套实测**：
   - 用 `SkinnedMeshRenderer.BakeMesh(new Mesh())` 取衣服在场景里的**世界包围盒**；
   - 比较衣服 armature 的 `Hips`/`Head` 世界坐标与 Avatar 的比值；
   - 比值 ≈ 1.000 就不用改。有些衣服根节点 scale 是 0.94xx 但内部骨骼偏移已补偿，实际是对齐的。
   - 注意：**`BakeMesh` 结果要按 renderer 自身 transform 换算**；若 renderer 的 position=(0,0,0)、lossyScale=(1,1,1)，则 local == world。先确认这一点再比较数值。
   - 注意：**切换 SetActive 后立刻读 `Renderer.bounds` 会拿到过期值**（默认 c(0,0.72,0) s(2,2,2)）。要用 `BakeMesh`，或先截图。
4. 对齐后若仍不行（例如需要手动布局）→ 调整到可调为止；无法解决的，**向用户说明**，需要用户手动帮忙的部分明确告知。

### 1.4 手动调位置 & 求助用户

1. 如果某些组件需要手动微调位置（帽子对位、头发贴合度等），**你来调节**（用 move_relative / 设置 transform / MA 的对齐工具 / 截图迭代）。
2. 如果你调不好（模型无图形模态难以判断，或超出能力），**请用户帮忙**，并说明具体需要用户做什么。
3. **多套衣服同时开启会让截图无法判断问题**。排查"某件位置不对"时，先把**所有衣服 SetActive(false)**，只开一件再截图；否则蓝色/白色系衣服叠在一起根本看不出是谁的问题。

### 1.5 穿完必须做对齐检查（硬性，见约束 14）

详细步骤和可直接运行的代码在 **`references/fit-check.md`**，每次穿完都要读一遍再做。

| 步骤 | 做什么 | 达标标准 |
|---|---|---|
| A | 只开身体和这一件 | 别的衣服全关，并记下关了哪些 |
| B | 比较衣服骨架和 Avatar 同名骨骼 | Δpos ≤ 2 mm，Δrot ≤ 1°，缩放比 0.99–1.01 |
| C | 几何检测穿模和间隙；内外层也测 | 穿模顶点 < 1% 且不在显眼处；贴身衣物间隙中位数 0.5–5 mm；鞋底 y ≈ 0 |
| D | MA 预览或手动烘焙后，从正、背、左、右截图；头饰加顶视图，鞋加脚部特写 | 看不到穿模、悬空、错位 |
| E | 恢复临时关掉的东西，保存场景 | 汇报写数字、附截图；没修好的写清楚位置和偏差 |

要点：

- **编辑器里衣服还在自己的骨架上**，MA 合并要到烘焙或上传时才发生。所以先量 B。B 不达标时，C 和截图都不可信。
- **给别的模型做的东西会有偏差**，即使是同素体也一样（例：按另一个模型的头做的贝雷帽会偏低）。要把头饰的 Head 骨骼对准 Avatar 的 Head，再看侧面图。
- **Avatar 身体开着衣服没有的形态键**（缩胸、收胯这类体型键），会造成空隙或穿模。修法见 fit-check.md 的 C 节。

### 1.6 MA「Setup Outfit」失败、卡住 MCP

- 只有 `Armature/Head` 一根骨骼的头饰（帽子、贝雷帽），Setup Outfit 会失败，并弹出模态报错窗口 `ESOErrorWindow`。
- 窗口开着的时候，Unity 主线程被挡住，所有 MCP 调用都会超时。
- **关窗口**：Unity 以管理员身份运行时，computer-use 点不到它。改用管理员权限的 PowerShell，对这个窗口发 `WM_CLOSE`：用 `EnumWindows` 找到 Unity 进程里标题对应的窗口，再 `PostMessage(h, 0x0010, 0, 0)`。
- **之后的做法**：不要再点 Setup Outfit，手动加 Merge Armature。头饰放在 `Armature/Head` 上，目标设为 `Armature/Hips/Spine/Chest/Neck/Head`。加完照样做 #1.5。

---

## #2 辅助：AAO 性能优化

**前提**：确保用户**已安装 AAO 包**。如果有，询问用户是否需要优化。如果确认用户没装（或不确定），**先询问用户是否需要安装，不要擅自安装**。AAO 文档：https://vpm.anatawa12.com/avatar-optimizer/beta/en/docs/tutorial/basic-usage/

### AAO 关键认知
- AAO 是**非破坏**工具，只在进入 Play 或 build 时处理，**绝不改变外观**；如有外观变化=bug。
- 组件分两类：**Avatar Global**（挂 Avatar 根，如 TraceAndOptimize）和 **Edit Skinned Mesh**（挂某个 mesh，如 MergeSkinnedMesh、RemoveMesh）。
- **AAO 只在 build/upload 时通过 NDMF 生效**，所以加了组件后**编辑器里的 PhysBone 数量、骨骼数不会变**——不要以为没生效。真正的数字看上传时 VRChat SDK 的报告。

### 常用 AAO 组件
- **Trace And Optimize (T&O)**：加在 Avatar 根，一键自动优化。自动删多余/冻结 BlendShape、删无用物体/PhysBone、**自动合并同类 PhysBone**、合并骨骼、合并 Mesh、优化 Animator 层、优化纹理。**大多数情况放这一个就够。**
- **Remove Mesh By BlendShape**：用"缩胸/收笼"类表情删除被衣服遮挡的面，省成本。`Tolerance` 调删除范围（删多了调小、删少了调大）。
- **Merge Skinned Mesh**：手动合并多个 SkinnedMeshRenderer（T&O 通常自动做，特殊时才需要）。
- **Merge PhysBone**：手动把多个 PhysBone 合并成一个（T&O 通常自动做；需要精确控制时才加）。
- 其它：Max Texture Size（需 mipmap，Crunch 压缩不兼容）、Merge Material、Freeze BlendShape 等。

### 使用注意
- 改完后让用户**上传验证**，或用 Play 模式的 Actual Performance Window 检查性能（upload 面板的等级对非破坏工具不准确）。**不要自己点上传。**
- 想看构建结果：菜单 `Tools/NDM Framework/Manual bake avatar` 可以用；**不要用代码调 `ProcessAvatar`**，会卡死 Unity（见 #5.5）。
- **T&O 推荐字段**（用户已有 AAO、只要动骨过硬限时）：`optimizePhysBone=true`，`skipMergePhysBones=false`，`skipReplaceEndBoneWithEndpointPosition=false`。挂在**用户正在用的 Avatar 根**上。编辑器里 PB 数量不会下降，这是正常的。

---

## #3 性能与限制（VRChat 硬性上限）

### 3.1 必须记住的上限

| 项目 | 上限 | 说明 |
|---|---|---|
| PhysBone 组件数 | **256**（硬限） | 超出会拒绝上传。Poor 评分约 32 组件 |
| PhysBone 影响骨骼数 | **8192**（硬限） | Poor 评分约 256 根受影响 Transform |
| PhysBone Collider | **256** | Poor 评分约 32 |
| 同步参数位宽 | **256 bit** | Int/Float = 8 bit，Bool = 1 bit |
| SkinnedMesh 骨骼数 | 256 | 每张网格 |

### 3.2 统计 PhysBone（正确写法）

```csharp
// 正确命名空间！VRC.Dynamics.VRCPhysBone 不存在
var av = GameObject.Find("Avatar名").transform;
var pbs = av.GetComponentsInChildren<VRC.SDK3.Dynamics.PhysBone.Components.VRCPhysBone>(true);
var cols = av.GetComponentsInChildren<VRC.SDK3.Dynamics.PhysBone.Components.VRCPhysBoneCollider>(true);
var recv = av.GetComponentsInChildren<VRC.Dynamics.ContactReceiver>(true);
```
- 遍历时把每个 PhysBone 的 `rootTransform`（若无则自身 transform）的子树收进一个 `HashSet<Transform>`，其 `Count` 才是**去重后的影响骨骼数**。
- 按「顶层对象名 + rootTransform 的父物体」分组，得到**合并后的大致数量**：AAO 会把同一父骨骼下、参数兼容的 PhysBone 合并成 1 个。若分组数 ≤ 256，加上 T&O 基本就能过。
- 常见浪费写法：**一根骨骼挂一个 PhysBone**（pb 数 == 骨骼数），这时合并收益最大。
- 也可统计 `rootTransform` 子树没有任何子骨骼的 PhysBone（等于没用），可直接删。

### 3.3 优化顺序（从省事到动刀）

1. **加 AAO `TraceAndOptimize` 到 Avatar 根**（默认已开 `optimizePhysBone` / 自动合并 PhysBone / 删无用对象）。**这是用户只要「动骨 < 256」时的首选，且必须是非破坏的。**
2. 删掉**没在用的**头发/衣服/插件（每个 PhysBone、每个菜单开关都算数）。先问用户平时用哪些。
3. 手工加 AAO `MergePhysBone`（NDMF 时合并，不改场景里的 PB 组件）精确合并（少见）。
4. 用真实上传验证最终数字（你不点上传）。

### 3.4 同步参数位宽超限（"参数不够了 / 上传被拒"）

- 症状：VRCFury 弹窗 `Your avatar uses 312/256 bits ... could only get it down to 287/256`。
- 位宽表：`Bool = 1 bit`，`Int = Float = 8 bit`。
- 省 bit 的优先级（副作用从小到大）：
  1. 删掉**控制器里完全没用到**的参数（VRCFury 会点名）。
  2. 把**只能靠 OSC 改**的参数（不跑 OSC 程序就永远不变，如没放进菜单的原版开关、`FTOn/FTOff`）改成**不同步**。
  3. 把 **`OSCm/Binary/*`**（OSCmooth 的二进制平滑参数，常有上百个 bool）改成**不同步**——收益最大，副作用最小。
  4. 取消**面部追踪**参数的同步（别人就看不到你的面部追踪了）——副作用最大。
  5. 删掉不用的衣服/插件（每个菜单项都占 bit，通常比抠参数更有效）。
- 在编辑器里看构建后的参数条：NDMF/VRCFury 会生成 `xxx(Clone)` 的 VRCExpressionParameters（临时资产，通常在 `Packages/nadena.dev.ndmf/__Generated/` 下，**会被自动清理**，不一定能读到磁盘）。最简单的办法是进 Play，读 `VRCAvatarDescriptor.expressionParameters.CalcTotalCost()`。
- 去掉了菜单的原版功能（例：原版服装、表情选项），参数**留在参数条里但改成不同步**：默认值不变，也不占位（实测省下二三十位，足够放下 FaceEmo）。

### 3.5 禁止破坏性合并 PhysBone（裙子会乱动）

用户说「动骨超了，帮我优化」**不等于**可以在编辑器里改 PhysBone 层级。

**会翻车的做法（实测：做动作时裙子乱晃）：**
- 把多根 PhysBone 的 `rootTransform` 改到 armature 父骨骼，再设 `multiChildType = Ignore`
- 在 prefab 上 `DestroyImmediate` 掉大量 PB、再 `AddComponent` 几个「合并后」的 PB
- 给裙子/头发加 dummy parent 然后在场景里合并

**正确做法：**
1. 若已经破坏性改过：用 `PrefabUtility.RevertRemovedComponent` / `RevertAddedComponent`（或整段 `RevertObjectOverride`）把 Avatar prefab 上的 PB / Collider **还原**，确认编辑器计数回到改之前。
2. 只保留/添加用户**已经在用**的 AAO：`TraceAndOptimize` 在 Play/上传时合并。
3. 向用户说明：编辑器里仍可能是 200+ 个 PB，**构建后**才会 < 256。

用户原话级约束：「我只要求动骨小于 256，用我现在已有的非破坏性优化工具」。

### 3.6 给 PhysBone 加碰撞体

- **先查静止姿态下是否已经穿进碰撞体**：用 PhysBone 半径 × 半径曲线（不是只看基础半径）算每根骨骼的实际半径，再和碰撞体比。静止时就重叠的话，加上碰撞体会把头发、链子整段推开。实例：一组侧发根部的实际半径约 24 mm，静止时已经在头部碰撞球里 6–9 mm，加 Head 碰撞体会把它推出约 1 cm，所以那组不加 Head。
- 碰撞体用 MA BoneProxy（保持世界坐标）挂到对应骨骼上，跟着 prefab 走。
- 网格子物体放进 PhysBone 的 `ignoreTransforms`。
- 进 Play 把碰撞体移进去，看是否被推开；Unity 窗口最小化时 PhysBone 不模拟（见 #6.2）。

---

## #4 换装同步、菜单与表情

### 4.1 MA 换装参数是怎么来的

- MA 的 `ModularAvatarMenuItem` + `automaticValue = true` 会**自动生成**一个 Int 参数（常见名 `Clothes`、`Hairs`），值依次 1,2,3…，配合 `ModularAvatarObjectToggle` 开关对应衣服。
- **关键机制**：MA 只在参数**未在 Avatar 的 ExpressionParameters 里声明**时才新建（`ParameterAssignerPass.cs` 里的 `!declaredParams.ContainsKey(paramName)`）。**已声明的以声明为准，包括 `networkSynced`**。
  → 想强制某参数同步，就在 Avatar 的 ExpressionParameters 资产里**显式声明**它（`networkSynced: 1`）。
- 源码位置：`Packages/nadena.dev.modular-avatar/Editor/ReactiveObjects/ParameterAssignerPass.cs`。

### 4.2 「换装别人看不到 / 别人一直看到旧衣服」排查

按顺序查：
1. **菜单项是否 isSynced**：场景里每个 `ModularAvatarMenuItem` 的 `isSynced`/`isSaved`（YAML 里是 `isSynced: 1`）。正常应为 1。
2. **Avatar 的 ExpressionParameters**：`VRCAvatarDescriptor.expressionParameters` 指向的 `.asset`。若 `parameters: []`（空），则全靠 MA 自动生成。
3. **第三方"参数压缩器"（高频真凶）**：
   - 本类项目常见 `Harishiroom` 的 **VRCParameterCompressor**（`Assets/脚本/参数压缩器-初音的VRC小店/ParameterCompressor/`）。
   - 它会把所有 **Int/Float 且同步**的参数**取消同步**，改用自己生成的 `PC_Sync_Int_*` / `PC_Sync_Float_*` 通道 + 自动生成的 FX 编解码层来传。
   - 一旦远端解码失败，别人就**一直看到默认（旧）衣服**——正是这个症状。
   - **修复**：把参数加进该组件的 `excludedParameters`（Inspector 里能勾选，或直接改场景 YAML），或干脆 `enableCompression: 0`。
     - YAML 改法：找到 `VRCParameterCompressor` 的 MonoBehaviour，把 `excludedParameters: []` 改成
       ```yaml
         excludedParameters:
         - Clothes
         - Hairs
       ```
     - 若构建后位宽远低于 256（如只有 71/256），**压缩器根本没必要开**，直接关掉最省事。
   - 同类工具还有别的实现，凡"参数压缩/优化"组件都要怀疑。
4. 其他 Int/Float 开关（`AnimPose_*`、`Breast_Size`、`EM_EMOTE_PATTERN` 等）也可能被压缩器接管，同样加进排除列表。

### 4.3 菜单翻译成中文

1. **MA 菜单项显示的名字**：MA 1.18 起看的是 `ModularAvatarMenuItem` 的 **`label`** 字段（SerializedObject 里叫 `label`），`Control.name` 不生效；`label` 为空时才显示 GameObject 名字。MA 1.18.7 实测。保险起见 `label` 和 `Control.name` 一起改。
   - 翻译开关前先看 `m_inverted` 和 `isDefault`：反转 + 默认开 = 打开是**显示**（例：衣服配件的「书包」开关），不要写成「隐藏…」。拿不准就进 Play 切一下。
   - `MenuSource = Children` 的项：文字就是它自己的 `label`。
   - `MenuSource = MenuAsset` 的项：文字来自它引用的 `VRCExpressionsMenu` 资产。
2. **菜单资产**（`VRCExpressionsMenu` 的 `.asset`）：直接改 `controls[].name`。注意 `type 103` 是 SubMenu，要顺着 `subMenu` 的 guid 递归翻译。
3. 富文本标签（如 `<b><color=#E5A4BF>xxx</color></b></size>`）要**保留标签**，只翻译文字。
4. **FaceEmo 生成的菜单**（`Assets/Suzuryg/FaceEmo/Generated/<时间戳>/FaceEmo_ExMenu.asset`）每次应用都会重建，不要直接改它。表情组名、「表情选择」里的条目名都要从 FaceEmo 的数据和动画文件名去改，见 #4.5。
5. 翻译完跑一次全量核对：**进 Play**，从 `VRCAvatarDescriptor.expressionsMenu` 递归（这时已是构建后的完整菜单，包括 MA 装进来的项），统计含 3 个以上拉丁字母或假名的标签，以及每页项数（≤ 8）。
6. **改错目标要立刻还原。** 用户指着场景里的 MA 菜单（如某套衣服的「xx配置」）时，只改那些 `ModularAvatarMenuItem` 的 `label`（和 `Control.name`）。不要去改第三方衣服自带的 `ExpressionsMenu` `.asset`（日文包菜单）。改错了用 git/备份把 `.asset` 还原，再只改 MA。

### 4.4 整理菜单

用户要「重建 / 整理菜单」时，按 `references/conventions.md` §2 的默认分类来（外观 / 功能 / 道具，标签全中文，原版菜单去掉）；用户有自己的参考 Avatar 时，照那个 Avatar 的菜单来，具体路径记在项目记忆里。

做法：
- **位置**：菜单资产放 `Assets/菜单/`，参数条放 `Assets/菜单/参数条/主参数条.asset`，Avatar Descriptor 指向这两个。改之前把场景和整个菜单文件夹复制到项目根的 `备份/`。
- **分类菜单是空壳**，用 MA Menu Installer 的 `installTargetMenu` 装进去；一个物体下的子项要整组装进去时，用 MA Menu Group。
- **原版菜单**：要保留的复制到 `Assets/菜单/` 再翻译；要去掉的，菜单资产挪到 `备份/`，对应参数改成不同步（见 #3.4）。原版功能还要用的，做成新的 MA 菜单或 FaceEmo 表情。
- **一套衣服拆成单独开关**：给每个部件建一个 MA MenuItem + ObjectToggle（反转 + 默认开 = 打开显示）。先查清楚 PhysBone 属于哪个网格（看骨骼权重），跟着对应部件一起开关。
- **标签**：按开关的实际效果翻译（#4.3），删掉已经不存在的部件对应的菜单项。
- 进 Play 读构建后的菜单核对：没有非中文标签、每页 ≤ 8 项、同步位没有超。
- 先问用户：要不要留某个原版功能、FaceEmo 放主菜单第一层还是子菜单。

### 4.5 表情用 FaceEmo

完整做法和可运行代码在 **`references/faceemo.md`**，动手前读一遍。要点：

1. **FaceEmo 已在工程里时**（`Packages/jp.suzuryg.face-emo`；中文环境常见的是汉化版 1.6.x，代码相同），不用装；没有时先问用户。
2. **用代码建，不要点层级图标**：`LaunchFromNew` 会弹模态对话框，卡住 MCP。用 `CreateCommand` + `FaceEmoInstaller` + `ExpressionImporter` 导入，`IFxGenerator.Generate` 应用。
3. **表情组按默认约定做**（`conventions.md` §3，顺序即菜单顺序）：
   - **原版表情组**（默认）：原版「表情选项」里叠加型的开关各复制成动画，做成一个手势表情组。手势分配沿用原版已有的对应，其余按情绪相近分配，先把分配表给用户看。Salt 的分配表见 `examples/salt.md`。
   - **标准表情组1、2……**：从原版 FX 手势层导入的那几套。
   - 不另做「固定某个表情」的开关，用 FaceEmo 的「表情选择」。
   - 做新表情组前先出一张样张给用户看。
4. **导入后要清理**：删掉没有手势条件的分支（从 AFK、眼睛、选项层误收进来的）；闭眼类表情关掉眨眼；表情组和「表情选择」的名字改成中文（后者是动画文件名，改 `Imported/` 里的副本名即可）；打开 `EmoteSelect_UseFolderInsteadOfPager`，去掉英文「More」翻页。
5. **菜单放子菜单**要用构建插件（源码在参考文件里），因为 FaceEmo 每次应用都会重建 Menu Installer。
6. 原版的表情 FX 层不用删，FaceEmo 的层在后面会盖掉；MA 的 ShapeChanger 还能生效（例：配饰设的张嘴形态键）。
7. **验证**：Play 里用 Gesture Manager 设 `EM_EMOTE_PATTERN` 和 `GestureRight/Left`，读 Body 形态键；递归构建后的菜单查标签；拍脸部特写给用户看。

---

## #5 常见故障修复

### 5.1 材质变洋红（Magenta）

- **原因**：Renderer 的材质槽为 `null`（或 shader 丢失）。空材质 = 洋红。
- **诊断**：遍历 renderer，统计 `sharedMaterials` 里的 null 数量；同时统计 `sharedMaterial.shader == null` 的数量。
- **修复**：找到对应的**源 prefab**（按名字搜 `Assets` 下的 `.prefab`），用**相对路径**把材质复制回场景对象：
  ```csharp
  var src = prefab.transform.Find(relPath);   // relPath 不要以 '/' 开头！
  for (int i = 0; i < smr.sharedMaterials.Length; i++)
      smr.sharedMaterials[i] = srcSmr.sharedMaterials[i];
  ```
- **大坑**：`Transform.Find(path)` **带前导 `/` 会从场景根开始找**，导致全部 miss。把 `/` 去掉。
- 删部件时如果把某整块 mesh 删了而它的材质没跟着处理，也可能留下 null 槽。
- 注意有些缺失是"**本来就有的、用户选择不管**"的（如特效 Spark），改之前先问。

### 5.2 「脚从鞋子里露出来」/ 鞋子位置不对

- SkinnedMeshRenderer **不跟随自身 Transform**（顶点由骨骼驱动），所以"移动鞋子"必须**移动它绑定的骨骼**。
- 步骤：
  1. 先量数据：`BakeMesh` 拿 Avatar 本体脚部（`Body_base` 里 y 较小的顶点）与鞋子网格的世界包围盒，比较 y/z/x 范围，判断是"鞋太低/太高/太靠后"还是"脚太长"。
  2. 找出鞋子 mesh 的**权重骨骼**（遍历 `boneWeights` 统计每个骨骼的总权重）。常见：`Foot.L/R`、`Toe.L/R`、`LowerLeg.L/R`，可能还有 `Dc_Shoelace*` 之类。
  3. 平移这些骨骼。**必须两趟**：
     ```csharp
     // 第一趟：读出全部原始世界坐标
     // 第二趟：统一赋值为 原始 + 偏移
     ```
     若在一趟里边遍历边 `position += offset`，子骨骼会继承父骨骼已加的偏移，**偏移会累积**（下层骨骼被推得更远），把 mesh 拉变形。
  4. 改完进 Play / 用 MA 预览截图确认。
- 注意：`LowerLeg` 通常也驱动袜子/裤袜，移动它会让袜子跟着动，必要时把袜子骨骼排除或接受轻微拉伸。

### 5.3 用 MA ShapeChanger 做「形态键联动」

需求例："启用高跟鞋套装时，把脚部高度形态键拉到 100"。

- 组件：`nadena.dev.modular_avatar.core.ModularAvatarShapeChanger`
- 配置：`Shapes` 加一项 `ChangedShape`：
  - `Object`：目标 renderer 的 GameObject（用 `AvatarObjectReference.Set(go)` 赋值，会解析成 `referencePath`）
  - `ShapeName`：形态键名（如 `Foot_HighHeel`；先用 `sharedMesh.GetBlendShapeName(i)` 列出确认）
  - `ChangeType`：`ShapeChangeType.Set`
  - `Value`：`100f`
  - `Threshold`：`1f`
- 它继承 `ReactiveComponent`，**只在自身 GameObject 处于激活状态时生效** —— 正好满足"启用这套衣服时才生效"。
- **编辑器里 renderer 的原始 blendshape 数值不会变**（`GetBlendShapeWeight` 仍是 0），因为它是 NDMF 构建/预览时组件。要确认效果就看 **MA 预览（Scene View）** 或实际构建，别以为没生效。
- 找不到组件时先确认 MA 版本；用 `unity_reflect search "ShapeChanger"` 确认类型存在。
- **不要用 Object Toggle 去改形态键。** 高跟鞋/赤脚（如 `Foot_HighHeel`）挂在对应衣服物体上的 ShapeChanger：校服启用 → Set 0；泳装可能仍是 40。每套衣服单独一条，互不影响。

### 5.4 找形态键 / 找参数

- 列形态键：`for (int i=0;i<mesh.blendShapeCount;i++) Debug.Log(i + ":" + mesh.GetBlendShapeName(i));`
- 按名字搜形态键（如 `Foot_HighHeel`、`Highheels_OFF`）能快速定位"脚部高度"这类需求。
- 参数：读 `VRCExpressionParameters` 资产（`.asset`）的 `parameters` 列表，`valueType: 0=Int / 1=Float / 2=Bool`，`networkSynced: 1` 为同步。

### 5.5 不要自己跑 NDMF 手动烘焙

- `nadena.dev.ndmf.AvatarProcessor.ProcessAvatar(go)` 对**含 prefab 实例**的 Avatar 会抛
  `Exception: Can't process an avatar that contains prefab instances/assets`
  （源码：`Packages/nadena.dev.ndmf/Editor/API/BuildContext.cs`，构造函数里 `PrefabUtility.IsPartOfAnyPrefab` 检查）。正式上传时 VRChat SDK 会先解包，所以上传不受影响。
- 想绕过（克隆 + `PrefabUtility.UnpackPrefabInstance` 解包后再烘焙）：**会把 Unity 主线程卡死好几分钟**，期间所有 MCP 调用全部超时，甚至需要重启 Unity，并丢掉未保存改动。**不要做。**
- 验证构建结果请用**真实上传**看 VRChat SDK 的报告，或让用户上传后看参数条。
- **菜单版的手动烘焙可以用**：`Tools/NDM Framework/Manual bake avatar`，2026-11 实测过，NDMF 会自己处理 prefab 实例。
  - 先保存场景，一次只烘一套，烘完马上截图。
  - 下一次烘焙会删掉上一个克隆体生成的材质，克隆体会变成洋红。截完要删掉克隆体。
  - 大型 Avatar 第一次用时，先确认不会卡死。

### 5.6 进 Play / 上传中止：插件 shader 编译失败被缓存

症状：`Preprocess Callback Failed / BuildFrameworkOptimizeHook`，控制台有 `<插件>: missing or invalid shader ...`（实例：BodyPen）。

- **原因**：Unity 内存紧张时编译这些 shader 失败（"out of memory during compilation"），失败结果被缓存，之后一直报错，重启 Unity 也不好。
- **修法**（不要改插件的 shader 代码）：
  1. 先对报错的 `.shader` 做 `AssetDatabase.ImportAsset(path, ForceUpdate)`，用 `ShaderUtil.ShaderHasError` 检查。
  2. 还不行：失败记录在 `Library/ShaderCache.db` 的 `shadererrors` 表里，编译结果在 `Library/ShaderCache/shader/<Shader名><guid前4位>/`。把这些文件夹**挪出** Library（不要删，不要进回收站），再 `ShaderUtil.ClearCachedData`、`ImportAsset(ForceUpdate)`、对每个 pass 调 `ShaderUtil.CompilePass`。
- 同时可能弹出 **「Modular Avatar Update Required」** 窗口（prefab 上的 MA 版本标签比工程里的新），它不是真正原因。它和报错对话框都会挡住主线程，用 PowerShell `PostMessage` 关掉（见 #1.6）。

---

## 常用 UnityMCP 操作模式

### 定位 Avatar 与组件
- `find_gameobjects(search_term="Avatar", search_method="by_name")` → 拿 instanceID。
- 读组件：`read_mcp_resource server="Unity-MCP" uri="mcpforunity://scene/gameobject/{id}/components"`。
- 列层级：`manage_scene get_hierarchy`（带 `page_size` / `cursor` 分页，默认 50；大的用 `target` + `max_depth`）。

### 实例化 prefab 到 Avatar 下
用 `execute_code` 的 C# 代码（codedom 编译器，限制见「陷阱与经验」）：
```csharp
var avatar = GameObject.Find("AvatarName");
var prefab = UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>("Assets/.../xxx.prefab");
var inst = (GameObject)UnityEngine.Object.Instantiate(prefab);
inst.name = prefab.name;
inst.transform.SetParent(avatar.transform, true);
inst.transform.localPosition = Vector3.zero;
inst.transform.localRotation = Quaternion.identity;
inst.transform.localScale = Vector3.one;
UnityEditor.EditorUtility.SetDirty(inst);
```

### 删除场景对象（连带骨骼）
用 C# 逐项 `DestroyImmediate`。删除前先列出要删对象的父子结构确认范围。参考 0.3 的删除范围。

### 截图
- `manage_camera action="screenshot" view_target="Avatar名"`（近景可加 `view_position`）+ `view_position`/`view_target` 数组。注意：`view_target` 传名称，`view_position` 传 `[x,y,z]`。
- 截图保存到 `Assets/Screenshots/`，然后作为图片读取确认。
- **`capture_source="scene_view"` 不支持 `view_position`/`view_rotation`**（会报错）。要指定机位就**临时建一个 Camera**（`execute_code` 里 `new GameObject` + `AddComponent<Camera>()`），截完删掉；记得**保存场景前删掉临时相机**。
- 更高效的做法：在 `execute_code` 里用 RenderTexture 同步渲染多张图（一次调用出多张，省往返）：
  ```csharp
  var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32);
  cam.targetTexture = rt; cam.Render();
  RenderTexture.active = rt;
  var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
  tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply();
  RenderTexture.active = null; cam.targetTexture = null;
  System.IO.File.WriteAllBytes(path, tex.EncodeToPNG());
  UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex);
  ```
  用绝对路径（避免 CJK 路径问题），并且**不要忘了销毁 rt/tex 和临时相机**。

### 刷新 & 编译
- `refresh_unity(mode="force" | "if_dirty", wait_for_ready=true)`。导入包后必须 refresh。
- `read_console` 检查 error/warning，尤其 MA / NDMF 相关报错。

### 场景保存
- `manage_scene save` / `EditorSceneManager.SaveScene(scene, path)`；保存后确认 `dirty=False`。
- **保存前清理临时对象**（临时相机、测试克隆等）。

---

## 陷阱与经验

### execute_code / C# 相关
- **codedom 编译器限制**：`execute_code` 默认用 codedom（C# 6）。
  - 不支持本地函数（`void Dump(...)`）、嵌套 `void`、`return` 之后再写函数。报 `Keyword void cannot be used in this context` 就是这个。
  - lambda、`System.Func`/`System.Action` 变量（包括先声明为 null 再赋值的递归写法）、`List.RemoveAll(c => ...)`、泛型 `Resolve<T>()`、命名参数 `blinkEnabled: false` 在 2026-11 实测可用。
  - 报错时退回笨办法：一层层 `foreach` 循环，或把递归改成手动栈。
- **`execute_code` 返回 `success:false` 且没有消息**：多半是运行时异常。前面的语句可能已经执行了，先读一下状态再决定要不要重跑；分段写、或加 try/catch 把异常文字返回。
- 同一段代码要反复跑时（例：Play 里逐步切手势），用 `execute_code action=get_history` 查到编号，再 `action=replay index=N`，省得每次重发。
- **`Object` 歧义**：codedom 下 `Object.DestroyImmediate` 会报 `'Object' is an ambiguous reference between 'object' and 'UnityEngine.Object'`，**必须写 `UnityEngine.Object.DestroyImmediate`**。
- **组件类型名要准**：
  - PhysBone 是 `VRC.SDK3.Dynamics.PhysBone.Components.VRCPhysBone`（**不是** `VRC.Dynamics.VRCPhysBone`）
  - Collider 是 `VRC.SDK3.Dynamics.PhysBone.Components.VRCPhysBoneCollider`
  - Contact 是 `VRC.Dynamics.ContactReceiver` / `VRC.SDK3.Dynamics.Contact.Components.VRCContactReceiver`
  - 不确定时用 `unity_reflect search "<关键词>" scope=all` 查全名。
- **反射遍历时读 `.name` 可能抛异常**（未赋值的 `UnityEngine.Object` 字段），把 `.name` 放进 try/catch 或先判空。

### 路径与工具
- **CJK 路径**：工具的工作目录不一定是 Unity 项目。Unity 项目里的文件一律用**绝对路径**（`<工程绝对路径>/Assets/...`），或改用 Unity-MCP。PowerShell 里带中文、`&` 的路径用 `-LiteralPath`。
- 需要跨文件搜文本时用 Grep 工具；控制台输出中文乱码时先 `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8`，或把结果写进 UTF-8 文件再读。
- 在 `execute_code` 里写文件用绝对路径的 `System.IO.File.WriteAllText`，输出很长时写到临时目录再用 Read 看。
- **`AssetDatabase.FindAssets` 全项目扫描输出过大**会被截断到临时文件；改用 `cmd /c findstr` 或分段搜索。
- 宽泛的递归目录列表会**淹没上下文**，尽量精确列。

### 场景 / 资产
- **场景里存的是 prefab 实例**，所以按脚本 GUID 数场景 YAML 数不出真实组件数量（PhysBone 在 prefab 资产里）。要准数就用 `execute_code` 在编辑器里数。
- **不要在场景未保存时做重操作**：Unity 卡死/崩溃会丢改动。重操作前先保存。
- **MA / NDMF 的报错与警告**：`Proxy object was destroyed improperly! Resetting pipeline...`（`ProxyObjectController.cs`）是场景变化时的**正常噪音**，可忽略。
- 导入包/移动资产后 `AssetDatabase.MoveAsset` 返回空字符串表示成功。
- **删部件后复查性能计数**（PhysBone / 参数 / Collider），用户删东西往往就是为了过限制。

### 判断类
- **删除移动物理骨后**，注意保留无关的物理骨（如尾巴、翅膀、头发自带的发丝物理骨），不要误删。
- **帽子半透明材质**在正面截图可能显得"穿模"，用侧面/斜视角截图判断真实贴合。
- **多套衣服叠加会互相干扰判断**，排查单件问题时先只开那一件。
- **截图看不出问题 ≠ 没问题**：用户看到的可能是 MA 预览（Scene View）或游戏内效果。用 `capture_source="scene_view"` 复现 MA 预览；仍无法复现就**请用户说明具体现象**（是位置偏、大小不对、还是露出来），并给出选项让用户选。
- **`AssetDatabase.LoadAssetAtPath`** 读取 prefab 是只读引用，实例化后改的是场景对象，不会改资产——安全。

---

## #6 AFK / Action / MergeAnimator

### 6.1 两套全身 Action 会打成 T-pose

VRChat AFK 只吃 `AFK` 参数。若 Avatar 上 **Plum_Action（或任意自制 Action）** 已经有 Intro→Loop→Outro，又用 `ModularAvatarMergeAnimator` 把 **整份** 第三方 `xxx_Base_Action.controller` 合进 Action（`layerType=4`），两边会同时播两套 Humanoid，常见结果是 **T-pose**。

诊断：
1. `VRCAvatarDescriptor` 的 Action 控制器路径。
2. Avatar 下所有 `ModularAvatarMergeAnimator`：`layerType` 4=Action、5=FX；看 `animator` 资产路径。
3. 第三方 AFK 包（如 kuromaru9/midaris `AFK_Crystal`）的 `AFK_in/loop/out` 若是 100+ 条肌肉曲线，就是全身片，不是特效。

修复（只做用户同意的那步）：
- **身体走原版 Action AFK**；水晶/特效只留 **FX 合并**（`layerType=5`）。
- 关掉水晶物体上那条 Action 的 MergeAnimator，不要删网格。
- AFK 子状态机可能不在 layer0 根上（如 `AFK_Plum` 子 SM：Intro 4.8s → Loop 70s 循环 → Outro）。`Prepare AFK` 的 destination 可能是子 SM 里的 `AFK_Intro`。

### 6.2 Gesture Manager 测 AFK

Play 里点 AFK 才能看到水晶显隐。场景里 `AFK_Crystal` 默认 active 不代表游戏里一直显示——显隐由 FX 片驱动。截到 T-pose 先查 6.1，再查 MotionSetup 是否也在合 Action。

用代码驱动 Gesture Manager（Play 中）：

- 先 `Selection.activeGameObject = GestureManager`，下一次调用时它的 `Module` 字段（反射取，NonPublic|Public|Instance）才有值，第一次常是 null，重试即可。
- 取 `Module.Params[name]`（Vrc3Param，`Params` 字段可能在父类上，要沿 BaseType 找），反射调用三参数的 `Set(ModuleVrc3, int|bool|float, object)`，第三个传 null。
- 设完要**下一次调用**再读结果（中间要过帧）；AFK 这类有时长的要等真实时间（AFK Intro 约 5 秒）。
- **读值别看 `Animator.GetInteger`**：GM 用自己的 PlayableGraph，Animator 上的参数一直是 0；有的 Int 参数在 playable 里其实是 Float。看 Vrc3Param 的 `_value`，或者直接看结果（物体开关、形态键）。
- **测不出效果时先查这两样**：
  - Unity 主窗口是否最小化。最小化时 Play 里动画和 PhysBone 都不跑（`IsIconic` 查，`ShowWindow(h, 4)` 还原）。
  - 有没有别的组件抢了 Avatar 的 Animator（例：VMD 舞台开着 autoPlay，进 Play 就把 Animator 接管，GM 驱动不了）。看 Avatar 的 `Animator.enabled` 和 `playableGraph.IsValid()`。

### 6.3 GoGo Loco（VRCFury）和 Avatar 自带 AFK 共存

GoGo 的 FullController 会合 Base、Action、Sitting、TPose、Gesture 五份控制器。它的 Action 带一层 `Action&AFK`，会和 Avatar 自己的 Action AFK 抢身体（同 6.1）。它的 Gesture 排在 MA 合进来的手势层后面，会盖掉动态手势这类插件。

- **先问用户**：保留 Avatar 自己的 AFK 和表情动作，还是用 GoGo 全套。
- **要保留 Avatar 的 AFK 时**：复制 `GoLocoActionWD.controller` 到 `Assets/插件/GoGo/<Avatar>适配/`，删掉 `Action&AFK` 层。Parameters Regulator 和 Timer Regulator 要留着，它们负责同步 GoGo 的设置。再把 FullController 的 Action 指向这个副本。有动态手势时，同时删掉 Gesture 条目。
- **改 VRCFury 组件要先解包**：在预制件实例上用 SerializedObject 改 `content.controllers`（SerializeReference）不会留下覆盖，保存场景就会被还原。要先在场景里 `UnpackPrefabInstance(Completely)`，再用反射改 GuidWrapper 的 `objRef`、`guid`、`fileID`、`id` 四个字段。
- **检查结果**：NDMF 手动烘焙不会跑 VRCFury。要用 `Tools/VRCFury/Build an Editor Test Copy` 生成测试副本来看各层的结果。
- **VRCFury 的模态对话框**（例如 Write Defaults 混用提示）会挡住主线程，所有 MCP 调用都会超时。处理办法：
  1. 用管理员 PowerShell 找 Unity 进程里类名 `#32770`、标题 `VRCFury` 的窗口；
  2. 用 `WM_GETTEXT` 读正文，不能用 GetWindowText，跨进程拿不到文字；
  3. 对按钮 `PostMessage(BM_CLICK=0x00F5)`。
  
  不要擅自点 Auto-Fix（它会往 Avatar 根上加组件），先点 Skip，再问用户。

---

## #7 MotionSetup / 面捕 / 跳舞

### 7.1 跳舞会面瘫

`MotionSetup` 的 `SetAnimations` 若只给 Action 填了身体片、FaceFX 空轨，或 F7–F24 被写成 **空的 Animation 追踪**，脸上的跟踪会卡住（面瘫）。

规则：
- 表情槽只用实际有的（常见 F1–F6）；多出来的 Face 槽用**有曲线的占位 clip** 垫上，不要留空追踪。
- 改完 Action 身体片后，检查对应 `Face_M*` 是否还在、是否被清空。
- Vmd2Anim：给目标骨骼填 morph 映射（如 `单人舞蹈_DIVA骨骼`）再生成 Avatar 用的 clip；**DIVA 骨骼片不能硬套到不匹配的 Avatar 骨架上**——用户跳不了就还原，不要坚持「填进总动作」。

### 7.2 舞蹈 vs AFK

MotionSetup 往 Action 合舞、AFK 包也合 Action，会互相抢。用户要「某个舞当总动作」时：接到 MotionSetup 的 Action 槽 + 对应 Face + 音频；Any State → 该槽的条件保持 `IsPlay && IsMode=n`。

---

## #8 材质 / 特效外观（用户明确要求时）

颜色不对时按这个顺序查，不要只改 `_Color`：

1. **主贴图**（`_MainTex` / `_BaseMap`）：彩色/金色 albedo 会盖掉 `_Color`。要「原来的蓝」就清空主贴图或换回原 albedo。
2. **MatCap**：`Skin_Matcap*` 一类球体预览是金的，BlendMode **3=Multiply** 会把暗部乘成黑金。换回原 `matcap.png`，或改成 Add（1），或关掉第二 MatCap。
3. **法线**：棘刺/高对比 `*_n` + `_BumpScale=1` 会看起来棱角极多。换回网格配套法线并降低 `_BumpScale`（约 0.2）更平滑。法线解决不了的「尖」是网格本身。
4. **反射/最低光**：`_Smoothness≈1` + 高 `_ReflectionColor` 会镜像地面变黑坑；抬 `_LightMinLimit`、略降 smoothness、减弱反射，暗部才能变成蓝白。
5. 改 `.mat` 后看 **正在显示的那个 Avatar**；Play 中可能是实例，停 Play 再看。

用户给了「参考材质」（如文件夹里另一份 `.mat`）时：对齐贴图槽，但**颜色以用户口头为准**（「用我的原颜色」「再蓝一点」），不要把参考材质的暖色/自发光一并拷过来。

**lilToon 调亮色（粉白这类浅色）**：`_MainTexHSVG` 的第 4 个值（gamma）大于 1 会变暗。要把深色贴图调成明亮的浅色：饱和度 0、gamma 小于 1、明度大于 1，再用 `_Color` 上色；原配色留下的阴影颜色也要一起改掉。

**用用户自己买的素材做效果时**（例：发尾发光遮罩、渐变贴图），先看作者的设定说明，照作者给的参数配，材质照样复制一份再改。

---

## #9 拍立绘 / 做海报（摆姿势、正脸、抠图）

详细代码和参数见 `references/photo-shoot.md`，抠图脚本在 `scripts/matte.py`、`scripts/clean_cut.py`。

**只要参考图（给画师或 AI 出图用）时**：进 Play 再截。编辑器里 MA BoneProxy 的配饰位置不对，TightsTailor 这类构建时生成的东西（裤袜）也不存在，截出来和游戏里不一样。截完退出 Play。

1. **烘焙克隆**：用菜单 `Tools/NDM Framework/Manual bake avatar`。要换衣服或去掉配饰拍，先在 `Instantiate` 出的副本上改（删掉旧衣服根节点，以及它的 Toggle 管的 PB 物体），再烘焙副本。不要烘焙完再在克隆里切衣服：ShapeChanger 不会生效。场景里同一时间只留一个克隆。
2. **摆姿势**：用 `HumanPoseHandler` 写入肌肉值，不要用 `SampleAnimation`（会重置根节点，蒙皮也会过期）。给克隆打开 `forceMatrixRecalculationPerRender` 和 `updateWhenOffscreen`。AvaPo 只有 6 个姿势，缺的姿势以 `棒立ち` 为底自己调肌肉值，每轮出小图看。
3. **脸正对镜头**（用户要求）：先量脸的朝向和镜头方向的夹角，再网格搜索 Neck Turn、Head Turn、Head Nod 的增量，压到 3° 以内。眼球肌肉设为 0。用头部特写确认。歪头可以留一点。
4. **渲染**：2400×3200、MSAA 8，纯黑底一次、纯白底一次。全身大约 FOV 26，距离拉到脚不被切掉（Salt 的数值见 `examples/salt.md`）。不用绿幕。
5. **抠图**：先跑 `matte.py` 做差值 alpha，再跑 `clean_cut.py`：玻璃提高 alpha、去色边、删碎点，**只描外轮廓**。不要用 PS 图层描边或外发光，会在洞里描白边，看起来像没抠干净。
6. **排版**：交给 **pen-character-poster** skill，风格、文字规则、pen 的坑和交付脚本都在那里。
7. **收尾**：删掉克隆、副本、临时相机，保存场景。成品放 `海报/`，旧版移到 `海报/旧版/`。汇报时说明姿势、脸的偏差角度，以及还没做的事。

---

## #10 本地素材库与素材记录

完整做法在 `references/asset-library.md`。

- **素材库**（用户电脑上的一个文件夹）：`大类\小类\每件一个文件夹`，每件放本体、`说明.txt`、预览图；根目录放 `_目录总览.txt` 和整理记录 csv。用户要「整理素材 / 建素材库」时，先问放哪、现在散在哪，列计划确认后再挪（只移动不删除）。
- **检查和生成目录**：`python -I scripts\library_catalog.py <素材库根目录> [--write <输出文件>]`，会列出缺本体、缺说明、缺预览图的；不改库里的文件。
- **素材记录 `asset-records/`**（在本 skill 文件夹里，只留本机、不进仓库）：记「用过的素材在库里哪、在哪个工程、用的哪个版本、缩放和开关、用户的选择、状态」。
  - 开工前先 grep 这里，查到就照用，省掉翻库和重新测量。
  - 每次导入、穿上、换掉、删掉素材后当场更新。
- 买新素材后的下载、归类流程，如果另有专门的 skill（例：素材收货、下载整理用的 skill），交给它；这里只管怎么组织和查。

---

## 工作流提醒

- 用任务列表跟踪进度，每完成一步更新一次。
- **大改之前先给计划**（列出要删什么、加什么、问用户拿不准的取舍），并把旧版（场景、菜单文件夹）复制到 `备份/` 留着回退。**批量做之前先出一个样张**给用户确认。
- 关键动作（删除、换装、加件、改菜单、改表情）后，进 Play 验证；看得见的效果附截图。
- 用户提出的意见和定下的做法，写进项目记忆；对所有 Avatar 都成立的，再更新 `references/conventions.md` 或本 skill，下次一开始就照着做。具体某个 Avatar 的数值放进项目记忆或 `references/examples/`，不要写进正文。
- 主流程循环：检查环境 → 检查 Avatar → 定位要改的对象 → 确认范围（问用户）→ 操作 → 验证（穿东西时做完 #1.5 对齐检查）→ 汇报。
- **汇报要带数字**（PhysBone 数 / 位宽 / 材质槽数等），用户更容易判断有没有改善。
- 改完记得**保存场景**，并告知用户"已保存 / 未保存"。
- 用到素材（导入、穿上、换掉、删掉）后，更新 `asset-records/` 对应那一行。

## 更新日志

各版本的改动见 `CHANGELOG.md`。
