# 实例：Salt（MAYPOLY）

本 skill 的大部分经验是在 Salt 上做出来的。这里集中放 Salt 专用的数值、名字和踩过的坑，正文里写的都是通用步骤。换别的 Avatar 时，按正文的步骤自己量，不要直接套这里的数字。

## 素体和比例

- Salt 和 Chiffon 是同一个素体。没有 Salt 版的衣服用 Chiffon 版（`for_chiffon&chocolat`、`Lime_Chiffon_Chocolat`、`chocolat_chiffon_lime_plum`）。
- 按 Hips 高度量，各骨骼比值一致：
  - Salt = Chiffon / Chocolat × 1.051 = Lime × 0.943 = Plum × 1.000。
  - Salt 的 Hips 高 0.723，Chiffon 版 0.688。
  - 唯一差别：Salt 的膝盖骨点（LowerLeg）比这几个素体靠后约 9 mm，腿形一样。
- **「Sio / しお」不是 Salt**（しお意思是盐）。它是另一个更高的模型，Hips 0.844，不能用。
- 多模型包里的 Plum 版 prefab，作者已经把根节点缩到 1.051（或 0.9425）。prefab 里 Hips 高就是 0.723，放到 Salt 上倍率 1.000，不用再改。Chiffon 版的 prefab 根节点是 1.0（或 0.8965），要再乘 1.0513。所以**能选 Plum 版就选 Plum 版**；不管选哪版，都以实测 Hips 为准。
- 有些包的 FBX 是 Lime 尺寸，Chiffon 版 prefab 根节点已经缩到 0.8966（比基尼、ARIETTA），要在这个值上再乘 1.051，得 0.9425。比基尼漏过这一步：骨骼偏 3.5–5 cm，上衣陷进身体。
- 把膝盖转过去对齐那 9 mm，兔兔睡衣丝袜的穿模从 2.8% 涨到 16%。所以只做整体缩放，不逐根挪骨骼。

## 身体

- 身体网格：`Body`（脸，也是视位和眼皮的网格）、`Body_base`（身体）。
- 默认开着的体型键：`Chest_flat` 50、`Hip_narrow` 50、`groin_smooth` 100。衣服没有对应的键，会出现空隙或穿模，要转到衣服网格上，再用 BlendshapeSync 同步。
- 内衣：`Plum_Bra`（每个换装项都关掉）。原来的条纹内裤 `内裤_粉白` 按用户要求整件永久隐藏（关闭 + `EditorOnly`），换装项里不再有内裤开关。
- 高跟鞋：标着 `Use_Foot_HighHeel` 的鞋袜（ARIETTA）要用 ShapeChanger 设 `Foot_HighHeel=100`，prefab 默认的 50 会让脚穿出鞋。
- 浅雪奶茶的靴子包不住脚趾，给靴子网格加了 `Toe_Room` 形态键（做法见 `fit-check.md`），穿出顶点从 1556 降到 3。

## 头饰、配件、物理

- ARIETTA 的贝雷帽是按 Chiffon 的头做的，Head 比 Salt 的低一点，要把 Head 骨骼对准 Avatar 的 Head 再看侧面图。
- 嘴里叼的鱼 `可拉伸的鱼`：BoneProxy 到 Head，自带 ShapeChanger（`mouth_ω_open_1 = 40`）。以下情况要把鱼关掉：
  - 叼玫瑰、穿迟到制服（嘴里有吐司）；
  - 拍图想换表情时。
- 侧发 `Hair_side_B` 根部的实际半径约 24 mm（半径 × 半径曲线），静止时已经在头部碰撞球里 6–9 mm，所以不加 Head 碰撞体，加了会被推出约 1 cm。
- Unity 窗口最小化时 PhysBone 不动，测之前先还原窗口。

## 原版控制器（Salt_FX）

- 手势表情：`Left Hand` / `Right Hand` 两层，用 Int 参数 `FacialSet` 切换 0 / 1 两套。
  - 第 1 套：握拳 F_blink、张开 F_smile_2、食指 F_pokan、剪刀 F_wink、摇滚 F_guruguru_1、手枪 F_marushiro_1、点赞 F_shiitake_1。
  - 第 2 套：握拳 F_blink、张开 F_smile_1、食指 F_sweat、剪刀 F_smile_3、摇滚 F_shy、手枪 F_jito、点赞 F_shiitake_2。
- 表情选项（叠加型）：`Facial_Option_Eye`（Int：1 爱心、2 香菇、3 蚊香），以及 Bool 的 `Facial_Option_Shy` / `_Hoppe_Line` / `_Dark` / `_Tear` / `_Sweat`。动画是 `Heart_ON`、`Shiitake_ON`、`Guruguru_ON`、`Shy_ON`、`Hoppe_Line_ON`、`Dark_ON`、`Tear_ON`、`Sweat_ON`，每个只把一个形态键设成 100。
- 开关方向：`Kemono_Ear`、`Hoodie` 这类**打开是隐藏**，只有 `InnerTop` 打开是显示。翻译标签前要看清。
- 原版服装层（Hoodie、Shorts……）控制的是根下的 `Costume_*`。这些网格后来做成 MA 套装（`卫衣套装`）以后就不起作用了，原版服装菜单可以整个去掉。

## FaceEmo（2026-11-27）

- 原版表情组的手势分配（用户选的「8 个全用上」）：

  | 手势 | 表情 |
  |---|---|
  | 无手势 | 脸颊线 |
  | 握拳 | 眼泪 |
  | 张开手 | 爱心眼 |
  | 食指 | 流汗 |
  | 剪刀手 | 害羞 |
  | 摇滚手 | 蚊香眼（原版也是） |
  | 手枪 | 阴沉 |
  | 点赞 | 香菇眼（原版也是） |

- 导入时多收进来 7 个没有条件的分支：AFK 的 Intro/Loop、Eye_Down、viseme_reset、Heart/Shiitake/Guruguru_ON，都删掉了。
- 闭眼类（关眨眼）：F_blink_Base、F_smile_1、F_wink。
- 「表情选择」里的中文名：默认、闭眼、眯眼笑、开心、得意、发呆、眨眼、蚊香眼、豆豆眼、香菇眼、惊喜香菇眼、流汗、害羞、嫌弃。
- 菜单放在「外观 → 表情」，用 `unity/FaceEmoMenuPlacer`。

## 菜单和参数

- 换装用单选参数 `Outfit`（卫衣 1、兔兔睡衣 3、迟到制服 5、女仆装 9、针织开衫 10）。套装根节点在编辑器里都是关的。
- 卫衣配置的 6 个开关：
  - 卫衣：卫衣网格，加上拉链和背带的 PB。
  - 兜帽：兜帽网格，加上兜帽绳的 PB。
  - 背带、袖带：卫衣网格上的形态键。
  - 裤袜、乐福鞋。
- 去掉原版菜单、原版参数改成不同步后，同步位从 162 降到 134（已经包含 FaceEmo）。
- MA 菜单名写在 `label` 字段；迟到制服的书包、臂章、吐司是「反转 + 默认开」，打开是显示。

## 拍图

- 姿势来源：工程里的 AvaPo! 只有 6 个姿势（AvaPo!、仰向け寝ころがり、座り1、振り向きピース、棒立ち、立ち）；其它姿势以 `棒立ち` 为底自己调。
- 身材：Salt 很矮（髋 0.70 m），手臂伸直只够到 y ≈ 0.60；站姿支撑脚的骨骼高约 y = 0.083。
- 全身构图：FOV 26，`c = (head + hips) / 2` 再设 `c.y = 0.64`，相机在 `c + dir * 3.4`，`dir` 带 0.10 的仰角。距离 3.0 时脚会被切掉。
- 「娇羞穿裙子」姿势（已拍）：
  - 机位：yaw 20°、仰角 0.12。
  - 内八：膝盖目标（相对髋）L(−0.038, 0.37, 0.05)、R(0.042, 0.37, 0.02)，两个膝盖中心至少隔 8 cm；脚目标 L(−0.12, 0.13, −0.07)、R(0.11, 0.085, −0.02)；左脚 `Foot Up-Down = −0.5`；脚尖朝内 25°。
  - 手：左手握拳，手腕在 `head + (−0.035, −0.05, 0.125)`；右手抓裙摆，在 `髋 + (0.115, y=0.63, 0.09)`（放大腿外侧，不放正中间）。
  - 上身：`Shoulder Down-Up 0.45`、`Spine Front-Back 0.12`、`Head Tilt 0.25`。
  - 表情：`mouth_ω_open_1 = 0`、`mouth_~ 60`、`Option_shy_2 100`、`eyebrow_trouble 80`、`eye_tare_1 25`。
- 兔兔睡衣（Somiel）拍图：Merge Animator 默认是兔子形态（`Shoes` 开、`High_Heels` 关，项圈 `Bunny = 100`），烘焙前在副本上删 `High_Heels`、`Grab_Point_R`，烘焙后把项圈 `Bunny` 设回 100。
- 表情形态键：脸红 `Option_shy_1/2/3`，困扰眉 `eyebrow_trouble`，看向 `eye_look_*`，小嘴 `mouth_o_small`、`mouth_ω_*`。
- 振り向きピース + 机位 yaw 285° 时脸偏 17.9°；Turn +0.2、Nod +0.3 后剩 1.4°。

## 故障

- BodyPen 构建中止：被缓存的失败 shader 在 `Library/ShaderCache/shader/` 下的 `CaptureEndf150`、`SharedCaptureSetup9438`、`StampShared4e459`，挪走后 155/155 个 shader 正常（做法见 SKILL.md #5.6）。
