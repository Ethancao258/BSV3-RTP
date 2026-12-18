# DEAA | 四级目录与动态实物关系 · 候选 0.1

适用 #7 第一项。#11 WP0–3 的局部实现，供 #12 绑定检查前使用。保留冻结 RTP-DICT V3.2 和所有既有业务编码。无真实台账、没有扫码签发权，不控制设备。

## 决策

- 现场使用四级目录和短名称。数据库主键为词典域加稳定 ID，四字母是受控索引。RTP:ABCD 与 UAT:ABCD 不自动等价。无来源的裸分类码只能发起查询。物品分类、研发节点可以多对多。分类变动保留旧路径和生效期，永不靠截短编号推断唯一父级。
- 主记录由原系统持有。实例是 asset_id，物料是 product_id，批次是 lot_id，每次装瓶另有 fill_id，多个瓶可以来自同一 lot。每瓶至多一个有效灌装，测试只允许整瓶更换。混批、续杯、分装需另记投入产出，暂不支持。标签 label_id 有发行、撤销与有效期，绝不等于内容物。不得从瓶型推测液体。位置通过有时效的单一直接父边生成路径，禁止成环。配套、默认归位、观测位置、实测位姿分列。
- 实例不随换位重编。容器移位后重算下属路径并使旧位姿失效。BEHAVIOR 的类别和能力仅供候选检索。各映射保存外部版本、关系、方向、出处和审核者。RTP:BABA 覆盖可重复使用容器，范围宽于 water_bottle.n.01。BAAD 为水类，water.n.06 不保证适饮。BABB 玻璃杯和 BABD 工具不能共用抓取参数。Inside 与 OnTop 分开；坐在瓶座上的瓶子现场确认承托前只记占位，不猜 Inside。
- 运行前置为有效发行、任务版本、实物、灌装、储位、未过期观测和无冲突。未知默认复核。期望目标是独立复秤加归位核查。此处只实现离线三联比对，不能直接输出动作许可。DEAB 管观测、CAAC 管拒识、DDAE 查归位、DDAB 验量。正式接口仍需验签、撤销表、独立占位复核、并发版本控制和硬件保护。

## 活页规则

发布清单记录字典版本、父版、每页 ID、修订号、内容摘要、生效时间、作者与复核者。门店提案 → 总部复核 → 离线校验 → 冻结清单 → 原子切换。任务钉住旧版，安全撤销即时生效；断网超期停用。回滚用新版本恢复旧内容，不能复活已撤销的标签。名称修正保留 ID；意义改变、拆分、合并发新 ID，旧页停用，保留多向后继与历史事件。歧义映射不得自动迁移。首版 JS 演示单页新增、单一替换与退役，不实现正式发布。

## 复现

Node 24.24.0，在本目录执行 node test.js。结果见 results.txt。输入为合成数据。S1/B1/F1 和 S2/B2/F2 为固定基准，B1 换液后只匹配 F3。60 秒是测试窗口，不是设备安全参数。路径解析器只读，不能证明未加载设备上的最新位置。固定测试码可复制，单次读码无法识别全部克隆。无真实实测。

## 对标与复用边界

1. [Stanford BEHAVIOR](https://behavior.stanford.edu/getting_started/important_concepts.html) 任务初始与目标条件、对象和物质。[实例](https://behavior.stanford.edu/knowledgebase/synsets/water_bottle.n.01.html)。不引入仿真器或受限资产。
2. [德国 ECLASS](https://eclass.eu/support/faq) 四级分类与描述属性分离。仅借结构，不复制授权词库。
3. [GS1 EPCIS](https://ref.gs1.org/standards/epcis/2.0.0/) 对照事件时间、地点与对象，保留业务权威；不声称符合 GS1。
4. [AAS](https://industrialdigitaltwin.io/aas-specifications/IDTA-01002/v3.1.1/http-rest-api/http-rest-api.html) 区分资产标识与语义标识，暂缓部署服务。
5. [SKOS](https://www.w3.org/TR/skos-reference/) 区分近似、上下位、精确；[SNOMED CT](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-editorial-guide/readme/authoring/general-modeling/changes-to-components) 借鉴停用和历史关联。不复制第三方词库。
