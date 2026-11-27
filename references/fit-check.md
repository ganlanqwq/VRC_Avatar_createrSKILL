# 穿衣对齐检查（#1.5 的详细做法）

穿上任何衣服 / 帽子 / 鞋 / 配饰后，按顺序做完 A–E。全部达标才能跟用户说「穿好了」。

下面的代码都能直接放进 `execute_code`（codedom）。用之前把 `AvatarName`、衣服根和网格的路径换成实际名字。

---

## A. 只留要检查的那件

- 除了 `Body` / `Body_base` 和这一件，其他衣服全部 `SetActive(false)`。查内外层穿模时，再加开外层那件。
- 记下临时关掉了哪些，检查完要原样打开。

## B. 骨骼对齐（量数字，不靠看）

编辑器里，衣服还挂在**自己的骨架**上；MA Merge Armature 要到烘焙 / 上传时才合并。衣服骨骼和 Avatar 同名骨骼的位置差多少，合并后就偏多少。所以要先比这两套骨架。

```csharp
var avatar = GameObject.Find("AvatarName").transform;
var outfitArm = avatar.Find("衣服根/Armature");   // 衣服自己的骨架（MergeArmature 所在的那层）
var avArm = avatar.Find("Armature");
string[] keys = {"Hips","Spine","Chest","Neck","Head","Shoulder.L","UpperArm.L","LowerArm.L","Hand.L","UpperLeg.L","LowerLeg.L","Foot.L","Toe.L","Shoulder.R","UpperArm.R","Hand.R","UpperLeg.R","Foot.R"};
var sb = new System.Text.StringBuilder();
var all = outfitArm.GetComponentsInChildren<Transform>(true);
var avAll = avArm.GetComponentsInChildren<Transform>(true);
foreach (var k in keys) {
  Transform o = null, a = null;
  foreach (var t in all) if (t.name == k) { o = t; break; }
  foreach (var t in avAll) if (t.name == k) { a = t; break; }
  if (o == null || a == null) continue;
  float dmm = (o.position - a.position).magnitude * 1000f;
  float ang = Quaternion.Angle(o.rotation, a.rotation);
  float sc = o.lossyScale.x / a.lossyScale.x;
  sb.AppendLine(k + "  Δpos=" + dmm.ToString("F1") + "mm  Δrot=" + ang.ToString("F1") + "°  scale比=" + sc.ToString("F3"));
}
return sb.ToString();
```

- 骨骼名要按 MA 的前缀 / 后缀规则对上，比如 `Chiffon_Hips` 对 `Hips`。名字对不上的，自己补映射再比。
- **达标**：主要骨骼 Δpos ≤ 2 mm，Δrot ≤ 1°，scale 比 0.99–1.01。
- **不达标时**：
  - 先调整衣服根的缩放（见下面「给别的素体做的衣服」）；
  - 只有确认是网格本身没贴合（C 步有穿模）时，才按 #5.2 的「两趟平移」移动那几根骨骼，或用「Reset position to base avatar」；
  - 改完重新跑一遍 B 和 C。

### 给别的素体做的衣服：只整体缩放，不逐根挪骨骼

- **先量素体比例**：Avatar 的 Hips 世界高度 ÷ 衣服骨架的 Hips 世界高度。再抽查 Head、Hand、Foot，比值一致就说明只是整体大小不同。各素体之间的实测比例见 `examples/salt.md`。
- **做法**：衣服根节点的缩放乘以这个比值，其它骨骼都不动。
  - 注意 prefab 根节点可能**已经**缩放过（例：FBX 是另一个素体的尺寸，prefab 根节点先缩了一次），要在现有值上再乘，不能直接覆盖。漏了这一步时骨骼会偏几厘米，上衣陷进身体。
- **不要把骨骼逐根挪或转到 Avatar 骨骼上**。MA 合并后，衣服骨骼会挂在同名 Avatar 骨骼下面跟着动，骨点偏几毫米不影响动作；反过来挪骨骼会把网格拉变形。
  - 实测：为了对齐膝盖骨点 9 mm 去转骨骼，丝袜的穿模从 2.8% 涨到 16%。
- **这类衣服的 B 步怎么判**：
  - Δpos 除了已知有差别的骨点（例：膝盖）应 ≈ 0；
  - 缩放比就是素体比例，这是有意的，不算不达标；
  - 最终以 C 步和截图为准。
- **同名但不是身体的骨骼不要对齐**：`Ear_*`、`LeftEye`/`RightEye`、`Tail`、`Zipper_Pull`。
- **头饰只有 Head 一根骨骼时**：把 Head 移到 Avatar Head 的世界位置，大小乘以同样的素体比例，朝向不动。
- **鞋袜要求脚部形态键时**（例：标着 `Use_Foot_HighHeel`）：用 ShapeChanger 设到鞋子需要的值，以 C 步的穿模和鞋底高度为准；prefab 默认值不一定适合你的 Avatar（实例见 `examples/salt.md`）。
- **不隐藏身体**（默认约定，见 `conventions.md` §1）：不用 `*_OFF` 形态键或 ShapeChanger 的 `Delete` 去缩小、删除身体，厂商 prefab 自带的也去掉；内衣按约定处理。
  - 身体因此穿出衣服时，先试衣服自带的 `Fit_*`/`Loose_*` 形态键，不够再问用户要不要局部放大衣服，不要退回去隐藏。
  - 实测：去掉隐藏以后，靴子会露脚趾（靴子的 `Loose_Feet` 基本无效），原来的内裤会穿出衣服自带的内裤和连裤袜（连裤袜的 `Loose_Hips` 无效）；宽松的衣服没问题。
  - **靴子包不住脚时，给靴子网格加一个放大形态键**（实测：穿出顶点从 1556 降到 3，截图上皮肤像素为 0）：
    1. 原因先量清楚（例：一双靴子整体低了约 1 cm（鞋底在地面下 0.9–1.7 cm），鞋头顶面比脚趾顶低 1.1–1.5 cm，宽度够）。靴子只绑 Foot/LowerLeg、没有 Toe 骨时，缩放骨骼只会让整只靴子变大，不要用。
    2. 在前脚掌按 3 mm 网格比较「脚的最高点」和「靴子最高点」。靴子最高点取 5×5 邻格的最大值，因为网格比靴子顶点密，单格可能只有鞋底。需要抬高的量 = 脚顶 + 7 mm − 靴顶，上限 24 mm，从脚背（z≥−3 cm）开始算。先膨胀两次再模糊五次，结果不小于原值。
    3. 每个靴子顶点只往上抬：抬高量 × smoothstep((y − 鞋底面) ÷ (该列靴顶 − 鞋底面))。鞋底不动，外层和内衬按高度一起抬，不会交叉。
    4. 剩下的零星穿出点，把附近 1.5 cm 内的靴子顶点沿皮肤法线推出去：穿出深度 + 3.5 mm，平滑衰减，做 2–3 轮。
    5. 同一位置被 UV 拆开的顶点，取同一个偏移。世界空间偏移乘「Σ权重 × bone.localToWorld × bindpose」的逆矩阵，换回网格空间。
    6. `Instantiate` 原网格，加一个 `Toe_Room` 形态键，存到 `衣服/<作者>/<商品>/_<Avatar>修改/`，场景里换成这个网格并设 100。以后要重算，就在这个资产上 `ClearBlendShapes`，从原网格拷回原有形态键，再加新的 `Toe_Room`，这样 GUID 不变。
    - 失败过的做法：按最近顶点逐个推（会把脚背内衬推到鞋底，或把鞋底沿边推到脚趾上），以及反复迭代（会越推越远，最大推到 35 mm）。

### 只有一根头骨骼的头饰（帽子、贝雷帽、发卡、光环）

- 这类 prefab 的骨架常常只有 `Armature/Head`。MA 的 Setup Outfit 会失败，还可能弹出模态报错窗口（见 #1.6）。
- 改成手动加 Merge Armature：放在 `Armature/Head` 上，目标设为 Avatar 的 `Armature/Hips/Spine/Chest/Neck/Head`。
- 给别的模型做的头饰，Head 骨骼的高度不一样（例：按 Chiffon 的头做的贝雷帽戴到 Salt 上偏低）。处理方法：
  1. 把头饰的 Head 骨骼移到 Avatar Head 的世界位置，旋转也对齐；
  2. 调根节点缩放，让 Head 的 lossyScale 和 Avatar 的 Head 一致；
  3. 再看 D 步的侧面图和顶视图，确认帽子贴着头发，没有悬空或陷进去。
- 用 Bone Proxy 挂的小物件（比如挂在耳根的鱼），也要用 D 步的截图确认位置，不要只看数值。

## C. 穿模和间隙（几何检测）

对衣服的每个顶点，找身体上最近的点，沿身体法线算有正负的距离：小于 0 就是陷进身体里了。

```csharp
var root = GameObject.Find("AvatarName").transform;
var body = root.Find("Body_base").GetComponent<SkinnedMeshRenderer>();
var cl = root.Find("衣服根/网格名").GetComponent<SkinnedMeshRenderer>();
var bm = new Mesh(); body.BakeMesh(bm, true); var bv = bm.vertices; var bn = bm.normals;
var pw = new Vector3[bv.Length]; var nw = new Vector3[bv.Length];
for (int i = 0; i < bv.Length; i++) { pw[i] = body.transform.TransformPoint(bv[i]); nw[i] = body.transform.TransformDirection(bn[i]).normalized; }
var cm = new Mesh(); cl.BakeMesh(cm, true); var cv = cm.vertices; var cw = new Vector3[cv.Length];
Vector3 lo = Vector3.one * 1e9f, hi = -lo;
for (int i = 0; i < cv.Length; i++) { cw[i] = cl.transform.TransformPoint(cv[i]); lo = Vector3.Min(lo, cw[i]); hi = Vector3.Max(hi, cw[i]); }
var cand = new System.Collections.Generic.List<int>();
for (int i = 0; i < pw.Length; i++) { var p = pw[i]; if (p.x > lo.x-0.03f && p.y > lo.y-0.03f && p.z > lo.z-0.03f && p.x < hi.x+0.03f && p.y < hi.y+0.03f && p.z < hi.z+0.03f) cand.Add(i); }
var gaps = new System.Collections.Generic.List<float>(); int inside = 0; float minY = 1e9f;
for (int i = 0; i < cw.Length; i++) {
  minY = Mathf.Min(minY, cw[i].y);
  int best = -1; float bd = 9f;
  foreach (var j in cand) { float d = (pw[j] - cw[i]).sqrMagnitude; if (d < bd) { bd = d; best = j; } }
  if (best < 0 || Mathf.Sqrt(bd) > 0.02f) continue;          // 离身体 2 cm 以外的（裙摆、蝴蝶结）不算
  float s = Vector3.Dot(cw[i] - pw[best], nw[best]);
  if (s < 0.0002f) inside++; gaps.Add(s);
}
gaps.Sort();
if (gaps.Count == 0) return "附近没有身体顶点";
return "贴身顶点=" + gaps.Count + " 穿模=" + inside + " (" + (100f*inside/gaps.Count).ToString("F1") + "%)"
  + " 间隙 p10/50/90 mm=" + (gaps[gaps.Count/10]*1000).ToString("F1") + "/" + (gaps[gaps.Count/2]*1000).ToString("F1") + "/" + (gaps[gaps.Count*9/10]*1000).ToString("F1")
  + " 最低点y=" + minY.ToString("F3");
```

- 编辑器里衣服还在自己的骨架上。B 不达标时，C 的结果没有意义，先修 B。
- **达标**：
  - 穿模顶点 < 1%，而且不在看得见的地方；
  - 贴身衣物（内衣、紧身衣、袜子）的间隙中位数在 0.5–5 mm；
  - 鞋子最低点 y ≈ 0（±5 mm）。
- **内层穿出外层**（比如文胸蝴蝶结从卫衣里穿出来）：把外层当作「body」再跑一次。这时要看的是**间隙 > 0** 的顶点（内层在外层外面）。
- **常见原因和修法**（改资产前先问用户）：
  - **Avatar 身体开了衣服没有的形态键**（体型调整键，例如缩胸、收胯；先列出身体网格上所有非 0 的键，实例见 `examples/salt.md`）：
    - 把身体的这几个形态键转到衣服网格上，另存成新的 `.asset`，不改原 FBX；
    - 再加 MA BlendshapeSync 和身体同步。
  - **衣服有自己的体型形态键**（例如 `Bra_Breasts_small`）：逐个数值跑 C，选既不穿模、又不悬空的那个值。
  - **个别顶点贴得太近**：加一个偏移形态键，把它们推到 0.8 mm。
  - **内层露出外层**：照原 Avatar 的做法，在外层的 MA Object Toggle 里加上「穿外层时隐藏内层」。但按默认约定只隐藏内衣，身体绝不隐藏（`conventions.md` §1）。
  - **高跟鞋**：用 MA ShapeChanger 设 `Foot_HighHeel`（见 #5.3）。数值以鞋子为准，再看最低点 y 和侧面图。
- **改了形态键后**：截图可能还是旧的蒙皮，要用 `BakeMesh` 的数字为准，或者等预览刷新后再截图。
  - 实测（2026-11-20）：代码里改完 `SetBlendShapeWeight` 马上 `cam.Render()`，拍出来是旧形状；放到下一次调用再拍也一样，前后两组图逐像素相同。只有刚打开的物体，第一次渲染时会重新蒙皮。
  - 所以截图前要把整个克隆体 `SetActive(false)` 再 `SetActive(true)`，强制重新蒙皮。做前后对比时，每次改完形态键都要这样关开一次。`BakeMesh` 算出来的数字不受影响。

## D. 截图检查

- **最快的做法**：进 Play，用 Gesture Manager 切到这套，跑 `add-outfit.md` 第 4 节的六格图脚本，一张图出正、右、背、左、脚、头。看到的就是游戏里的样子：骨架已合并、形态键已同步、构建时生成的东西都在。下面的手动烘焙只在 Play 不方便时用。
- **至少要截**：正面、背面、左侧、右侧，再加顶视图（头饰）或脚部特写（鞋）。容易出问题的地方要拉近：领口、肩、腋下、腰、大腿根、手腕、脚踝。
- **截哪个结果**：
  - 用 MA 预览（Scene View），或者用烘焙后的克隆体；
  - 不要只截编辑器里还没合并骨架的样子。
- **NDMF 手动烘焙**（菜单 `Tools/NDM Framework/Manual bake avatar`），2026-11 实测能用。用法：
  1. 先保存场景；
  2. 一次只烘一套；
  3. 烘完**马上**截图，因为下一次烘焙会删掉上一个克隆体生成的材质，克隆体会变成洋红；
  4. 截完删掉克隆体。
  - 连续手动烘焙会占越来越多内存。2026-11-20 一个会话里烘了十几次，Unity 涨到 5.3 GB，第十几次烘焙时在 NDMF 的 AssetSaver 里报 "System out of memory"，弹出 Fatal Error 后崩溃，MCP 调用全部超时。
    - 处理办法：尽量一次烘焙截完所有要截的东西，烘焙前先保存场景。
    - MCP 超时时，先列出 Unity 进程的窗口，看有没有 "Fatal Error!" 之类的模态窗口，再去 `%LOCALAPPDATA%\Unity\Editor\Editor.log` 末尾查原因。
- 不要用代码调 `AvatarProcessor.ProcessAvatar`，原因见 #5.5。
- **衣服用菜单切换时**（套装根节点在场景里关着，由换装菜单的 Object Toggle 打开），烘焙出的克隆是静态的，FX 动画不会跑。截图前要在克隆上手动设成游戏里的状态：
  1. 只打开要看的那套根节点。要按名字把所有「…套装」根节点都关掉，不要只关自己知道的几套：别的会话可能正在同一个 Unity 里加新衣服，而且开着。实测出过一次：别的会话新加的一套衣服开着，它的鞋和 `Foot_HighHeel` 混进了另一套的截图；
  2. 子物体的开关照原场景恢复；
  3. 按 FX 各层默认状态的动画片段，设好开关和形态键；
  4. 套用这套的 Object Toggle 和 ShapeChanger。生效条件是「所在物体开着，并且同一物体上的 MenuItem 默认开（没有 MenuItem 就算开）」；`m_inverted` 为真时条件取反；
     - 只是菜单项的物体（如 `<套装>/背带`、`<套装>/SchoolBag`）烘焙后在克隆里已经不存在了。这时要按原场景判断它开没开，并且把正在截的那套根节点当作开着。否则反转的 Toggle 会被误套用（实测截出过整件衣服消失、书包消失）；
  5. 内衣按这套换装项的 Toggle 设置（默认约定：内衣上装总是关；标了 `EditorOnly` 的东西烘焙后本来就不存在）。
  - 这样只烘一次，就能截完所有套装。可以在 y=0 放一块临时 Quad 当地板，看鞋子有没有陷进地面，截完删掉。
- **`Transform.Find("//衣服")` 找不到**：名字里带 `/` 的物体，要遍历子物体按 `name` 比对。
- **半透明材质**（帽子、纱）从正面看容易像穿模，要用侧面或斜 45° 再判断。

## E. 收尾和汇报

1. 把 A 步临时关掉的东西原样打开，删掉临时相机和克隆体，保存场景，确认 `dirty=False`。
2. 汇报时带上数字和截图：
   - 骨骼最大偏移（mm）；
   - 穿模顶点数和百分比，间隙中位数；
   - 鞋底高度；
   - 4–5 张角度截图。
3. 修不好的（比如需要改网格、需要用户判断松紧），要写清楚是哪个位置、偏了多少、你试过什么。不要写「应该没问题」。
4. 同一个 prefab 的多个颜色款共用同一个网格时，检查一款就够了。网格或款式不同（比如长短袖、不同帽子）的，每款都要检查。
