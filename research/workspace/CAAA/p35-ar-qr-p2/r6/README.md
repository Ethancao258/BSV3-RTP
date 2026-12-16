# BSV AR R6 / QR-P3 跨企业版

软件候选包，未生产验收。包含可直接本机加载的ZXing-WASM 3.1.4（R5实际CI构建制品恢复、SHA256验证）、实时摄像头PWA、IndexedDB、查过期、配方多目标、杯数换算、FEFO、缓存校验、P3打印桥、P3签名导出、固定测试向量、原B1/P2兼容。协议/生产启用条件见 contracts/QR-P3.md，BSV1接入见 BSV1_HANDOFF.md。完整本地 42 Node +16 Python 测试通过，R6浏览器本地因策略ERR_BLOCKED_BY_ADMINISTRATOR未运行；前代R5真实Chromium模拟视频及断网重开CI通过，不冒充R6或实体手机验收。远端R6需复核实际构建结果。

## 使用
测试：在本目录 `python -m http.server 8080 --bind 127.0.0.1 --directory web`，电脑访问 localhost:8080（摄像头权限）。手机使用经授权的 HTTPS 静态测试站点，先联网加载完整资源和签名快照，开启摄像头，再飞行模式重开。演示二维码位于 tests/demo_labels；示例快照随生成时间变动，过期时 `python tools/make_demo.py` 刷新演示。实际本地站点不可把HTTP局域网地址当安全摄像头来源。生产安装需要真实BSV1服务器授权网关、租户分配、真实产品/批次导出、可信公钥、门店scope和HTTPS，不使用示例数据。配置必须来自可信登录及授权绑定；使用租户独立站点源或经过安全审查的同源部署；浏览器缓存分区不是防恶意同源脚本的安全边界。真实后端/实机尚未联调；无生产端口、密钥或自动写库操作。

## 验证
`bash tools/check_release.sh`（Node22、Python、opencv、qrcode、Pillow、cryptography）；`python tests/browser_e2e.py`（Playwright、模拟摄像头，真实浏览器但不是实际设备）。构建 `bash tools/prepare_vendor.sh` 仅在联网构建机执行；使用精确lock与R5已验证哈希。依赖公开许可见 vendor；上游及完整转授权/NOTICE审查是商业发布门槛。无实测前不宣称产品已上线。旧R5的demo和回归保留于 tests/legacy_fixture，旧协议不作为新客户发行标准。
