# BSV AR｜预调物料视觉助手 R5

完整应用源码交付，待依赖构建及现场验收。不是生产上线证明。继承 QR-P2 候选协议，不更改 BSV1 生产数据、旧 P35 母版或永久编号。

## 员工使用
可信 HTTPS 下打开网页、安装到主屏幕，首次联网完成授权同步及本地解码资源缓存。点击开启摄像头，查过期或找物料；连续画面中同时显示当前可见标签位置。红色隔离，黄色复核，绿色仅指缓存中效期/登记匹配，绝非食品安全放行。配方找料支持 1–20 杯总量；同款优先选择效期最早的合格候选，备选不重复剂量。未知/过期/禁用不计匹配。相机权限、补光依赖设备能力。不录制或上传视频。离线缓存超过有效时间，不再把批次状态或配方剂量当成当前有效。退出前清除本地业务数据并完成 BSV1 账号退出。

## 构建与测试
Python 3.11+、Node 22+、npm，联网构建机：
```
python -m pip install qrcode Pillow cryptography opencv-python-headless numpy playwright
bash tools/prepare_vendor.sh
python tools/make_demo.py
bash tools/check_release.sh
python -m playwright install chromium
python tests/browser_e2e.py
```
必须执行构建脚本，检查本地 JS/WASM 与 SHA256、npm 锁文件、许可证；构建失败不得发布。员工手机不需再下载第三方 CDN。仓库分支 CI 构建产物必须实际核验成功才能用于部署。本地包不含尚未取得的 WASM；原生 BarcodeDetector 仅是支持设备的备选，不替代完整离线验收。`tests/browser_e2e.py` 用模拟视频检查实际浏览器连续三码、过期、配方杯数、持久缓存及模拟断网重开，不是手机真机试验。生成演示标签 T2，只用于测试；每次重新生成演示快照要清理旧缓存、重新安装对应缓存资源。演示数据有时间窗口。

## BSV1 接入
使用 `contracts/QR-P2.md`、`qr-p2.json`，先核对真实 P35 发行/批次/配方字段和已批准产品码。服务端在既有授权链中提供门店范围最小字段快照。`tools/sign_snapshot.py` 对已授权导出进行字段白名单签名（不读取生产库，不负责 HTTP 身份认证），签名私钥仅由服务端持有、不得放入网页目录或 Git。`web/config.mjs` 替换为真实门店环境/同源快照 URL/预置可信公钥；各门店须隔离安装作用域，核验实际鉴权、权限失效、退出清理、密钥轮换及撤销延迟。禁止把私密配方、真实数据或凭据提交公开仓库。IndexedDB 在同一事务比较修订版本和提交新快照，防止正常应用内回滚；不能防用户清除/篡改本地存储或恶意设备，不能当可信硬件时钟。新 B2 不替代现有 B1；正式签发前实机测量 P35 原白区，不覆盖旧文案，核验扫码性能。

## 宇树接入
复用 contracts 和 `web/protocol.mjs` 解析业务状态，按实际原厂相机接口做本地解码及当前帧像素角点输出。二维角点不等于三维姿态，不授权抓取或食品使用。iOS 参考 ScannerBridge 尚未编译为原生 app；Android/宇树实际设备驱动未集成。

## 实际验证与缺口
本地 Node 29/29（含 R4 原有25、4个新增版本检查），Python 9/9（6打印、3签名），JS语法通过。实际浏览器模拟尝试返回 ERR_BLOCKED_BY_ADMINISTRATOR。容器无外网DNS，WASM 未取得；如 CI 成功则以对应 CI 日志及制品为准。未访问真实生产 BSV1、未真实打印、未 iPhone/Android 飞行模式实测、未独立验收。正式生产仍 NO-GO，隔离测试包可使用。不能将开发包称为已通过全门禁产品。
