# 表情用 FaceEmo：用户的做法和可运行代码

这套做法 2026-11 在 Salt 上做完并在 Play 里实测过（Salt 的具体表情、分配和名字见 `examples/salt.md`）。用的是 FaceEmo 1.6.3 的汉化版：菜单项在汉化者自定义的菜单路径下，界面和生成的菜单默认 zh_CN，代码和官方版一样。官方文档：https://suzuryg.github.io/face-emo/

## 1. 要做成什么样

默认约定见 `conventions.md` §3，归纳起来：

- **原版的表情菜单去掉**（表情选项、表情组、眼睛控制这类），表情只走 FaceEmo。
- **表情组（FaceEmo 里叫「表情模式」）的顺序**：
  1. **原版表情组**（默认）：把原版「表情选项」里叠加型的开关（爱心眼、害羞、流汗……）各复制成一个动画，做成一个手势表情组。手势分配沿用原版已有的对应，其余按情绪相近分配，先把分配表给用户看。
  2. **标准表情组1、2……**：从原版 FX 的手势层导入的那几套（原版常用一个 Int 参数切换几套手势表情）。
- **不另做「固定某个表情」的开关**，要固定就用 FaceEmo 自带的「表情选择」。
- 这些都是整张脸的表情，不能像原版那样叠在手势表情上，汇报时说清楚。
- **菜单位置先问用户**：FaceEmo 默认放在主菜单第一层；要放进「外观 → 表情」这类子菜单，用第 5 节的构建插件。
- **所有标签中文**。FaceEmo 自己生成的「Quest控制器」「Index控制器」带手柄型号名，可以不改，汇报时说一声。
- 做新的表情组之前先出一张脸部特写样张给用户确认，再做其余的。

**先认清原版 FX 的结构**：
- 列出 FX 每一层用到的参数和每个状态的动画。
- 动画只改脸部网格形态键、而且条件是 `GestureLeft` / `GestureRight` 的，是**手势表情层**。
- 只改一两个脸部形态键、条件是普通 Bool / Int 参数的，是**表情选项层**（叠加型）。
- 顺便看清每个开关是「打开显示」还是「打开隐藏」。

## 2. 不要点层级图标启动

点 Avatar 旁边的 FaceEmo 图标（`FaceEmoLauncher.LaunchFromNew`）会自动导入，但导入过程中会弹 `OptoutableDialog` 模态窗口。这个窗口的 key 是 null，用偏好设置也跳不过去，会卡住 Unity 主线程，所有 MCP 调用都会超时。

用下面的代码走同一套导入器，只是不弹窗。

## 3. 代码（execute_code，codedom 可用）

### 3.1 新建 FaceEmo 并导入原版表情

```csharp
var desc = GameObject.Find("AvatarName").GetComponent<VRC.SDK3.Avatars.Components.VRCAvatarDescriptor>();
var go = Suzuryg.FaceEmo.AppMain.FaceEmoLauncher.CreateCommand();          // 场景根生成 "FaceEmo"
Undo.RegisterCreatedObjectUndo(go, "FaceEmo");
var installer = new Suzuryg.FaceEmo.AppMain.FaceEmoInstaller(go);
go.GetComponent<Suzuryg.FaceEmo.Components.FaceEmoLauncherComponent>().AV3Setting.TargetAvatar = desc;
var av3  = installer.Container.Resolve<Suzuryg.FaceEmo.Components.Settings.AV3Setting>();
var repo = installer.Container.Resolve<Suzuryg.FaceEmo.Domain.IMenuRepository>();
var loc  = installer.Container.Resolve<Suzuryg.FaceEmo.Detail.Localization.IReadOnlyLocalizationSetting>();
var menu = repo.Load(string.Empty);
var imp = new Suzuryg.FaceEmo.Detail.AV3.Importers.ExpressionImporter(menu, av3,
    Suzuryg.FaceEmo.Detail.AV3.Importers.ImportUtility.GetNewAssetDir(), loc);
var patterns = imp.ImportExpressionPatterns(desc);   // 手势表情 → 表情模式
var clips = imp.ImportOptionalClips(desc);           // 眨眼动画等
av3.AddParameterPrefix = Suzuryg.FaceEmo.Detail.AV3.Importers.FxParameterChecker.CheckPrefixNeeds(desc);
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
repo.Save(string.Empty, menu, "Import");
```

- 接触（Contact）默认不导入：Avatar 身上的接触多半属于别的机关（耳尾反应、画笔、音效），不是表情。Avatar 本来就有「摸头」这类接触表情时，用 `ContactSettingImporter` 导入。
- 导入的动画是**副本**，放在 `Assets/Suzuryg/FaceEmo/Imported/<时间戳>/`，可以改名。

### 3.2 导入后必须检查的三件事

1. **没有条件的分支要删**。导入器会把别的层的动画误收进来（实测有 AFK、视线、视位重置、表情选项层的动画），它们没有手势条件。
   ```csharp
   for (int i = m.Branches.Count - 1; i >= 0; i--) if (m.Branches[i].Conditions.Count == 0) menu.RemoveBranch(modeId, i);
   ```
2. **闭眼表情关掉眨眼**。读每个动画里眼睛形态键的值，闭眼、笑眯眼、单眼闭合这类键 ≥ 50 的算闭眼（形态键名因模型而异）：
   ```csharp
   menu.ModifyBranchProperties(modeId, i, blinkEnabled: false);
   ```
3. **改中文名**：
   - 表情模式：`menu.ModifyModeProperties(id, displayName: "标准表情组1")`。
   - 「表情选择」里每一项显示的是**动画文件名**，所以要给 Imported 副本改名，例如 `AssetDatabase.RenameAsset(path, "开心")`。FaceEmo 按 GUID 引用，改名不会断。
   - 按动画的实际表情起名，例子见 `examples/salt.md`。

### 3.3 AV3 设置

新建时的默认值就是用户惯用的设置（ReplaceBlink、DisableTrackingControls、MatchAvatarWriteDefaults、SmoothAnalogFist、各种 AddConfig）。只多改一项：

```csharp
av3.EmoteSelect_UseFolderInsteadOfPager = true;   // 超过 8 项时用「1 - 8」文件夹，而不是英文 "More" 翻页
EditorUtility.SetDirty(av3);
```

### 3.4 用原版表情选项做一个手势表情组

```csharp
string reg = Suzuryg.FaceEmo.Domain.Menu.RegisteredId;
var eq = Suzuryg.FaceEmo.Domain.ComparisonOperator.Equals;
string modeId = menu.AddMode(reg);
menu.ModifyModeProperties(modeId, changeDefaultFace: false, displayName: "原版表情组");
// 无手势：两只手都 Neutral
menu.AddBranch(modeId, new Suzuryg.FaceEmo.Domain.Condition[]{
  new Suzuryg.FaceEmo.Domain.Condition(Suzuryg.FaceEmo.Domain.Hand.Left,  Suzuryg.FaceEmo.Domain.HandGesture.Neutral, eq),
  new Suzuryg.FaceEmo.Domain.Condition(Suzuryg.FaceEmo.Domain.Hand.Right, Suzuryg.FaceEmo.Domain.HandGesture.Neutral, eq) });
// guid = AssetDatabase.AssetPathToGUID("Assets/Suzuryg/FaceEmo/特殊表情/<无手势时的表情>.anim")
menu.SetAnimation(new Suzuryg.FaceEmo.Domain.Animation(guid), modeId, 0, Suzuryg.FaceEmo.Domain.BranchAnimationType.Base);
// 再按 右手 7 个手势、左手 7 个手势 依次 AddBranch + SetAnimation（右手在前，两只手都做手势时以右手为准）
menu.MoveMenuItem(new System.Collections.Generic.List<string>{ modeId }, reg, 0);  // 放第一位
menu.SetDefaultSelection(modeId);                                                   // 设为默认
repo.Save(string.Empty, menu, "原版表情组");
```

- 动画用 `AssetDatabase.CopyAsset` 从原版 FX 的表情选项层复制到 `Assets/Suzuryg/FaceEmo/特殊表情/<中文名>.anim`（实例：Salt 的 `Facial_Option_*` 层），**不要改原版动画**。
- 单个表情模式（没有手势分支，`changeDefaultFace: true` + `SetAnimation(anim, modeId)`）也能做，但用户不要这种。
- `menu.RemoveMenuItem(groupId)` 会把分组连同里面的模式一起删掉。

### 3.5 应用到 Avatar（相当于点「应用到 Avatar」）

```csharp
var gen = installer.Container.Resolve<Suzuryg.FaceEmo.UseCase.IFxGenerator>();
var backupper = installer.Container.Resolve<Suzuryg.FaceEmo.UseCase.IBackupper>();
try { gen.Generate(repo.Load(string.Empty), new System.Collections.Generic.HashSet<string>()); backupper.AutoBackup(); }
finally { EditorUtility.ClearProgressBar(); }
```

- 会在 Avatar 下生成或替换 `FaceEmoPrefab`，上面有 MA Merge Animator（FX）、Menu Installer、Parameters、BlinkDisabler、TrackingControlDisabler。
- FaceEmo 会自己删掉上一次 `Generated/<时间戳>/` 的资产，这是正常的。
- 已有的 FaceEmo 对象要再改：`new FaceEmoInstaller(GameObject.Find("FaceEmo"))`，然后照样 Resolve、Load、改、Save、Generate。

## 4. 原版 FX 层要不要删

不用删。FaceEmo 的 FX 层合并在最后，会写入整张脸所有的形态键，所以能盖住原版的手势层和表情选项层。

MA 的响应式组件（ShapeChanger）在 FaceEmo 之后才生成，所以配饰上的 ShapeChanger（例：嘴里叼东西时设的张嘴形态键）仍然有效，Play 里实测过。

原版参数留在参数条里，改成**不同步**，这样不占位，默认值也不变。

## 5. 把 FaceEmo 菜单放进子菜单（NDMF 构建插件）

问题：FaceEmo 总是装到主菜单根，外面多一层英文「FaceEmo」；每次「应用」都会重建 Menu Installer，在场景里手改的目标会丢。

做法：放一个 Editor 程序集，构建时（Play、上传）改克隆体上的 Installer，场景不动。源码在本仓库的 `unity/FaceEmoMenuPlacer/`，复制到工程的 `Assets/工具/FaceEmo菜单位置/Editor/` 即可，下面也贴了全文。

`Ganlan.FaceEmoMenuPlacer.Editor.asmdef`：

```json
{
    "name": "Ganlan.FaceEmoMenuPlacer.Editor",
    "references": ["nadena.dev.ndmf", "nadena.dev.modular-avatar.core", "VRC.SDK3A"],
    "includePlatforms": ["Editor"],
    "autoReferenced": false
}
```

`FaceEmoMenuPlacer.cs`（`TargetMenuPath` 改成目标菜单）：

```csharp
using nadena.dev.modular_avatar.core;
using nadena.dev.ndmf;
using UnityEditor;
using VRC.SDK3.Avatars.ScriptableObjects;

[assembly: ExportsPlugin(typeof(Ganlan.FaceEmoMenuPlacer.FaceEmoMenuPlacerPlugin))]

namespace Ganlan.FaceEmoMenuPlacer
{
    public class FaceEmoMenuPlacerPlugin : Plugin<FaceEmoMenuPlacerPlugin>
    {
        const string TargetMenuPath = "Assets/菜单/表情.asset";
        const string FaceEmoGeneratedDir = "Assets/Suzuryg/FaceEmo/Generated/";

        public override string QualifiedName => "ganlan.faceemo-menu-placer";
        public override string DisplayName => "FaceEmo 菜单放进 外观/表情";

        protected override void Configure()
        {
            InPhase(BuildPhase.Transforming)
                .BeforePlugin("nadena.dev.modular-avatar")
                .Run("Place FaceEmo menu", ctx =>
                {
                    var target = AssetDatabase.LoadAssetAtPath<VRCExpressionsMenu>(TargetMenuPath);
                    if (target == null) return;
                    foreach (var installer in ctx.AvatarRootObject.GetComponentsInChildren<ModularAvatarMenuInstaller>(true))
                    {
                        var menu = installer.menuToAppend;
                        if (menu == null) continue;
                        if (!AssetDatabase.GetAssetPath(menu).StartsWith(FaceEmoGeneratedDir)) continue;
                        if (menu.controls.Count == 1)
                        {
                            var only = menu.controls[0];
                            bool noParam = only.parameter == null || string.IsNullOrEmpty(only.parameter.name);
                            if (only.type == VRCExpressionsMenu.Control.ControlType.SubMenu && only.subMenu != null && noParam)
                                installer.menuToAppend = only.subMenu;   // 去掉外层 "FaceEmo"
                        }
                        installer.installTargetMenu = target;
                    }
                });
        }
    }
}
```

- 目标菜单（例：`表情.asset`）是空壳，由上一级菜单引用。
- MA 的菜单安装在 Transforming 阶段（`MenuInstallPluginPass`），所以插件也放在 Transforming，并排在 MA 之前。

## 6. Play 里怎么验证

- 先把 Unity 窗口从最小化还原（`ShowWindow(h, 4)`），否则动画不跑。
- 场景里有别的东西接管 Animator 时（例：VMD 舞台开着 autoPlay），Gesture Manager 驱动不了，要先停掉。
- Gesture Manager 的写法见 SKILL.md #6.2。要设的参数：
  - 表情组：`EM_EMOTE_PATTERN`（0 起，按表情组顺序）；
  - 手势：`GestureRight`、`GestureLeft`（0 Neutral、1 Fist、2 HandOpen、3 Fingerpoint、4 Victory、5 RockNRoll、6 HandGun、7 ThumbsUp）；
  - 结果：设完等一帧以上，再读 `Body` 形态键的值。
- 刚进 Play 的头一下，无手势表情可能读到 0，过一会儿就正常了。
- 菜单：在 Play 里读 `VRCAvatarDescriptor.expressionsMenu`，这时它已经是构建后的菜单。递归统计非中文标签和每页项数（≤ 8），同时看 `expressionParameters.CalcTotalCost()`。
- 拍样张：临时相机对着 Head 骨骼，FOV 20、距离约 0.8 m，用 RenderTexture 渲染；拍完删掉相机。多张图用 PIL 拼成一览图。
