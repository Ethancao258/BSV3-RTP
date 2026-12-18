# BSV3-RTP
BSV3 Robotics Technology Tree and Research Platform

## 研发协作入口

- [团队协作手册（中文）](docs/TEAM_HANDBOOK.md)
- [AI协作规则](AGENTS.md)
- [V3.2永久科技树索引](dictionary/public-v3.2-index.json)
- [历史恢复清单](research/restore-manifest.json)
- [上游技术目录](research/upstream-catalog.json)
- [增量记录模板](research/templates/contribution.json)

历史恢复状态：PARTIAL_RESTORE。382永久ID已恢复，历史证据、扩展候选与原代码仍须恢复。所有贡献先读手册并在独立分支/PR中提交，运行 `python3 scripts/validate_rtp.py`。不要直接改动main的冻结词典。结构检查不代表物理或安全验收。

## 实物空间词典 · 新程序接入

[读 NM 1.0.0 规则、接口和复现说明](research/workspace/DEAA/nm-dict/v1/README.md) · [通用词条](research/workspace/DEAA/nm-dict/v1/registry.txt) · [程序示例](research/workspace/DEAA/nm-dict/v1/example.json)

涉及食品、器具、设备或储位的研发先复用 NM 概念号和版本，再引用权威系统的实例、位置和批次键。研发任务继续使用 RTP-DICT V3.2。禁止按名称自动签发、合并身份或授权运动。公开仓库不提交门店私有映射。
