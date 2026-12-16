# BSV1 / P35 标签打印团队｜QR-P3接入命令与契约

目标：保留原打印、标签中文内容、图形、效期计算及真实数据，仅升级机器可读码。新客户发行采用P3候选；不得未经实机和联调即正式锁死生产。旧码继续读。

1. 阅读 contracts/QR-P3.md、contracts/qr-p3.json。以`tools/p3.py`、`tools/p3_label.py`和共同测试为唯一参考。由平台管理分配真实tenant_id；现有UPM产品永久ID若非uint32，用独立稳定映射表关联，不能重命名或自行截断旧码。绝不使用演示租户1作为正式租户。旧标签的原UUID须有权威归属和旧短码映射。
2. P35调用原批次生产/灌装流程，批准配方及真实禁用时刻由服务端计算。先原子持久化并确认本次标签UUID/打印任务幂等；生产记录绑定tenant_id、product_id、asset_id、fill_event_id、batch_id、label_uuid、produced_at、expires_at、status、旧码映射（如有）。原标签与新标签都按真实状态查验。
3. 调用 `from p3_label import render_label`；`token, png = render_label(master, environment='production', tenant_id=authorized_tenant_decimal_string, product_id=approved_product_decimal_string, identity='B1:'+existing_canonical_uuid32, produced_at=unix_seconds, expires_at=unix_seconds, zone=actual_verified_blank_zone, dots=4)`。不得复制示例坐标至真实母版，禁止覆盖文字，保留原T260L输出、100%比例和蓝牙路径。先进行T1/T2/BSVT3隔离测试。白区不足拒绝并保留原方案。重新发行时依既有规则撤销旧标；普通重打不延长效期或新增库存。
4. 新建与原授权网关整合的只读快照导出（不是新建一套生产数据库）：按当前账号的授权租户和门店过滤数据，格式bsv.ar.snapshot.v3；`tools/sign_p3_snapshot.py`为签名适配，私钥在服务端安全位置、每个租户/授权域的公钥由可信配置下发，禁止放到公开GitHub。不能接受任意tenant_id作为权限依据。原B1/P2迁移记录只允许有确切唯一归属和真实legacy_code。客户端仅获取获准范围。
5. 同一实际标签同时在原打印程序、BSV AR手机端和机器人解析器中读回核验；共享 tests/p3-golden.json（固定向量）、tests/test_p3.mjs、tests/test_p3_label.py。独立测试打印4/5dots各10张、真实瓶身和设备、权限及旧码回归。未通过不切生产。将双方实际PR和验收证据写入原共同研发仓库，不自改字符协议。

本文件是明确的开发接入交付，未读取生产P35数据库/实际母版，禁止虚构实际表名、接口或正式租户号；实施人员需据真实代码适配。生产上线需批准。
