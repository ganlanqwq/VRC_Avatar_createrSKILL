using nadena.dev.modular_avatar.core;
using nadena.dev.ndmf;
using UnityEditor;
using VRC.SDK3.Avatars.ScriptableObjects;

[assembly: ExportsPlugin(typeof(Ganlan.FaceEmoMenuPlacer.FaceEmoMenuPlacerPlugin))]

namespace Ganlan.FaceEmoMenuPlacer
{
    /// <summary>
    /// 构建时（上传、进 Play）把 FaceEmo 生成的表情菜单装进「外观 → 表情」，
    /// 并去掉 FaceEmo 外面那层只有一个「FaceEmo」入口的菜单。
    /// 只改构建用的克隆体，场景和 FaceEmo 自己的资产都不动；
    /// FaceEmo 重新「应用到 Avatar」之后也不用再手动调。
    /// </summary>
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

                        // FaceEmo 的菜单最外层只有一个「FaceEmo」子菜单：直接装它里面的内容
                        if (menu.controls.Count == 1)
                        {
                            var only = menu.controls[0];
                            bool noParam = only.parameter == null || string.IsNullOrEmpty(only.parameter.name);
                            if (only.type == VRCExpressionsMenu.Control.ControlType.SubMenu && only.subMenu != null && noParam)
                            {
                                installer.menuToAppend = only.subMenu;
                            }
                        }

                        installer.installTargetMenu = target;
                    }
                });
        }
    }
}
