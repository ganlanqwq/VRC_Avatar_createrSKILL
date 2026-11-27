# 拍立绘 / 海报用图（#9 的详细做法）

用户要「给角色摆个动作」「拍张图做海报」「换个风格」时用。整条流水线：

烘焙临时克隆 → 套姿势（HumanPoseHandler）→ 让脸对准镜头 → 黑底 + 白底各渲染一次 → 差值抠图 → 清理 + 只描外轮廓 → 排版（pen / Photoshop）→ 删克隆、保存场景。

下面的 C# 都能直接放进 `execute_code`（codedom）。`AvatarName`、套装名、路径换成实际的，路径用绝对路径。具体某个 Avatar 的姿势参数、构图数值见 `examples/`。

---

## 1. 烘焙一个临时克隆（Avatar 本体不动）

- 用菜单 `Tools/NDM Framework/Manual bake avatar` 烘焙（见 SKILL #5.5）。烘焙结果叫 `<名字>(Clone)`。
- 每次烘焙都会删掉上一个克隆生成的材质，旧克隆会变洋红。所以场景里只留一个克隆：烘焙前先删掉旧克隆。
- **要换衣服拍（比如穿裙子）**：不要改 Avatar 本体，改一个临时副本：
  1. `Instantiate` 一份 Avatar，命名为 `<名字>_Shot`；
  2. 在副本上删掉当前那套衣服的根节点。它的 Object Toggle 还会显示一些别处的物体（例：衣服的 PhysBone 放在 `AvatarDynamics/PB/...` 下），这些也要一起删，否则会悬空显示；
  3. 把要穿的那套 `SetActive(true)`；
  4. 不需要的配饰（比如嘴里叼的鱼）也在副本上删掉；
  5. 把本体临时 `SetActive(false)`，`Selection.activeGameObject = 副本`，执行菜单烘焙，再把本体打开；
  6. 删掉副本，只留烘焙出的 `<名字>_Shot(Clone)`。
- 不要烘焙完再在克隆里切衣服：默认关闭的衣服，它的 ShapeChanger（删身体顶点、改形态键）不会烘进去，会露出穿模的身体。
- **Avatar 有「换装」单选菜单时**：各套衣服的根节点在编辑器里都是关的，由 `换装/<套装名>` 的 MenuItem（同一个 Int 参数）加 ObjectToggle 打开。烘焙时 MA 会按菜单默认值重新设置开关，所以只把想穿的那套 `SetActive(true)` 没用，还会被换回默认那套。要在副本上**把整个 `换装` 节点和不穿的套装一起删掉**，再打开要穿的那套。下面代码的 `kill` 里已经加了 `换装`。

```csharp
var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene);
var av = GameObject.Find("AvatarName");
var dup = UnityEngine.Object.Instantiate(av); dup.name = "AvatarName_Shot";
// 要删的：换装菜单节点、当前那套衣服、它的 Toggle 管到的别处物体、不要的配饰（例）
string[] kill = {"换装","当前套装","AvatarDynamics/PB/Costume/某根PB","嘴里叼的配饰"};
foreach (var k in kill) { var t = dup.transform.Find(k); if (t != null) UnityEngine.Object.DestroyImmediate(t.gameObject); }
dup.transform.Find("要穿的套装").gameObject.SetActive(true);
av.SetActive(false); Selection.activeGameObject = dup;
bool ok = EditorApplication.ExecuteMenuItem("Tools/NDM Framework/Manual bake avatar");
av.SetActive(true); UnityEngine.Object.DestroyImmediate(dup);
return "bake=" + ok;
```

## 2. 套姿势

- **不要用 `AnimationClip.SampleAnimation`**：它会把根节点重置到原点。编辑器里的 GPU 蒙皮还会过期，截出来的姿势不对（`BakeMesh` 的结果是对的，屏幕上看到的不对）。
- 用 `HumanPoseHandler` 把动画里的肌肉值直接写进骨骼。动画曲线名要转换：手指 `LeftHand.Thumb.1 Stretched` → `Left Thumb 1 Stretched`；`RootT.*` 写 `bodyPosition`，`RootQ.*` 写 `bodyRotation`。
- 套完以后，给克隆的所有 SkinnedMeshRenderer 打开 `forceMatrixRecalculationPerRender = true` 和 `updateWhenOffscreen = true`，不然渲染出来还是旧姿势。
- 把 Hips 挪回 `x=3, z=0`，离开本体，免得拍到两个人。
- 姿势来源：工程里现成的姿势动画包（例：AvaPo!）。没有合适的（例如害羞、按裙摆），就以一个直立姿势的肌肉值为底，自己改肌肉值，每改一轮渲染一张小图看效果。
  - 参考值：手臂自然下垂是 `Arm Down-Up ≈ -0.64`；直腿站立是 `Upper Leg Front-Back ≈ 0.6`，`Lower Leg Stretch = 1`。
- **手脚要放到指定位置时，不要手猜肌肉值，用坐标下降自动搜**。手猜的方向经常反，比如 `Arm Front-Back` 加大后手臂反而张开，`Upper Leg Twist` 正值让脚踝交叉。做法：
  1. 选一组肌肉作参数。手用 `Shoulder Front-Back / Shoulder Down-Up / Arm Down-Up / Arm Front-Back / Arm Twist / Forearm Stretch`；腿用 `Upper Leg Front-Back / In-Out / Twist / Lower Leg Stretch`。
  2. 代价函数：手是 `|手骨 − 目标|`；腿是 `|膝 − 膝目标| + |脚 − 脚目标|`。
  3. 步长按 0.2 → 0.1 → 0.05 → 0.025 依次缩小，每档对每个参数试 ±步长，变好就保留，重复 8–10 轮。
  4. 脚尖朝向单独扫 `Foot Twist In-Out`（−1..1），让「脚 → 脚趾」的水平方向对准想要的角度。
  5. 腿摆完以后，平移整个克隆，让支撑脚的骨骼回到套姿势前的高度（先记下来）。
  6. 最后再做 #3 的正脸求解。
  - 目标先确认够得着：矮的 Avatar 手臂伸直也够不到很低的位置，目标定得太低会一直搜不到。
- **膝盖不能挤在一起**（用户指出过）：两个膝盖的目标贴得太近时会互相穿进去。中心至少隔约 8 cm（按身高缩放）。验收时单独渲染一张膝盖特写（FOV 7）。
- **衣服有自带的默认形态时**（例：Merge Animator 默认开着某双鞋、某个项圈形态键）：烘焙后的克隆不跑 FX，要按那套的默认状态，在副本上删掉不要的部件，烘焙后再把形态键设好。
- 具体姿势的参数（机位、膝盖和手的目标坐标、肌肉值、表情）是按 Avatar 量出来的，实例见 `examples/salt.md`「拍图」。
- **尾巴等非 humanoid 骨骼**：`SetHumanPose` 不会动它们，可以直接 `Transform.Rotate`。尾巴末端的挂饰被腿挡住一半时，沿尾巴骨骼链每节绕世界 Z 轴转一点（5–9°，越往末端越大），把它摆出腿外。转太多（每节 12–16°）尾巴会几乎横着伸出去，很假。
- 侧面检查图里如果看到不认识的东西，先想想是不是背景里的 Avatar 本体（本体在原点，侧面机位正好对着它），不要当成克隆上的问题。

```csharp
var anim = clone.GetComponent<Animator>();
var muscleIndex = new System.Collections.Generic.Dictionary<string,int>(); for (int i = 0; i < HumanTrait.MuscleCount; i++) muscleIndex[HumanTrait.MuscleName[i]] = i;
clone.transform.position = new Vector3(3f, 0f, 0f); clone.transform.rotation = Quaternion.identity;
var handler = new HumanPoseHandler(anim.avatar, clone.transform);
var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/<姿势包>/<姿势>.anim");
var hp = new HumanPose(); handler.GetHumanPose(ref hp); Vector3 rt3 = hp.bodyPosition; Quaternion rq = hp.bodyRotation;
foreach (var b in AnimationUtility.GetCurveBindings(clip)) { float v = AnimationUtility.GetEditorCurve(clip, b).Evaluate(0f); string n = b.propertyName;
  if (n == "RootT.x") rt3.x = v; else if (n == "RootT.y") rt3.y = v; else if (n == "RootT.z") rt3.z = v; else if (n == "RootQ.x") rq.x = v; else if (n == "RootQ.y") rq.y = v; else if (n == "RootQ.z") rq.z = v; else if (n == "RootQ.w") rq.w = v;
  else { string m = n; if (n.StartsWith("LeftHand.") || n.StartsWith("RightHand.")) { var side = n.StartsWith("Left") ? "Left " : "Right "; m = side + n.Substring(n.IndexOf('.') + 1).Replace(".", " "); } if (muscleIndex.ContainsKey(m)) hp.muscles[muscleIndex[m]] = v; } }
hp.bodyPosition = rt3; hp.bodyRotation = rq; handler.SetHumanPose(ref hp); handler.Dispose();
var hips = anim.GetBoneTransform(HumanBodyBones.Hips); clone.transform.position += new Vector3(3f - hips.position.x, 0f, -hips.position.z);
foreach (var s in clone.GetComponentsInChildren<SkinnedMeshRenderer>(true)) { s.forceMatrixRecalculationPerRender = true; s.updateWhenOffscreen = true; }
```

## 3. 脸要正对镜头（用户要求，2026-11-19）

用户说过「脸应该正面面对摄像头」。现成姿势（比如回头比耶）的脸常常偏开 15–20°，大多是低头加转头。**不要只靠眼睛看，先量角度。**

1. **套姿势之前**（克隆还是默认姿势、朝 +Z），记下头骨骼的本地前向：`localFwd = Inverse(head.rotation) * Vector3.forward`。
2. 套完姿势，脸的朝向 `f = head.rotation * localFwd`；目标方向 `toCam = (camPos - head.position).normalized`；偏差是 `Vector3.Angle(f, toCam)`。
3. 网格搜索：在原值上加量，`Neck Turn` 和 `Head Turn` 加同一个值，范围 −1..1、步长 0.1；`Head Nod` 范围 −0.8..0.8。取角度最小的一组，目标 < 3°。
   - 实例：一个回头比耶的姿势原来偏 17.9°，Turn +0.2、Nod +0.3 后剩 1.4°。
4. `Head Tilt`（歪头）不改变朝向。可以留 0.2–0.3 显得可爱，但不要太大。
5. 四个眼球肌肉（`Left/Right Eye Down-Up`、`In-Out`）设为 0，让眼睛看正前方，也就是看镜头。
6. 渲染一张头部特写（FOV 7 左右，对准 Head）确认。刘海遮住一只眼，是发型本身的样子，要在汇报里说明，不要当成穿模。

表情：直接设克隆脸部网格（视位网格）的形态键。名字因模型而异，先列出来再挑（脸红、困扰眉、看向某处、小嘴这类），只改克隆，不改本体。
注意：带 ShapeChanger 的配饰（例：嘴里叼的东西会把嘴设成张开）会盖掉你设的嘴型，想换表情就先在副本上去掉它，再烘焙。

## 4. 渲染（黑底、白底各一次）

- 用临时相机加 `RenderTexture`。参数：2400×3200、`ARGB32`、`antiAliasing = 8`、`allowMSAA = true`。
- 背景用纯色：黑 `(0,0,0,0)` 一次，白 `(1,1,1,0)` 一次，其他什么都不改。
- 全身构图：FOV 26 左右，构图中心 `c = (head + hips) / 2` 再按身高微调高度，`dir` 带约 0.10 的仰角，距离拉到脚不被切掉为止（Salt 的数值见 `examples/salt.md`）。
- 渲染完检查：抠出来的 bbox 不能碰到画面边缘（`matte.py` 会打印 `touch edges`）。
- 不要用绿幕：浅色头发边缘会带绿边，玻璃（雪球、光环）也没法保留半透明。

## 5. 抠图和清理（脚本在 `scripts/`）

```powershell
python -I scripts\matte.py black.png white.png cutout.png        # alpha = 1 - mean(白 - 黑)，rgb = 黑 / alpha，裁掉空白再留 30px 边
python -I scripts\clean_cut.py cutout.png <输出目录> <前缀>       # 出 <前缀>_clean / _sticker_white / _sticker_pink，外加 check_clean.png
```

`clean_cut.py` 会做这些处理：

- 把半透明的玻璃块（光环、雪球）的 alpha 提高，看起来像实心玻璃，不再像没抠干净的鬼影；
- alpha 小于 0.02 的清零，大于 0.97 的设为 1；
- 去掉细边上残留的背景色（取附近不透明像素的颜色）；
- 删掉小于 30 像素的孤立碎点；
- **描边只描外轮廓**：腿缝、带子圈出来的洞保持透明，洞里不描白边。

**用户说过「抠得不干净」（2026-11-19）**，原因不在 alpha，而在后期：

- Photoshop 图层样式「描边 14px + 外发光」会在每个洞里描一圈白边（腿和背带之间、鞋和尾巴之间都出现了白条和粉块），外发光又像一圈没抠掉的背景。**不要用 PS 图层描边做贴纸边**，用 `clean_cut.py`。
- 用户说「不干净」时，先把成品放大看（腿缝、光环、手指、雪球），再动手。

**第二次「这里扣的有问题」（2026-11-19）**：腿缝里有一块深棕色，看着像抠图残留。黑底、白底两张原图里都有它，说明不是 alpha 的问题。它其实是往后勾的那条腿的乐福鞋：小腿被前腿挡住了，只露出半只鞋，像一块悬空的色块。

- **摆姿势时就要避免**：后勾的脚要么整只藏到前腿后面，要么连小腿一起露出来，不要只露半只鞋。
- **已经出图的补救**：在 cutout（matte 输出）上把那块去掉，再重跑 `clean_cut.py`、霓虹发光和所有海报。
  - 圈一个框，在框里按颜色挑出鞋的像素（棕色：色相 5–50°，饱和度 > 0.18，亮度 < 0.62），闭运算后把 alpha 清零。
  - 鞋周围 3px 的边缘像素按「附近干净颜色 ↔ 鞋色」反解出 alpha；再把鞋周围 6px 内 alpha < 0.2 的细丝清掉，否则会留一条淡线。
  - 新图用新文件名（如 `*_v2.png`）放到 .pen 旁边再换 url。导出后和旧海报逐像素比一下，确认只改了腿那一块再覆盖。
- 验收时除了腿缝，也看一眼**被挡住的肢体露出来的残块**：后脚、后手、被头发挡住的耳朵等。

## 6. 排版（交给 pen-character-poster skill）

立绘做好以后，排版、风格、海报文字、导出交付都按 **pen-character-poster** 这个 skill 来做（另一个 skill，不在本仓库里；没有它时照这里列的交接文件自己排版）。它包含：

- pen 的坑：Insert 不渲染要改用 Copy、阴影按方框算、图片缓存、图层顺序；
- 多种海报风格的配色、坐标和元素；
- 发光烘焙、一览图、差异检查、发布归档这几个脚本。

本文件只负责交给它的东西：

- `_clean` / `_sticker_white` / `_sticker_pink`；
- 半身版：`crop(0,0,w,1380)`；
- 霓虹版：用那边的 `glow_png.py`，输入粉描边贴纸。

## 7. 收尾

1. 删掉所有 `(Clone)`、`_Shot` 副本和 `__tmp` 相机；
2. 保存场景，确认 `dirty=False`，根节点里只剩原来的东西；
3. 成品放到项目里的 `海报/` 文件夹，旧版移进 `海报/旧版/`。用户说「把老的图片清理掉」时，把 `旧版/` 和 .pen 旁边已经不引用的旧图一起挪到工程外的备份文件夹（先查 pen 还引用哪些图片；不要送进回收站，见 SKILL.md 约束 1）；
4. 汇报：哪个姿势、脸的偏差角度、改了哪些肌肉值或表情，以及没做完的（比如还没拍的新姿势）。
