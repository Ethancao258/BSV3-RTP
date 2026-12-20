# BSV3-RTP

## 唯一物理世界词典入口

所有外部程序与后续物品研发先读取 [dictionary/README.md](dictionary/README.md)，由该入口发现冻结 NM、PHY、joint、scene 及完整目录。不得另建竞争词典。

BSV3 Robotics Technology Tree and Research Platform

## [物品分类与场景记忆 1.0](dictionary/scene/v1/README.md)

跨场景分类先读此规则。全局双词典保留全部候选，本地记录只排序，当前用途、实见位置和已核验外观分开更新。仅离线证据层已验证。

## [双词典统一入口 · NM + PHY](dictionary/joint/v1/README.md)

[四段概念码 NM 1.0.0](research/workspace/DEAA/nm-dict/v1/README.md) 与 PHY 1.0.0 并用。新接入先读 joint.py，无需改旧码。NM 决定概念与用途候选，PHY 描述实体及其有证据的物性，实例绑定独立核验。

### 物理词典 PHY 1.0.0

[接入规则](dictionary/physical/v1/README.md) · [90 个物理类型](dictionary/physical/v1/types.tsv) · [机器接口](dictionary/physical/v1/wire.schema.json) · [样例](dictionary/physical/v1/sample.json) · [冻结清单](dictionary/physical/v1/lock.json)

物理对象研究需显式标注两套版本及未确认字段。瓶体统一使用 PHY:BOTL。圆方、尺寸是观测，壁体响应是带条件的独立证据。原 NM 用途、SKU、实物身份、位置、标签和 RTP 研发任务分别维护。不得由类别自动授权动作。

## 研发协作入口

- [团队协作手册（中文）](docs/TEAM_HANDBOOK.md)
- [AI协作规则](AGENTS.md)
- [V3.2永久科技树索引](dictionary/public-v3.2-index.json)
- [历史恢复清单](research/restore-manifest.json)
- [上游技术目录](research/upstream-catalog.json)
- [增量记录模板](research/templates/contribution.json)

历史恢复状态：PARTIAL_RESTORE。382永久ID已恢复，历史证据、扩展候选与原代码仍须恢复。所有贡献先读手册并在独立分支/PR中提交，运行 `python3 scripts/validate_rtp.py`。不要直接改动main的冻结词典。结构检查不代表物理或安全验收。
