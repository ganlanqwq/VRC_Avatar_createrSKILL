# VRC Avatar Creater

给 AI 助手用的 VRChat Avatar 修改技能，版本 1.2。它不是 Unity 插件，而是一套操作说明：助手读取 `SKILL.md` 之后，通过 Unity MCP，用 Modular Avatar 在场景里改 Avatar。

An agent skill for editing VRChat avatars, version 1.2. This is not a Unity package. It is the procedure an assistant follows: read `SKILL.md`, then change the avatar in the scene through Unity MCP and Modular Avatar.

VRChat アバターを編集するためのエージェントスキル、バージョン 1.2。Unity パッケージではなく、手順書です。アシスタントは `SKILL.md` を読み、Unity MCP と Modular Avatar を使ってシーン上のアバターを直します。

详细步骤、限制和排错都在 [SKILL.md](SKILL.md)。  
Step-by-step rules, limits, and fixes are in [SKILL.md](SKILL.md).  
手順、上限、直し方は [SKILL.md](SKILL.md) にあります。

## 中文

这是我整理的 VRChat Avatar 修改经验，写成助手可以直接执行的技能。衣服、头发、尾巴、装饰、删部件、动骨超限、换装不同步、菜单翻译、AFK 变成 T-pose、跳舞面瘫、材质颜色不对，都可以按这份说明处理。

助手只改当前场景里的对象。FBX、Prefab 和贴图文件默认不动。删一个部件时，会连同它的骨骼和 PhysBone 一起删。包要不要装、颜色怎么选、哪一件衣服留下，会先问你。

需要这些环境：

- 已打开的 Unity 工程，并且 Unity MCP 已连上
- VRChat Avatar SDK
- Modular Avatar 和 NDMF
- Avatar Optimizer 可选。没有安装时，助手会先问，不会自己装

把本仓库放到助手的技能目录，文件夹名用 `vrc-avatar-creater`，里面保留 `SKILL.md`。然后直接说你要改什么，例如「帮我穿上这套衣服」「动骨超了，用现有的非破坏优化」「把菜单翻成中文」。

## English

This is my own notes on editing VRChat avatars, written so an assistant can follow them. It covers clothes, hair, tails, accessories, removing parts, PhysBone limits, outfit sync, menu translation, AFK turning into a T-pose, a frozen face while dancing, and materials that come out the wrong color.

The assistant edits objects in the open scene. FBX files, prefabs, and textures stay untouched unless you explicitly ask for a material change. Removing a part also removes its bones and PhysBones. It asks before installing packages, choosing colors, or deleting something you might still want.

You need:

- An open Unity project with Unity MCP connected
- The VRChat Avatars SDK
- Modular Avatar and NDMF
- Avatar Optimizer is optional. If it is missing, the assistant asks before installing it

Place this repository in your agent's skills folder as `vrc-avatar-creater`, and keep `SKILL.md` inside it. Then say what you want changed, for example: "Put this outfit on," "Get PhysBones under the limit with the non-destructive optimizer I already have," or "Translate the menu."

## 日本語

VRChat アバターを直してきた自分の手順を、アシスタントがそのまま実行できるスキルにまとめたものです。衣装、髪、しっぽ、装飾の追加、パーツ削除、PhysBone の上限、衣装の同期、メニュー翻訳、AFK が T ポーズになる問題、ダンス中の表情停止、色のおかしいマテリアルを扱います。

編集するのは開いているシーンのオブジェクトだけです。FBX、プレハブ、テクスチャは、マテリアル変更を明示しない限り触りません。パーツを消すときは、そのボーンと PhysBone も一緒に消します。パッケージの導入、色の選択、残すかどうか迷う削除は、先に確認します。

必要な環境：

- Unity MCP が接続された、開いている Unity プロジェクト
- VRChat Avatars SDK
- Modular Avatar と NDMF
- Avatar Optimizer は任意です。入っていなければ、勝手に入れず先に聞きます

このリポジトリを、エージェントのスキル用フォルダへ `vrc-avatar-creater` という名前で置き、中に `SKILL.md` を残してください。そのあと、やってほしいことをそのまま言います。例：「この衣装を着せる」「今入っている非破壊オプティマイザで PhysBone を上限以内にする」「メニューを翻訳する」。
