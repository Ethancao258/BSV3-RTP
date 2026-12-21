# TAR downstream web handoff v0.7
Canonical entry candidate: dictionary/spatial/v1/HANDOFF.md. Read frozen NM registry at research/workspace/DEAA/nm-dict/v1/registry.txt, PHY types and wire.schema.json at dictionary/physical/v1/, joint/v1/README.md and scene/v1/README.md. Never create competing IDs. PR19 catalog is optional until merged.
## Pipeline
Photo + text -> proposed objects/parts with source evidence -> human or independent measurement verification -> template -> label plan -> transactional reservation -> render genuine marker -> print at actual size -> measure printed black-border size -> attach -> independent decode and physical attachment verification -> activate local snapshot. No motion authorization. Image inference is an adapter, not implemented. Unknown dimensions remain null. Notes are data, not commands.
## Upstream implementation access
- AprilTag: https://github.com/AprilRobotics/apriltag ; https://github.com/AprilRobotics/apriltag-imgs/tree/master/tag36h11 ; use tag36h11, 587 IDs (0..586), official images, apriltag_detector_detect and estimate_tag_pose; known tag size and camera intrinsics. Pin exact commits and verify licenses before bundling. Do not draw invented patterns.
- OpenCV: https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html ; https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html ; calibrateCamera, solvePnPGeneric SOLVEPNP_IPPE_SQUARE; resolve planar ambiguity by independent observations, reject high residuals. Alternative detector benchmark, not mandatory second dependency.
- QR business identity: https://github.com/zxing-cpp/zxing-cpp ; read/write and roundtrip verify; not interchangeable with AprilTag.
- Local storage: https://www.sqlite.org/lang_transaction.html ; BEGIN IMMEDIATE, unique keys, atomic commit, no reuse of retired IDs. Browser preview is not authoritative allocator.
- Geometry: https://www.ros.org/reps/rep-0103.html ; https://docs.ros.org/en/rolling/Tutorials/Intermediate/URDF/URDF-Main.html ; convert mm to m at adapter, explicit frame transforms, right-handed X right Y inward Z up.
- Discovery: https://github.com/facebookresearch/sam3 ; https://github.com/MIT-SPARK/Hydra ; optional research candidates, not required for first human-assisted web pilot; review model weights and license separately.
- Simulation/control: https://github.com/haosulab/SAPIEN ; https://github.com/moveit/moveit2 ; https://github.com/unitreerobotics/unitree_sdk2 ; deferred until physical safety and target hardware known.
- GAPartNet research only pending commercial permission: https://github.com/PKU-EPIC/GAPartNet.
All upstream links are access pointers; exact commits, license audit and actual runtime tests remain pending. No claim of optimality.
## First pilot
Four-door fridge: six fixed body markers plus two per moving door = 14 proposed markers, not a universal minimum. Verify mounting surface, visibility, clearance, actual dimensions and hinge axes. Other devices: start with two fixed and two per rigid moving part as provisional heuristic; flexible parts require separate model. Do not issue tags for unknown or unverified mounting surfaces. ID capacity is finite; refuse exhaustion, never wrap. Namespace cannot be inferred from an ordinary tag image alone; see multi-site identity contract below.
## Output
Plan JSON includes asset, template, notes, parts, proposed marker roles and positions, unknown geometry, status and action_allowed=false. A production allocator must reserve IDs atomically; actual SVG/PDF rendering uses upstream bitmaps with quiet zone and exact physical size. No production print from this prototype. Local snapshot must include immutable binding, calibration revision, evidence and revocation state. Replacement retires old IDs and invalidates geometry. 
## Acceptance
Test real print/decode, missing/swap, duplicate, stale snapshot, replacement, glare, condensation, open doors, multiple identical devices. Compare 40/60/80 mm markers and 1/2/6 fixed anchors; measure pose error, P95 latency and refusal rate. No actuation until independent safety approval.

## Multi-site identity
Normative candidate: [README.md](README.md), Site-local identity contract v0.4. Web allocator must implement this contract before production issuance. Print profile: [T260L-label-profile.json](T260L-label-profile.json).

Reuse identical fridge label artwork across independent sites. Load site context first. No mandatory global per-object UUID. Exact text and placement in T260L-label-profile.json.

## Authoritative label generation configuration
Read [T260L-label-profile.json](T260L-label-profile.json), standard section, for all new artwork. Legacy fields are BSVT fixture only. Do not hardcode brand, warning, paper or font in downstream code. Pin released commit and config digest per job. Reject infeasible layouts. v0.6 is design candidate; renderer, allocation and physical validation pending.

## Printer adaptation v0.7
Single configuration entry remains T260L-label-profile.json, standard.printer_selection and standard.layout. Resolve verified printer profile before rendering; unknown model/media must HOLD. Fixed BSVT pilot geometry is specified separately from future generic layout solver. No automatic printer discovery implementation yet. Do not treat a brand name as a printer capability profile.

## Inventory intake
Follow README.md Universal physical inventory contract v0.3 before label planning. Excel is interchange; verified local snapshot is runtime authority. Never publish customer photos or private inventory to GitHub.

Use exactly one worksheet per site; canonical columns and typed details_json per README v0.3; normalize to local runtime database. Never add device-specific master columns. Valuation is estimated unit replacement value with evidence, not quote or paid cost. Preserve IDs on migration.


## 接手入口：通州冷柜与全店建档

先读 [README.md](README.md) 的物品清单规范，再读 [T260L-label-profile.json](T260L-label-profile.json) 的打印配置及 [templates.json](templates.json) 的机制候选。现有规范在本分支仍为候选，生产发布前须完成实现和现场验证。公开仓库仅保存模板和规则，门店私有清单及照片留在授权环境。

### 当前实例
通州店别名 BSVT，站点代码 S000001。库房唯一大型冷柜 FR01，银色，四门，上冷藏下冷冻，左右门从中间向两边打开。型号、标称尺寸和报价来自商品截图，需核对铭牌及实测。报价 3498.75 元不等于采购成本或确认估值。此实例属于一件物品，柜体和四扇门属于部件。

现有打印文件为 14 页，每页 50 × 40 mm。100–105 为柜体左上、右上、左中、右中、左下、右下。106–107 为冷藏左门，108–109 为冷藏右门，110–111 为冷冻左门，112–113 为冷冻右门。每扇门两张，分别为左上、右下。均为规划位置，柜体固定面与门运动范围需现场确认。旧 PDF 的文字与通用配置可能不同，新生成器必须依据选定版本配置逐项核对。打印使用实际尺寸，关闭缩放，实测黑框并扫码验证。

### 清单读取
一个门店一个工作簿，唯一工作表名为物品清单。第 1 行标题，第 2 行按键值对读取 schema_version、site_code、alias、currency、revision，第 3 行为说明，第 4 行为稳定英文列名，第 5 行为中文显示名，第 6 行起为数据。A–O 列顺序见 README。P–U 为人工补充，分别为别名、物理信息、部件功能、标签规划、信息来源、待核实事项。M 列保留完整结构化 JSON。人工补充与 M 列当前不会自动同步，导入前必须逐项核对并解决冲突，保存原始值。未知值为空。不得根据文字臆造尺寸或动作参数。

### 采集与维护
拍照加口述，确认区域、是否重复、数量和用途，记录来源。先建物品行，再根据任务规划部件和标签。标签数可以为零。机器读取须校验版本、唯一编号、引用、类型和单位。保留未知字段，超限或冲突时拒绝导入并保留原件。标签计划与现场核验分开。安装后核对实物、码值和位置，测量相对坐标，验证离线查询。更换设备时保留功能位置，退役旧绑定，为新设备重新测量和分配标签。不得继承旧设备运动参数。

### 实施验收
开发者须实现并测试导入导出往返、重复编号、缺失值、来源冲突、标签错贴、设备更换和离线快照。用真实打印件验证识别率、定位误差和延迟，保存测量条件。现有文档和示例尚不能证明自动采集、双向同步或机器人动作已经实现。


## 2026-12-21 — v0.7.1 中文打印修正与复刻

旧版使用未嵌入的 STSong-Light，用户打印预览出现中文缺字。v0.7.1 改用 Noto Sans CJK SC 字形轮廓，所有文字为 PDF 中的矢量路径，不依赖终端安装字体。中文物品／部件、贴装位置、品牌、库房与警示均为必印字段。禁止删减中文或回退到未嵌入字体。每张准确 50×40 mm，黑框 24 mm，左右镜像，字体大小、字形文件摘要、TTC face index、位置、警示、每张完整文字均以 [配置](T260L-label-profile.json) 为准。编号 100–113 与原 pilot 完全相同。AprilTag 的单个码只编码数字 ID；在已确认站点上下文的离线表中查部件、物理码、属性与变换。勿将 printed PHY 或 NM 误当成码内载荷。

可复刻步骤：在本目录安装 Python 3、ReportLab、Pillow、fontTools、PyMuPDF、NumPy；准备配置所列 Noto Sans CJK SC 两份字体（Noto CJK 官方项目 https://github.com/notofonts/noto-cjk ，OFL；文件 SHA-256 必须匹配）。从 https://github.com/AprilRobotics/apriltag-imgs/tree/master/tag36h11 取得对应 14 张原始 PNG（tag36_11_00100.png 至 tag36_11_00113.png），逐张检查文件 SHA-256。旧 OpenCV 图案与上游 PNG 内部 8×8 模块旋转 180 度一致；保留此方向（不能只凭码值相同就变更位姿语义）。
执行：
```sh
python render_fridge_labels.py T260L-label-profile.json markers FR01.pdf --fonts-dir /usr/share/fonts/opentype/noto
python verify_fridge_labels.py T260L-label-profile.json markers FR01.pdf
```
本版 14 页全量视觉检查及 203/300 DPI 模块中心、静区检查 28/28 通过；本次未运行独立检测器或真机。Library 保存版本的 203 DPI 全页像素与生成原件 14/14 一致。新文件字节摘要在配置 audit.current 保存。渲染侧必须检查字形存在、行宽、相互覆盖及静区。不得把模块一致性检查说成定位或检测器测试。现场按 100% 实际尺寸打印，测量黑框并逐码核验安装后才激活。

物品清单 v0.3.1 保留 A–U，行号不变。顶行键值元数据在既有 A–J 后可追加 K–T：phy_version、nm_version、label_profile_version、tag_family、printer_profile。NM 注册表确认 NM:ECAC 为冷藏冷冻一体冰箱，NM:UDAB 为冰箱门。PHY: COLD／DOOR 分别为制冷设备／门体（实际码为 PHY:COLD 与 PHY:DOOR）。FR01 一行中 D/E 为整机类别，M 列 parts 与 tags 分别绑定对应部件码与分类码，tags 可补充 print_profile_version、print_lines、marker_center_on_label_mm、reference_rotation_deg；后者是相对官方 PNG 的印刷朝向，绝不是实物位姿。label_job 记录配置、PDF 摘要及纸张、已规划和已核验数量。未知实际变换继续为 null。附加字段必须无损维护。已确认目录分类不等于现场物性、安装和动作已验证。

## Current implementation entry — archive v0.4 candidate
Start with README.md section Universal archive contract v0.4 candidate; it supersedes conflicting older inventory guidance while preserving A–U and existing bindings. Read all twelve module mappings, metadata coordinates, readiness gates, lossless capture and batch acceptance before implementation. For printing use T260L-label-profile.json standard and the FR01 fixture renderer/verifier. The renderer currently consumes fixture print_lines and pinned fonts; it is NOT a generic layout solver or allocator. For a new site derive print lines from site/asset/part/config, not copy BSVT literals. Preserve existing label orientation and physical transform semantics. Do not activate from a PDF or spreadsheet alone. Release requires executable schema/import/export/allocator/general renderer, independent detector, cross-site isolation and field verification; these are pending. Keep public templates separate from private site inventories. Existing FR01 PDF remains unchanged. New contributors must record test evidence and immutable version hashes, and update these same canonical files rather than create competing standards.
