# 快速加衣服

最常见的活，目标是**少来回、一次做完**：查记录 → 选版本 → 一段脚本穿上并接菜单 → 一段脚本体检 → 一次 Play 拍六格图验收 → 汇报并更新记录。

实测情况（2026-11，全流程都跑过，测完已把场景还原）：

- 拿一套 Chiffon 版水手服，正式跑了「穿上并接换装菜单」：
  - 根缩放 0.8965 × 1.0513 = 0.9425；
  - 建出的菜单项：参数 Outfit = 11，同步、保存都开，默认关；
  - 开关内容：衣服开、内衣上装关；衣服平时关着。
- 体检、Play 切换、六格图都通过；体检标出的裙子 7.2%、袜子 6.7%，截图里都正常。
- 测试用的改动没有保存，而是从磁盘重新载入场景丢掉，场景文件哈希和测试前一致。要「试穿再还原」时也这么做：先确认场景已保存、没有别的未保存改动。

用之前只改最上面几行的参数。

---

## 0. 先查记录

- 先 grep `asset-records/`：这件（或同作者、同系列）以前用过没有？用的哪个版本、根缩放多少、哪些开关、用户选了什么颜色、踩过什么坑。查到就直接照用。
- **缩放先查 `asset-records/缩放比例.md`**：这个 Avatar 的 Hips 高，以及各种版本（例：某素体专用版、同素体版、FBX 尺寸不同的版本）放上来的倍率。选倍率 1.000 的版本最省事。脚本算出的倍率要和表里对得上；对不上说明选错了版本，或者 prefab 根节点被改过。量到新版本就补一行。
- 没记录的，去素材库的 `_目录总览.txt` 找本体和 `说明.txt`（#10）。

## 1. 选版本、导入（要问的一次问齐）

- **版本优先级**：这个 Avatar 专用版 > 同素体的版本（Hips 比值实测）> 用衣服适配工具（如 MochiFitter）。名字像的不一定是同一个模型，以实测为准（#0.4）。
- 按模型分包的，只导入要用的那一版和材质包。导入后 `refresh_unity`，放到 `Assets/衣服/<作者>/`。
- 动手前把要用户拍板的一次问齐：
  - 颜色：先给原厂款；
  - 要不要接进换装菜单；
  - 兽耳、尾巴删不删：体检后报告给用户。
- 只说「导入」时到这里就停，不穿（约束 13）。

## 2. 穿上并接进换装菜单（先预演）

`DRY_RUN = true` 时把衣服临时放上去，量完就删，场景不留改动，只出报告。看完报告再改成 `false` 正式跑。

正式跑会做这些事：
- 按 Hips 高度比，在 prefab 原有缩放上再乘；
- 去掉缩小或删除身体的 ShapeChanger 条目（默认约定）；
- 列出兽耳、尾巴、内衣候选；
- 在单选换装菜单里加一项：参数取已有的最大值 + 1，打开这套衣服，同时关掉 `ALWAYS_OFF` 里的东西（默认约定：内衣上装）；
- 把衣服根节点设成平时关闭。

```csharp
string AVATAR = "AvatarName";
string PREFAB = "Assets/衣服/<作者>/<商品>/<版本>/<款式>.prefab";
string NAME = "新衣服套装";                  // 场景里衣服根节点的名字
string LABEL = "新衣服";                     // 换装菜单里显示的名字
string OUTFIT_MENU = "换装";                 // 单选换装菜单所在的物体；没有就留空，只穿不接菜单
string[] BODY = { "Body_base", "Body" };     // 身体网格名
string[] ALWAYS_OFF = { "<内衣上装物体名>" }; // 每个换装项都要关掉的
bool DRY_RUN = true;
var sb = new System.Text.StringBuilder();
var av = GameObject.Find(AVATAR).transform;
var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PREFAB);
if (prefab == null) return "找不到 prefab：" + PREFAB;
if (!DRY_RUN && av.Find(NAME) != null) return "已经有 " + NAME + "，换个名字或先删掉旧的";
var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
if (!DRY_RUN) Undo.RegisterCreatedObjectUndo(go, "加衣服 " + NAME);
go.name = NAME; go.transform.SetParent(av, false); go.transform.localPosition = Vector3.zero; go.transform.localRotation = Quaternion.identity;
// 1) 缩放：按 Hips 高度比（在 prefab 自己的缩放上再乘）
var aHips = av.GetComponent<Animator>().GetBoneTransform(HumanBodyBones.Hips);
Transform oHips = null;
foreach (var t in go.GetComponentsInChildren<Transform>(true)) { var n = t.name; if (n == "Hips" || n.EndsWith("_Hips") || n.EndsWith(".Hips") || n.StartsWith("Hips_") || n.StartsWith("Hips.")) { oHips = t; break; } }
if (oHips == null) sb.AppendLine("没找到衣服的 Hips，缩放要手动定");
else { float ratio = (aHips.position.y - av.position.y) / (oHips.position.y - av.position.y); float s0 = go.transform.localScale.x;
  if (Mathf.Abs(ratio - 1f) > 0.005f) go.transform.localScale = go.transform.localScale * ratio;
  sb.AppendLine("根缩放 " + s0.ToString("F4") + " × " + ratio.ToString("F4") + " = " + go.transform.localScale.x.ToString("F4")); }
// 2) MA 组件
int merge = go.GetComponentsInChildren<nadena.dev.modular_avatar.core.ModularAvatarMergeArmature>(true).Length;
sb.AppendLine("Merge Armature：" + merge + (merge == 0 ? "   ← 没有，要手动加（头饰只有 Head 骨时见 SKILL #1.6）" : ""));
// 3) 去掉缩小/删除身体的 ShapeChanger 条目（默认约定）
foreach (var sc in go.GetComponentsInChildren<nadena.dev.modular_avatar.core.ModularAvatarShapeChanger>(true)) {
  var so = new SerializedObject(sc); var arr = so.FindProperty("m_shapes"); bool changed = false;
  for (int i = arr.arraySize - 1; i >= 0; i--) { var e = arr.GetArrayElementAtIndex(i); var p = e.FindPropertyRelative("Object.referencePath").stringValue; var shape = e.FindPropertyRelative("ShapeName").stringValue; int ct = e.FindPropertyRelative("ChangeType").enumValueIndex;
    if (System.Array.IndexOf(BODY, p) >= 0 && (ct == 0 || shape.ToUpper().Contains("_OFF"))) { sb.AppendLine("去掉身体条目 " + sc.name + " → " + p + "." + shape + (ct == 0 ? " Delete" : "")); arr.DeleteArrayElementAtIndex(i); changed = true; } }
  if (changed) so.ApplyModifiedProperties(); }
// 4) 兽耳 / 尾巴 / 内衣：只列出来，问用户
var rxEar = new System.Text.RegularExpressions.Regex("(?i)(^|[_\\. ])(ear|mimi|kemomimi|nekomimi|tail|shippo)|しっぽ|耳|尾");
var rxUnder = new System.Text.RegularExpressions.Regex("(?i)(pant|panty|under|bra\\b|_bra|inner|下着|内裤|文胸)");
foreach (var r in go.GetComponentsInChildren<Renderer>(true)) { if (rxEar.IsMatch(r.name)) sb.AppendLine("兽耳/尾巴？ " + r.name + "   ← 问用户要不要删"); if (rxUnder.IsMatch(r.name)) sb.AppendLine("内衣？ " + r.name); }
sb.Append("网格：");
foreach (var r in go.GetComponentsInChildren<SkinnedMeshRenderer>(true)) sb.Append(r.name + (r.gameObject.activeSelf ? "" : "(关)") + " ");
sb.AppendLine();
// 5) 接进单选换装菜单
string param = null; int next = 0;
var menu = string.IsNullOrEmpty(OUTFIT_MENU) ? null : av.Find(OUTFIT_MENU);
nadena.dev.modular_avatar.core.ModularAvatarMenuItem sample = null;
if (menu != null) {
  foreach (Transform ch in menu) { var mi = ch.GetComponent<nadena.dev.modular_avatar.core.ModularAvatarMenuItem>(); if (mi == null || string.IsNullOrEmpty(mi.Control.parameter.name)) continue;
    param = mi.Control.parameter.name; sample = mi; if ((int)mi.Control.value > next) next = (int)mi.Control.value; }
  next += 1;
  sb.AppendLine("换装菜单：参数 " + param + "，新值 " + next + "，标签「" + LABEL + "」，同时关掉 " + string.Join("、", ALWAYS_OFF));
}
if (DRY_RUN) { UnityEngine.Object.DestroyImmediate(go); sb.AppendLine("（预演：已删掉临时放上去的衣服，场景没改）"); return sb.ToString(); }
if (menu != null && sample != null) {
  var item = new GameObject(LABEL); Undo.RegisterCreatedObjectUndo(item, "换装项 " + LABEL); item.transform.SetParent(menu, false);
  UnityEditorInternal.ComponentUtility.CopyComponent(sample); UnityEditorInternal.ComponentUtility.PasteComponentAsNew(item);
  var nmi = item.GetComponent<nadena.dev.modular_avatar.core.ModularAvatarMenuItem>(); var mso = new SerializedObject(nmi);
  mso.FindProperty("Control.value").floatValue = next; mso.FindProperty("label").stringValue = LABEL; mso.FindProperty("Control.name").stringValue = LABEL; mso.FindProperty("isDefault").boolValue = false; mso.ApplyModifiedProperties();
  var tog = item.AddComponent<nadena.dev.modular_avatar.core.ModularAvatarObjectToggle>(); var tso = new SerializedObject(tog); var a = tso.FindProperty("m_objects");
  var targets = new System.Collections.Generic.List<Transform>(); var states = new System.Collections.Generic.List<bool>();
  targets.Add(go.transform); states.Add(true); foreach (var n in ALWAYS_OFF) { var t = av.Find(n); if (t != null) { targets.Add(t); states.Add(false); } }
  for (int i = 0; i < targets.Count; i++) { a.InsertArrayElementAtIndex(i); var e = a.GetArrayElementAtIndex(i);
    e.FindPropertyRelative("Object.referencePath").stringValue = targets[i].name; e.FindPropertyRelative("Object.targetObject").objectReferenceValue = targets[i].gameObject; e.FindPropertyRelative("Active").boolValue = states[i]; }
  tso.ApplyModifiedProperties();
  go.SetActive(false);   // 平时关着，由换装菜单打开
}
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(av.gameObject.scene);
sb.AppendLine("已穿上并接进菜单。下一步：体检脚本（编辑模式）→ 进 Play 用验收脚本切到 " + param + "=" + next + " 拍六格图。");
return sb.ToString();
```

- 正式跑之前先保存场景（约束 8）。
- 这段只处理「单选换装菜单」。Avatar 没有换装菜单时把 `OUTFIT_MENU` 留空，衣服会直接开着；要开关的话按 #4.4 自己加。
- 一套衣服要拆部件开关时（「xx配置」子菜单），照 #4.4 做：先看 PhysBone 是跟哪个网格的骨骼走的，再分组。

## 3. 体检（只读，编辑模式跑）

一次查出：
- MA 组件；
- 控制这套衣服的菜单参数和数值；
- 会改身体的条目；
- 兽耳、尾巴、内衣候选；
- Hips 比值和骨骼偏差；
- 每个网格的穿模率、间隙中位数和最低点。

在 Play 里跑只量穿模。

```csharp
string AVATAR = "AvatarName";
string OUTFIT = "新衣服套装";               // 衣服根节点（Avatar 的直接子物体）
string[] BODY = { "Body_base", "Body" };   // 身体网格，第一个用来测穿模
var sb = new System.Text.StringBuilder();
var av = GameObject.Find(AVATAR).transform;
var root = av.Find(OUTFIT);
if (root == null) return "找不到 " + OUTFIT;
bool play = EditorApplication.isPlaying;
sb.AppendLine("== " + OUTFIT + "  根缩放=" + root.localScale.x.ToString("F4") + (play ? "  [Play：只量穿模]" : "  [编辑]"));
if (!play) {
  var ma = new System.Collections.Generic.SortedDictionary<string,int>();
  foreach (var mb in root.GetComponentsInChildren<MonoBehaviour>(true)) { if (mb == null) continue; var n = mb.GetType().Name; if (!n.StartsWith("ModularAvatar")) continue; int c; ma.TryGetValue(n, out c); ma[n] = c + 1; }
  sb.Append("MA："); if (ma.Count == 0) sb.Append("没有（要自己加 Merge Armature）"); foreach (var kv in ma) sb.Append(kv.Key.Substring(13) + "×" + kv.Value + " "); sb.AppendLine();
  foreach (var tog in av.GetComponentsInChildren<nadena.dev.modular_avatar.core.ModularAvatarObjectToggle>(true)) { var arr = new SerializedObject(tog).FindProperty("m_objects");
    for (int i = 0; i < arr.arraySize; i++) { var e = arr.GetArrayElementAtIndex(i); if (e.FindPropertyRelative("Object.referencePath").stringValue != OUTFIT || !e.FindPropertyRelative("Active").boolValue) continue;
      var mi = tog.GetComponent<nadena.dev.modular_avatar.core.ModularAvatarMenuItem>(); if (mi != null) sb.AppendLine("换装菜单项「" + (string.IsNullOrEmpty(mi.label) ? tog.name : mi.label) + "」：参数 " + mi.Control.parameter.name + " = " + mi.Control.value + "（Play 验收时用）"); } }
  foreach (var sc in root.GetComponentsInChildren<nadena.dev.modular_avatar.core.ModularAvatarShapeChanger>(true)) { var arr = new SerializedObject(sc).FindProperty("m_shapes");
    for (int i = 0; i < arr.arraySize; i++) { var e = arr.GetArrayElementAtIndex(i); var p = e.FindPropertyRelative("Object.referencePath").stringValue; if (System.Array.IndexOf(BODY, p) < 0) continue;
      var shape = e.FindPropertyRelative("ShapeName").stringValue; int ct = e.FindPropertyRelative("ChangeType").enumValueIndex; float v = e.FindPropertyRelative("Value").floatValue;
      sb.AppendLine("  身体形态键 " + sc.name + " → " + p + "." + shape + (ct == 0 ? " Delete" : " = " + v) + ((ct == 0 || shape.ToUpper().Contains("_OFF")) ? "   ← 按约定去掉" : "")); } }
  var rxEar = new System.Text.RegularExpressions.Regex("(?i)(^|[_\\. ])(ear|mimi|kemomimi|nekomimi|tail|shippo)|しっぽ|耳|尾");
  var rxUnder = new System.Text.RegularExpressions.Regex("(?i)(pant|panty|under|bra\\b|_bra|inner|下着|内裤|文胸)");
  foreach (var r in root.GetComponentsInChildren<Renderer>(true)) { if (rxEar.IsMatch(r.name)) sb.AppendLine("  兽耳/尾巴？ " + r.name); if (rxUnder.IsMatch(r.name)) sb.AppendLine("  内衣？ " + r.name); }
  var anim = av.GetComponent<Animator>(); var aHips = anim.GetBoneTransform(HumanBodyBones.Hips); Transform oHips = null;
  foreach (var t in root.GetComponentsInChildren<Transform>(true)) { var n = t.name; if (n == "Hips" || n.EndsWith("_Hips") || n.EndsWith(".Hips") || n.StartsWith("Hips_") || n.StartsWith("Hips.")) { oHips = t; break; } }
  if (oHips == null) sb.AppendLine("衣服里没有 Hips 骨骼（头饰之类只有 Head 时正常）");
  else {
    float ratio = (aHips.position.y - av.position.y) / (oHips.position.y - av.position.y);
    sb.AppendLine("Hips 比值 " + ratio.ToString("F4") + (Mathf.Abs(ratio - 1f) > 0.005f ? "   ← 根缩放改成 " + (root.localScale.x * ratio).ToString("F4") : "   缩放已对齐"));
    HumanBodyBones[] keys = { HumanBodyBones.Spine, HumanBodyBones.Chest, HumanBodyBones.Neck, HumanBodyBones.Head, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand, HumanBodyBones.RightHand, HumanBodyBones.LeftUpperLeg, HumanBodyBones.LeftLowerLeg, HumanBodyBones.LeftFoot, HumanBodyBones.RightFoot };
    var oAll = oHips.GetComponentsInChildren<Transform>(true); float maxD = 0, maxR = 0; string worst = "";
    foreach (var k in keys) { var a = anim.GetBoneTransform(k); if (a == null) continue; Transform o = null;
      foreach (var t in oAll) { var n = t.name; if (n == a.name || n.EndsWith("_" + a.name) || n.EndsWith("." + a.name) || n.StartsWith(a.name + "_") || n.StartsWith(a.name + ".")) { o = t; break; } }
      if (o == null) continue; float d = (o.position - a.position).magnitude * 1000f; float r = Quaternion.Angle(o.rotation, a.rotation); if (d > maxD) { maxD = d; worst = a.name; } if (r > maxR) maxR = r; }
    sb.AppendLine("骨骼最大偏差 " + maxD.ToString("F1") + " mm（" + worst + "），最大转角 " + maxR.ToString("F1") + "°" + (maxD <= 2f ? "  达标" : "  ← 超过 2 mm：先看缩放；只差在已知骨点（例：膝盖）可以接受"));
  }
}
var body = av.Find(BODY[0]).GetComponent<SkinnedMeshRenderer>();
var bm = new Mesh(); body.BakeMesh(bm, true); var bv = bm.vertices; var bn = bm.normals;
var grid = new System.Collections.Generic.Dictionary<long, System.Collections.Generic.List<int>>(); var bw = new Vector3[bv.Length]; var bnw = new Vector3[bv.Length]; float cell = 0.02f;
for (int i = 0; i < bv.Length; i++) { bw[i] = body.transform.TransformPoint(bv[i]); bnw[i] = body.transform.TransformDirection(bn[i]).normalized;
  long key = ((long)Mathf.FloorToInt(bw[i].x / cell) + 5000) * 100000000L + ((long)Mathf.FloorToInt(bw[i].y / cell) + 5000) * 10000L + ((long)Mathf.FloorToInt(bw[i].z / cell) + 5000);
  System.Collections.Generic.List<int> lst; if (!grid.TryGetValue(key, out lst)) { lst = new System.Collections.Generic.List<int>(); grid[key] = lst; } lst.Add(i); }
foreach (var smr in root.GetComponentsInChildren<SkinnedMeshRenderer>(true)) {
  if (smr.sharedMesh == null) continue; var cm = new Mesh(); smr.BakeMesh(cm, true); var cv = cm.vertices;
  int near = 0, inside = 0; float minY = 9f; var gaps = new System.Collections.Generic.List<float>();
  for (int i = 0; i < cv.Length; i++) { var w = smr.transform.TransformPoint(cv[i]); if (w.y < minY) minY = w.y;
    int gx = Mathf.FloorToInt(w.x / cell), gy = Mathf.FloorToInt(w.y / cell), gz = Mathf.FloorToInt(w.z / cell); int best = -1; float bd = 0.0004f;
    for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) for (int dz = -1; dz <= 1; dz++) { System.Collections.Generic.List<int> lst;
      long key = ((long)(gx + dx) + 5000) * 100000000L + ((long)(gy + dy) + 5000) * 10000L + ((long)(gz + dz) + 5000);
      if (!grid.TryGetValue(key, out lst)) continue; foreach (var j in lst) { float d = (bw[j] - w).sqrMagnitude; if (d < bd) { bd = d; best = j; } } }
    if (best < 0) continue; near++; float s = Vector3.Dot(w - bw[best], bnw[best]); gaps.Add(s); if (s < 0.0002f) inside++; }
  if (near == 0) { UnityEngine.Object.DestroyImmediate(cm); continue; }
  gaps.Sort(); float pct = 100f * inside / near;
  sb.AppendLine("  " + smr.name + "：穿模 " + pct.ToString("F1") + "%（贴身 " + near + "/" + cv.Length + "），间隙中位 " + (gaps[gaps.Count / 2] * 1000f).ToString("F1") + " mm，最低 y=" + minY.ToString("F3") + (pct >= 5f ? "   ← 截图重点看" : ""));
  UnityEngine.Object.DestroyImmediate(cm);
}
UnityEngine.Object.DestroyImmediate(bm);
return sb.ToString();
```

**怎么读体检结果**（以一套已经验收过的制服为参照）：
- **缩放**：Hips 比值不是 1 就照提示改根缩放，再跑一次。
- **骨骼偏差**：≤ 2 mm 达标。只差在已知骨点（例：某些素体的膝盖差约 9 mm）可以接受；其它骨骼也大，说明缩放或骨骼名没对上。
- **转角只作参考**：不同作者的骨骼轴向可能不一样（实测有一套衣服显示 179°），MA 合并看的是位置，以位置偏差为准。
- **穿模率只用来筛查，结论看截图**：
  - 编辑模式下，衣服的形态键同步（BlendshapeSync）还没生效，数字会偏高；
  - Play 里身体在做待机动作，书包、臂章这类贴着手臂和胯的东西，数字会虚高很多。
  - 那套制服实测：衬衫 0.8%、开衫 2%、袜子 5.9%、开衫里的领带 9.4%，截图都正常。
  - 所以 ≥ 5% 的去截图里重点看，贴身衣物（袜子、裤袜、内衣）再看间隙中位数是否在 0.5–5 mm。
- **鞋**：最低点 y ≈ 0（±2 cm 内正常，鞋底有厚度）。
- 真有问题时，修法见 `fit-check.md`（体型键转到衣服上、加偏移形态键、靴子加放大形态键……）。

## 4. 一次 Play 验收：切到这套 + 六格图

进一次 Play 就做完，不要每改一点就进出。进 Play 前确认 Unity 窗口没有最小化，场景里没有别的东西抢 Animator（SKILL #6.2）。

**① 切到这套**（参数名和值看体检的「换装菜单项」那行；返回「重试」就再跑一次）：

```csharp
string PARAM = "Outfit";
int VALUE = 1;
GameObject gmGo = null;
foreach (var mb in UnityEngine.Object.FindObjectsOfType<MonoBehaviour>()) if (mb.GetType().Name == "GestureManager") { gmGo = mb.gameObject; break; }
Selection.activeGameObject = gmGo;
var gm = gmGo.GetComponent("GestureManager");
object module = gm.GetType().GetField("Module", System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).GetValue(gm);
if (module == null) return "Gesture Manager 还没就绪，重试一次";
System.Reflection.FieldInfo pf = null; var ty = module.GetType();
while (ty != null && pf == null) { pf = ty.GetField("Params"); ty = ty.BaseType; }
var dict = pf.GetValue(module) as System.Collections.IDictionary;
if (!dict.Contains(PARAM)) return "参数 " + PARAM + " 不在 Gesture Manager 里";
var p = dict[PARAM];
foreach (var m in p.GetType().GetMethods()) { if (m.Name != "Set") continue; var ps = m.GetParameters(); if (ps.Length == 3 && ps[1].ParameterType == typeof(int)) { m.Invoke(p, new object[]{ module, VALUE, null }); break; } }
return "已设 " + PARAM + " = " + VALUE + "，下一次调用再截图 / 量穿模";
```

- Play 里 MA 组件已经被构建消化掉了，菜单项只能在编辑模式下找，所以参数要从体检结果里抄。

**② 六格图**：上排正、右、背，下排左、脚特写、头特写，一张 PNG。

```csharp
string AVATAR = "AvatarName";
string OUT = @"<工程绝对路径>\截图\加衣服\<衣服名>_验收.png";
string[] HIDE = { "Palette" };   // 拍的时候临时藏掉的物体（名字包含即可）
var av = GameObject.Find(AVATAR).transform;
var anim = av.GetComponent<Animator>();
var head = anim.GetBoneTransform(HumanBodyBones.Head).position;
var hips = anim.GetBoneTransform(HumanBodyBones.Hips).position;
var footL = anim.GetBoneTransform(HumanBodyBones.LeftFoot).position; var footR = anim.GetBoneTransform(HumanBodyBones.RightFoot).position;
float H = head.y - av.position.y + 0.22f;
var c = new Vector3(hips.x, av.position.y + H * 0.5f, hips.z);
var hidden = new System.Collections.Generic.List<GameObject>();
foreach (var t in av.GetComponentsInChildren<Transform>()) foreach (var h in HIDE) if (t.name.Contains(h) && t.gameObject.activeSelf) { t.gameObject.SetActive(false); hidden.Add(t.gameObject); }
foreach (var s in av.GetComponentsInChildren<SkinnedMeshRenderer>()) s.updateWhenOffscreen = true;
var camGo = new GameObject("__tmpOutfitCam"); var cam = camGo.AddComponent<Camera>();
cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.82f, 0.82f, 0.85f); cam.nearClipPlane = 0.01f; cam.fieldOfView = 26f;
int W = 600, Hh = 900; var sheet = new Texture2D(W * 3, Hh * 2, TextureFormat.RGB24, false);
var rt = new RenderTexture(W, Hh, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 4;
float dist = H * 2.6f; var fwd = av.forward;
Vector3[] pos = new Vector3[6]; Vector3[] tgt = new Vector3[6];
for (int i = 0; i < 4; i++) { var dir = Quaternion.AngleAxis(90f * i, Vector3.up) * fwd; pos[i] = c + dir * dist + Vector3.up * 0.1f; tgt[i] = c; }
var feet = (footL + footR) * 0.5f; pos[4] = feet + (Quaternion.AngleAxis(30f, Vector3.up) * fwd) * 0.7f + Vector3.up * 0.15f; tgt[4] = feet + Vector3.up * 0.03f;
pos[5] = head + Vector3.up * 0.05f + (Quaternion.AngleAxis(-30f, Vector3.up) * fwd) * 0.9f; tgt[5] = head + Vector3.up * 0.05f;
for (int i = 0; i < 6; i++) {
  camGo.transform.position = pos[i]; camGo.transform.LookAt(tgt[i]);
  cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
  int col = i % 3, row = 1 - i / 3;
  sheet.ReadPixels(new Rect(0, 0, W, Hh), col * W, row * Hh);
}
sheet.Apply(); RenderTexture.active = null; cam.targetTexture = null;
System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(OUT));
System.IO.File.WriteAllBytes(OUT, sheet.EncodeToPNG());
UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(sheet); UnityEngine.Object.DestroyImmediate(camGo);
foreach (var g in hidden) g.SetActive(true);
return "已保存 " + OUT + "（上排：正、右、背；下排：左、脚、头）";
```

- 用 Read 看这张图，确认没有穿模、悬空、错位，再发给用户。体检里 ≥ 5% 的部位要放大看；需要更近的特写，就改 `pos[4]` / `pos[5]` 再拍一张。
- 这比 NDMF 手动烘焙快，也不会越烘越占内存，看的又是游戏里真实的样子（合并、形态键同步、TightsTailor 这类构建时生成的东西都在）。

## 5. 汇报并更新记录

汇报模板：

| 项 | 结果 |
|---|---|
| 用的版本 / prefab | … |
| 根缩放 | 原值 × 比值 = … |
| 骨骼最大偏差 | … mm（哪根） |
| 穿模筛查 | ≥ 5% 的网格和截图里看到的情况 |
| 处理过的 | 去掉的身体条目、删掉的兽耳尾巴、改的形态键 |
| 菜单 | 参数 = 值，标签 |
| 截图 | 六格图 |
| 没做 / 没验证 | 例：没在 VRChat 里试 |

最后：
1. 更新 `asset-records/衣服.md` 那一行：库位置、prefab、根缩放、菜单值、状态、用户的选择。
2. 保存场景，确认 `dirty=False`，并告诉用户已保存。

## 省时间的经验

- **先查记录，再翻库**。同作者、同系列的衣服，缩放和坑常常一样（例：FBX 是另一个素体尺寸的那几家）。
- **只整体缩放，不逐根挪骨骼**；骨骼偏差只差在已知骨点时不用修。
- **一次 Play 做完所有验收**，用 Gesture Manager 切换，不要手动烘焙（慢，还越烘越占内存）。
- **数字筛查，截图定论**。不要为了把穿模率压到 1% 以下去改网格；截图看不出问题就算过。
- 只有 Head 骨的头饰不要点 Setup Outfit（会弹窗卡住 MCP），直接手动加 Merge Armature（SKILL #1.6）。
- 同一个网格的不同颜色款，验一款就够了。
- 衣服自带的兽耳、尾巴、内衣，在第一份报告里就提出来，不要等用户在截图里发现。
- 要用户拍板的事一次问齐：颜色、要不要接菜单、删什么。
