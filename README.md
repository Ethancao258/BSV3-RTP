# BSV3-RTP
BSV3 Robotics Technology Tree and Research Platform

## 统一物理词典 PHY 1.0.0

[接入规则](dictionary/physical/v1/README.md) · [90 个物理类型](dictionary/physical/v1/types.tsv) · [机器接口](dictionary/physical/v1/wire.schema.json) · [样例](dictionary/physical/v1/sample.json) · [冻结清单](dictionary/physical/v1/lock.json)

所有物理对象研究先引用 PHY 类型与版本。瓶体统一使用 PHY:BOTL。圆方、尺寸是观测，壁体响应是带条件的独立证据。原 NM 用途、SKU、实物身份、位置、标签和 RTP 研发任务分别维护。不得由类别自动授权动作。

## 研发协作入口

- [团队协作手册（中文）](docs/TEAM_HANDBOOK.md)
- [AI协作规则](AGENTS.md)
- [V3.2永久科技树索引](dictionary/public-v3.2-index.json)
- [历史恢复清单](research/restore-manifest.json)
- [上游技术目录](research/upstream-catalog.json)
- [增量记录模板](research/templates/contribution.json)

历史恢复状态：PARTIAL_RESTORE。382永久ID已恢复，历史证据、扩展候选与原代码仍须恢复。所有贡献先读手册并在独立分支/PR中提交，运行 `python3 scripts/validate_rtp.py`。不要直接改动main的冻结词典。结构检查不代表物理或安全验收。
