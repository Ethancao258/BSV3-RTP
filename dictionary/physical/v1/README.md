# PHY 1.0.0｜统一物理词典

2026-12-19 · DEAA、BDAA、BDAB、BDAC、BDAD、DEAB。本版定义机器、人和程序共享的类型与观测接口。没有商品依赖，没有扫码签发权，没有动作授权。RTP-DICT V3.2 继续标识研发工作。

## 1　只固定对象类别、身份规则和观测语法

- **瓶体一律 PHY:BOTL**。预调瓶、酒瓶、药用包装瓶是标签或用途。独立瓶盖 PHY:CAPS、泵体 PHY:PUMP、瓶内物质份 PHY:MATT、冷藏格位 PHY:SLOT 各自建档。组合装置可拆分出有独立操作或维护需求的部件。同一个实例在同一版本仅有一个主类型；有歧义时留待审核，不自动取首项。
- 四字母是显式登记的助记码，四级路径仅用于浏览，不能按字母位置推断业务或物性。大小、圆方、颜色、软硬、品牌、容量与位置变化不触发新类型。若两对象不能用同一实体边界表达，或有持续不同的组成、接口和使用方式，附反例申请新类型。禁止把可量化变体逐个发号。
- 人读中文短名和原标记。机器接收不透明的实物 ID。实体键为 issuer 加 subject，发行方须保证该二元组跨站点永久唯一；site 是本次授权站点，移店改上下文不改身份。旧系统若仅保证店内唯一，在发行域加入原始站点，迁移不得改变原始域。ref.revision 是绑定修订号。二维码解析交还原有签发系统，不改原码。一个类别可以有无限多个实例。扫描具体资产标签才能定位实例，只有产品标签时不能自行生成瓶身身份。
- 主记录不放 SKU。商业系统可独立保存 (asset_ref, fill_id, material_ref, stock_lot_ref, effective_from, effective_to)。同瓶换液终止旧边、新建灌装关系，重验总重、抓持条件与卫生状态。同品换袋可指向 PHY:BAGS。名称与旧 NM 用途码只查候选，不能用于动作。不得把类别码当唯一实物码。
- 当前只为具备有效上游身份的实体出具 ref。无身份的视觉检测保留短期 track_id，不调 scan，不自动晋升为资产。未分类记录使用外部待核队列，不发万能类型。

## 2　视觉、力学、状态分层

|层|记录|解释|
|---|---|---|
|类型|type、version|以 types.tsv 为唯一类别来源|
|实体|issuer、subject、site、revision|原权威系统显式绑定|
|部件与归属|part_of、inside、on、home|由位置系统维护，有效期和来源独立，禁止父级成环|
|几何|section、width_mm、depth_mm、height_mm、pose|图像只代表当前观测。位姿必须有 frame，右手系 xyz 米、四元数 xyzw。相机内参、外参和变换版本由协议指明|
|物性|material、wall_response、fragility、static_friction|分别登记材质、壁体变形响应、易损性和接触副摩擦。不可从几何直接推断|
|现场状态|mass_g、surface、phase、temperature_C|质量用克，温度用摄氏度。湿润、结霜和换液会使旧上下文失效|
|证据|event、zone、context、at_ms、until_ms、source、method、protocol|UTC 毫秒，生效区间左闭右开。来源和方法必须真实，测量协议在本机可信表解析，设备、误差、校准、载荷条件需可回查|

**软硬是有条件的观测。** wall_response 表示指定部位在指定试验条件下的等效响应，枚举 rigid、compliant、flexible。未测时缺省，不能以 rigid 兜底。它与材料硬度、表面压强、破裂上限彼此独立。只有经审核夹具记录可提供本枚举。protocol 应固定作用部位、方向、接触面、载荷区间、速度、液位、封口、温度、判据和不确定度。force_N、deflection_mm 可保存同一测试点的正值，完整曲线另存。不得按一次读数推算安全夹力。协议不同不可横比，玻璃也可能刚而易碎。

**上下文隔离。** zone 例如瓶身、瓶颈。context 指系统核验过的当前条件版本。换夹爪、移动、换液、湿润、形变等触发相关上下文失效。单次 review 只比对同一实体、同一部位、同一条件窗口。当前参考实现保守拒绝冲突，按使用目的分别建立窗口。上游须预先完成身份鉴权、时钟同步、新鲜度、授权、快照撤销与协议核验。外部设备不得自行延长有效期。不得以字符串存在作为可信证明。

## 3　厂商无关读取与拒绝

在本目录执行，Python 3.10+，只用标准库。

~~~sh
python3 physical.py
python3 physical.py 预调瓶
python3 physical.py --export > /tmp/phy-v1.json
python3 physical.py --sample
python3 test_phy.py
~~~

其他语言可直接读取 UTF-8 TSV 并按 wire.schema.json 校验 JSON，再执行同样的时间、主体、上下文、冲突和四元数校验。JSON Schema 无法独立覆盖跨字段条件。sample.json 仅用合成观测。适配层要把厂商单位和坐标转换写入协议记录；缺少可验证变换或只有未标定原始值时，不生成物理量。

1. 启动时 verify()，对照受信任提交保存的 lock.json 摘要。dictionary() 加载类别。candidates() 只负责人工检索。旧 NM 的 796 个词保留在 legacy.tsv 的单向外部候选表，空白表示不裁决。sectors.tsv 给出额外案例。核心不依赖两张对照表的任何业务字段。
2. scan(rows,site,issuer,token,now) 对已鉴权的本地有效快照做精确匹配。每行包含 ref、token、start_ms、until_ms、active。标识不做大小写折叠，重复、过期、跨域、撤销抛出 ValueError，调用方转人工。复印码仅凭一次扫码无法识破。
3. review(**packet) 不读 SKU。required 由可信任务适配器给定，不能由传感器自行缩减。未知属性、错单位键、跨版本、过期或冲突返回 HOLD，缺必需属性返回 INCOMPLETE，齐全仅返回 OBSERVATIONS_ONLY。任何结果 action_allowed 均为 false。设备接入仍需独立校准和动作验收。
4. 单独保存版本化历史事实，不覆盖旧观测。补正使用新 event 并标明替代关系。正式事件账本负责跨批去重，本实现只在单次窗口去重。禁止直接将无可信来源的输入喂给执行器。

## 4　冻结与后续迭代

本目录不可就地改义。校验固定八份文件的 LF 规范化 SHA-256，仓库校验脚本另钉住清单摘要。小版本在相邻新目录提交，包含旧 ID 全量、差异、别名、废弃与后继、迁移测试和独立审核。旧版按原提交保留。冲突编号不得覆盖或复用。向后不兼容时升级主版本，超出共同能力时返回未知。摘要校验不代替可信发行和分支权限。

实测先用两只同形空塑料瓶、同瓶换内容、圆方瓶对照、同形异壁对照和冷凝前后；人工与机器独立记录真值，错认、未测默认刚性、过期被采用任一出现即停。先证明身份和观测，随后按 #7 办理硬件验收。医药仅涉及密封外包装与物流载具，不识别药品真伪、成分或适用性。

## 5　依据

- [Stanford BEHAVIOR](https://behavior.stanford.edu/getting_started/important_concepts.html) 区分物件、物质和任务。
- [YCB](https://arxiv.org/abs/1502.03143) 以多样实物检验操作泛化，形状与质量保留为观测维度。
- [SOSA/SSN](https://www.w3.org/TR/vocab-ssn/) 借鉴观测对象、方法和时间的分离。
- [ECLASS](https://eclass.eu/support/faq) 四级目录和属性分离。
- [GS1](https://ref.gs1.org/standards/global-traceability/) 资产标识与追溯关系分开。未复制外部词库、数据集或模型，不宣称通过外部标准认证。
