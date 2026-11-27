# VRC Avatar Creater

给 AI 助手用的 VRChat Avatar 修改技能，版本 2.1。它不是 Unity 插件，而是一套操作说明：助手读取 `SKILL.md` 之后，通过 Unity MCP，用 Modular Avatar 在场景里改 Avatar。适用于任何 Avatar。

An agent skill for editing VRChat avatars, version 2.1. This is not a Unity package. It is the procedure an assistant follows: read `SKILL.md`, then change the avatar in the scene through Unity MCP and Modular Avatar. It works with any avatar.

VRChat アバターを編集するためのエージェントスキル、バージョン 2.1。Unity パッケージではなく、手順書です。アシスタントは `SKILL.md` を読み、Unity MCP と Modular Avatar を使ってシーン上のアバターを直します。どのアバターにも使えます。

详细步骤、限制和排错都在 [SKILL.md](SKILL.md)，改动记录在 [CHANGELOG.md](CHANGELOG.md)。  
Step-by-step rules, limits, and fixes are in [SKILL.md](SKILL.md); changes are in [CHANGELOG.md](CHANGELOG.md).  
手順、上限、直し方は [SKILL.md](SKILL.md)、変更履歴は [CHANGELOG.md](CHANGELOG.md) にあります。

## 中文

这是我整理的 VRChat Avatar 修改经验，写成助手可以直接执行的技能。

**能做的事**
- 穿衣服、加头发、尾巴、装饰，删部件；
- 动骨超限、换装不同步、菜单整理和翻译；
- 表情改用 FaceEmo；
- AFK 变成 T-pose、跳舞面瘫、材质颜色不对；
- 摆姿势拍立绘。

**2.1 版新增**

- **快速加衣服**：三段脚本完成整个流程：
  1. 穿上并接进换装菜单；
  2. 体检：缩放、骨骼偏差、穿模筛查；
  3. 进一次 Play 拍六格验收图。
  
  全流程都实测过。
- **建立本地素材库**：分类、命名、说明文件，以及一个检查缺漏的目录脚本。
- **`asset-records/`**：在本机记下用过的素材在哪、怎么用的、缩放多少，下次直接查。这些记录只留在本机，不会上传。

**2.0 起改成通用版**
- 正文只写通用步骤；
- 第一次接手一个 Avatar 时，先走「新 Avatar 开工清单」；
- 我自己的习惯写在 `references/conventions.md`，你可以改成自己的；
- 具体某个 Avatar 的数值放在 `references/examples/`（目前有 Salt 的完整实例）。

**助手会遵守的规则**
- 默认不改厂商的原始资产，要改先复制一份；
- 删一个部件时，连同它的骨骼和 PhysBone 一起删；
- 不删文件，不要的挪到备份文件夹；
- 包要不要装、颜色怎么选、哪一件衣服留下，会先问你。

**需要的环境**

- 已打开的 Unity 工程，并且 Unity MCP 已连上
- VRChat Avatar SDK
- Modular Avatar 和 NDMF
- 可选：Avatar Optimizer、Gesture Manager、FaceEmo、lilToon。没装的，助手会先问，不会自己装

把本仓库放到助手的技能目录，文件夹名用 `vrc-avatar-creater`。然后直接说你要改什么，例如：
- 「帮我穿上这套衣服」
- 「动骨超了，用现有的非破坏优化」
- 「把菜单按外观、功能、道具整理好」
- 「表情用 FaceEmo」
- 「帮我把素材整理成素材库」

## English

These are my own notes on editing VRChat avatars, written so an assistant can follow them.

**What it covers**
- Clothes, hair, tails, accessories, and removing parts.
- PhysBone limits, outfit sync, and menu cleanup and translation.
- FaceEmo expressions.
- AFK turning into a T-pose, a frozen face while dancing, and materials that come out the wrong color.
- Posing for illustrations.

**New in 2.1**

- **Quick outfit flow**: three scripts cover the whole job, and the full flow has been tested end to end.
  1. Dress the avatar and add the outfit to the outfit menu.
  2. Run a health check: scale, bone offsets, and a clipping screen.
  3. Enter Play once and capture a six-view check sheet.
- **Building a local asset library**: categories, naming, readme files, and a catalog script that lists what is missing.
- **`asset-records/`**: notes kept on your machine about where each asset you used lives, how it was set up, and what scale it needed, so the next time is faster. The records stay local and are not uploaded.

**Since 2.0 it is generic**
- The main file only describes general steps.
- The first time it works on an avatar, it follows a "new avatar checklist".
- My own preferences are in `references/conventions.md`, and you can replace them with yours.
- Numbers for one specific avatar live in `references/examples/`. There is a full Salt example.

**Rules the assistant follows**
- It leaves vendor assets untouched by default and copies them before any change.
- Removing a part also removes its bones and PhysBones.
- It never deletes files. Anything unwanted is moved to a backup folder.
- It asks before installing packages, choosing colors, or deleting something you might still want.

**You need**

- An open Unity project with Unity MCP connected
- The VRChat Avatars SDK
- Modular Avatar and NDMF
- Optional: Avatar Optimizer, Gesture Manager, FaceEmo, lilToon. If one is missing, the assistant asks before installing it

Place this repository in your agent's skills folder as `vrc-avatar-creater`. Then say what you want changed, for example:
- "Put this outfit on."
- "Get PhysBones under the limit with the non-destructive optimizer I already have."
- "Sort the menu into appearance, functions and props."
- "Use FaceEmo for expressions."
- "Organize my downloads into an asset library."

## 日本語

VRChat アバターを直してきた自分の手順を、アシスタントがそのまま実行できるスキルにまとめたものです。

**扱う内容**
- 衣装、髪、しっぽ、装飾の追加、パーツ削除
- PhysBone の上限、衣装の同期、メニューの整理と翻訳
- FaceEmo による表情
- AFK が T ポーズになる問題、ダンス中の表情停止、色のおかしいマテリアル
- 立ち絵用のポーズ撮影

**2.1 の追加**

- **衣装の追加を素早く**：3 つのスクリプトで一通り終わります。全工程を実際に試しています。
  1. 着せて衣装メニューにつなぐ
  2. 健康診断：スケール、ボーンのずれ、貫通チェック
  3. Play を 1 回だけ使い、6 方向の確認画像を撮る
- **ローカル素材ライブラリづくり**：分類、命名、説明ファイル、抜けを調べる目録スクリプト
- **`asset-records/`**：使った素材の置き場所、設定、スケールを手元に記録し、次回すぐ探せるようにします。記録は手元だけに残り、アップロードされません。

**2.0 から汎用版**
- 本文は一般的な手順だけです。
- 初めて扱うアバターでは、まず「新しいアバターのチェックリスト」を進めます。
- 自分の好みは `references/conventions.md` にまとめてあり、自分用に書き換えられます。
- 特定のアバターの数値は `references/examples/` に置いています。Salt の実例があります。

**アシスタントが守ること**
- メーカーの元アセットは基本的に触らず、変更するときは先にコピーします。
- パーツを消すときは、そのボーンと PhysBone も一緒に消します。
- ファイルは削除せず、不要なものはバックアップ用フォルダへ移します。
- パッケージの導入、色の選択、残すかどうか迷う削除は、先に確認します。

**必要な環境**

- Unity MCP が接続された、開いている Unity プロジェクト
- VRChat Avatars SDK
- Modular Avatar と NDMF
- 任意：Avatar Optimizer、Gesture Manager、FaceEmo、lilToon。入っていなければ、勝手に入れず先に聞きます

このリポジトリを、エージェントのスキル用フォルダへ `vrc-avatar-creater` という名前で置いてください。そのあと、やってほしいことをそのまま言います。例：
- 「この衣装を着せる」
- 「今入っている非破壊オプティマイザで PhysBone を上限以内にする」
- 「メニューを外見・機能・小物に整理する」
- 「表情は FaceEmo で」
- 「素材をライブラリに整理する」

## 文件 / Files / ファイル

```
SKILL.md                    技能正文 / main skill / 本文
CHANGELOG.md                更新日志 / changelog / 変更履歴
references/
  add-outfit.md             快速加衣服（三段脚本）/ quick outfit flow / 衣装追加
  fit-check.md              穿完对齐检查 / fit check / 着せた後の確認
  conventions.md            默认约定 / default conventions / 既定のルール
  faceemo.md                FaceEmo 表情 / FaceEmo expressions / FaceEmo
  asset-library.md          本地素材库 / local asset library / 素材ライブラリ
  photo-shoot.md            摆姿势、拍立绘 / posing and shots / ポーズと撮影
  examples/salt.md          实例：Salt / example: Salt / 実例：Salt
scripts/                    抠图、素材库目录 / matting, library catalog / 切り抜き・目録
unity/FaceEmoMenuPlacer/    把 FaceEmo 菜单装进子菜单的 NDMF 插件 / NDMF plugin / NDMF プラグイン
asset-records/              本机素材记录（只有说明和模板进仓库）/ local records / 手元の記録
```

## License

[MIT](LICENSE)
