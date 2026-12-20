# BSV3-RTP 统一研究协作规则

## 唯一物理世界词典入口

所有外部程序与后续物品研发先读取 [dictionary/README.md](dictionary/README.md)，由该入口发现冻结 NM、PHY、joint、scene 及完整目录。不得另建竞争词典。


状态：PARTIAL_RESTORE。原RTP-DICT V3.2冻结；公开索引已读回验证382永久ID/54组/25域/4根。历史证据和扩展候选待原件恢复，不得把公开索引当完整历史库。

## 源码优先，拼图先于融合
- 第一优先：宇树（Unitree Robotics）原厂RobotSkills、SDK2、SDK2 Python、ROS2、MuJoCo等实际支持的机型与功能。按原厂示例和接口调用，不重写已有功能；原厂示范依赖云模型时不得当离线能力。
- 第二优先：现有工业物流、标签、视觉、感知、执行协议及高质量源码。Amazon公开研究、ARMBench等可作为参考/对照，不能声称获得Amazon内部生产源码。二维码、AprilTag、原生视觉、库存事件各负责不同功能。
- 任何路线先查原厂、论文、源码、公开协议及可复现测试；选择最适合真实任务的成熟方案。记录精确版本、commit、依赖、许可、测试环境、实际结果、失败；允许在许可允许范围内直接复用、fork、薄适配。受限资料可登记，不未经授权复制或部署。没有现成可用方案才做最小缺口实现。
- 每块拼图建立独立接口/单位/坐标/状态/前后置/错误/测试；完成复现才进入集成候选。组合时进行跨节点契约、资源互斥、状态失效与安全回归。不得仅因为开源项目存在就升级成熟度。
- 三主线：实物身份/空间标签、复用视觉、复用整机动作。离线本地依赖与独立结果验证贯穿。未验证的真实机械臂、移动、食品操作不执行；急停及安全控制独立。

## 多聊天和每小时任务协作
- 所有研究先读取远端HEAD、dictionary/public-v3.2-index.json、research/restore-manifest.json、research/upstream-catalog.json与恢复后的原历史。禁止建立竞争主树或重号。
- 每个聊天使用独立分支及PR；每轮按永久ID追加候选/证据/测试记录，唯一增量ID与源commit；不得强推或覆盖并行结果。原件恢复优先，出现冲突并行保留、比较、独立复核。
- 证据等级R0–R8以实测区分。历史统计与当前远端实测分别列；每小时汇报新增节点、失败、实际commit/PR和待同步缺口。公开仓库仅发布获授权、脱敏技术内容，不公开内部SOP、真实库存配方、凭据、个人信息或受限源码。

## 增量提交基础设施

所有人及AI先阅读 [docs/TEAM_HANDBOOK.md](docs/TEAM_HANDBOOK.md)，遵循 [contracts/contribution.schema.json](contracts/contribution.schema.json) 与 [research/templates/contribution.json](research/templates/contribution.json)，每条记录保存到 research/contributions/<NODE>/<RECORD>.json，代码独立于记录。运行 python3 scripts/validate_rtp.py，报告实测结果及PR/commit。历史记录不得覆盖；原词典不得变更。CI结构通过不代表实体或独立验收。管理员尚须实际配置分支保护及真实CODEOWNERS。

## 通用物理对象契约

所有涉及物品、物质、空间、人机扫描的研究先读 dictionary/physical/v1/README.md 与 lock.json。引用 PHY: 四字母类型与版本，另存权威实例 ID。禁止从几何推定软硬或用商品键替代实物。对照表仅供检索。既有 RTP-DICT 不变。新增类型须先举无法以属性表达的反例，在独立新版本增量发布并保留旧版。执行 python3 dictionary/physical/v1/test_phy.py 和 python3 scripts/validate_rtp.py。

## 统一入口 DEAA

物品接入先读 dictionary/joint/v1/README.md。NM 1.0.0 四级概念码与 PHY 1.0.0 并行保留。按实例与修订关联，缺失或冲突禁止猜测。新版本增量发布，禁止覆盖冻结版。另跑 python3 research/workspace/DEAA/nm-dict/v1/test_nm.py 和 python3 dictionary/joint/v1/test_joint.py。

涉及跨场景候选排序、错放、外观迭代和场景记忆时，先读 dictionary/scene/v1/README.md。保留原 joint 身份核验。禁止把观察写成标准位，禁止用模型自身输出自证训练标签。追加验证 python3 dictionary/scene/v1/test_scene.py。
