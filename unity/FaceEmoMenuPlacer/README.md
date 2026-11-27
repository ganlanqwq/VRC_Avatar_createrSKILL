# FaceEmoMenuPlacer

一个很小的 NDMF 构建插件：在构建时（进 Play、上传）把 [FaceEmo](https://suzuryg.github.io/face-emo/) 生成的表情菜单装进你指定的子菜单（例如「外观 → 表情」），并去掉 FaceEmo 外面那一层只有「FaceEmo」一个入口的菜单。

FaceEmo 每次「应用到 Avatar」都会重建自己的 Menu Installer，所以在场景里手动改安装位置会丢；这个插件只改构建用的克隆体，场景和 FaceEmo 的资产都不动，重新应用 FaceEmo 后也不用再调。

## 需要

- Unity 2022.3，VRChat SDK Avatars
- NDMF、Modular Avatar 1.18 以上
- FaceEmo（生成的资产在 `Assets/Suzuryg/FaceEmo/Generated/`）

## 用法

1. 把 `Editor/` 文件夹复制到工程里，例如 `Assets/工具/FaceEmo菜单位置/Editor/`。
2. 打开 `FaceEmoMenuPlacer.cs`，把 `TargetMenuPath` 改成你的目标菜单资产（默认 `Assets/菜单/表情.asset`）。这个菜单要已经被你的菜单树引用（通常是一个空壳子菜单）。
3. 进 Play，在 Gesture Manager 或构建后的菜单里确认 FaceEmo 的表情组出现在目标菜单里。

找不到目标菜单时插件什么也不做；只处理菜单资产位于 FaceEmo 生成目录里的 Menu Installer，不会碰别的菜单。
