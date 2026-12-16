# BSV1 → BSV AR：真实源绑定与只读投影（R10）

继承 QR-P3 3.0.0 和 DP-3.0.1，客户端及打印端线协议完全不变。此增量仅补齐服务端字段适配，不建新业务主库、不部署或修改生产。不把源码、历史盘点当成今天的实时数据。

## 现有事实源与绑定

已读取 BSV ALL 私有仓库的 README、AGENTS、config/data-ownership.json、domains/catalog/README.md、domains/production/README.md。所有权：catalog 管理 product_id、material_id、recipe_version、publication_id；production 管理 batch_id、label_id；organization 管理 store_id；identity_access 管理授权；inventory 管理 stock_lot_id、stock_movement_id。集团已登记的 tenant_id 归 partnership；AR 的 uint64 企业编号应复用其经批准的映射，不自行分配。同一企业中不同域的原始键不能只因字符串相同而混为同一物料。

历史服务器盘点（2026-12-08）记载 catalog.product、catalog.material、catalog.semifinished、catalog.recipe_step、catalog.knowledge_recipe_head/revision、catalog.knowledge_location_*、supply.central_batch、supply.central_print、supply.stock_lot 等；其中部分表当时尚未导入或为空，不能假设已具备当前批准配方、标签发行及位置事实。实时表列、发布记录、发行路径、归属、门店资格、撤销状态、实际数据和现时可用性未查询到。不要将该盘点复制成新数据库或编写未经核实的真实生产SQL。公开仓库只保留通用域契约及合成测试，不上传实际商业数据、原配方、服务器路径或凭据。

| AR输出字段 | 现有权威来源逻辑 | 映射原则 |
|---|---|---|
| tenant_id / scope | partnership + organization + identity_access | 由已认证授权网关确定，禁止客户端自报 |
| products[].code | P35既有永久数字映射 | 首先识别实际可贴标物料，区别成品商品、原料、预调；保持 QR-P3 既定代码 |
| products[].name | catalog 已批准物料发布 | 名称只展示，禁止用于ID自动认领 |
| records[] | production/P35 发行、灌装、批次 + inventory/quality 状态 | 真实标签身份与同一瓶内容物及时间，未知批次不默认正常 |
| recipes[] | catalog 当前已批准发布的制作路径 | 成品ID仅用于服务端选择正确配方；耗用项通过实际物料永久映射转换；禁止草案、未发布配方、隐式单位换算 |
| revision / time | 已授权范围内的服务端快照发行 | 单调新版本；同一版本原始字节不变；时间窗续签也必须新版本 |

## 接入方法

1. BSV1 运行侧在已授权事务/一致性读取中获取上述域的真实记录，按门店权限过滤，使用现有正式映射；真实字段、单位、审批标志和发布版本由源负责人确认。原始标识存在跨域别名时，必须先由 catalog/P35 权威映射收敛到同一可贴标对象，适配器不猜测。仅导出应进入该授权范围的物料和当前已批准路径，不把全量历史草案混入。缺少关键字段时不生成伪记录、不签发新包。
2. 在同一授权读取结果构造 normalized source：`tenant_id`, `scope`, `complete`（完整授权投影）, `source_revision`（内部快照证据）, `bindings[]`, `objects[]`, `labels[]`, `recipes[]`。所有行由网关加盖已核实的 tenant/scope（这是服务端内部 DTO，不接受客户端上传）；源键 `(source_kind, source_id)`，kind=material/semifinished/product；bindings 包含已批准 `product_code`；objects 包含 `approved`, `labelable`, `name`；labels 包含 `issued` 及 DP-3 所需真实字段；recipes 包含 `id`, `name`, `version`, `finished_product_id`, `preparation_path`, `approved`, `released`, `complete`, `ingredients`（源键、amount、unit）。配方 id 表示独立获批制作路径，若全配方及预调路径均有效，使用独立稳定ID及清楚名称，不自动选择其中之一。source_revision 和映射源键只用于服务端审计，不发给手机。
3. `tools/bsv1_projection.py` 的 `export_signed(source, auth, revision=..., generated_at=..., valid_until=..., now=..., private_key=...)` 在授权网关内部调用；auth 必须从实际认证会话构造，绝非鉴权实现。签名模块验证字段及权限范围形状，不能证明源真实性。返回 `(envelope,audit)`；将 audit 留在私有服务端，保存原始已签发包与版本作为不可变发布记录。持久化版本/并发/事务/密钥/真实权限由原系统负责。
4. 将 envelope 通过原 DP-3 的授权 HTTPS 路由或 `.bsvdata` 文件传输；员工端不改变二维码、不需要重装。所有扫码/查找仍本地运行。网络同步失败保留尚有效的旧快照；越过缓存窗口仅核对印刷效期。文件签名不能代替设备授权。不得使用公开顾客酒单代替实际批准配方或标签发行记录。
5. 同时核对实际 P35 标签记录的 UUID、产品映射及时间；按现有 ID 所有权注册表确认任何必要映射迁移，禁止第二张独立业务主表。若源端查到真实可读位置，可另行批准可选位置扩展，不能直接把历史位置当当前定位；本增量不改变 v3 数据包字段。

## 验证

`python -m unittest discover -s tests -v`（仅此独立桥接包，依赖 cryptography）。本轮 15 个合成测试覆盖跨域同键区分、不同租户/门店拒绝、未审批路径、缺失映射、签名读回、敏感字段剔除等。不包括真实数据库查询、生产服务器接口、身份认证、实际P35标签或手机实测。R9 原始应用远程工作流 49900831860 已通过；R10 桥接没有修改该客户端。需要真实生产只读接口接入和现场验收才可上线。
