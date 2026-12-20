# NINEMELD 统一物理世界词典｜唯一接入入口

本目录是所有机器人、人工扫描、商品/资产/库存软件及 AI 研发的统一发现入口。不是第三本词典。NM 1.0.0、PHY 1.0.0、joint v1、scene v1 原文件保持冻结。

## 完整数据与程序
- [完整基础目录 JSON](catalog.json)：796 个 NM 概念（含路径、别名、场景、模板及研发候选）、90 个 PHY 类型原始 TSV、796 行候选映射原始 TSV。为方便跨语言读取的派生目录，不替代原始校验器。
- [来源清单](manifest.json)：原文件路径与 Git blob SHA；不是签名。生产固定经审核的 commit，禁止自动跟随 main。
- [NM 完整定义及命名规则](../research/workspace/DEAA/nm-dict/v1/README.md) · [原始注册表](../research/workspace/DEAA/nm-dict/v1/registry.txt) · [解析器](../research/workspace/DEAA/nm-dict/v1/nmdict.py)
- [PHY 完整定义及观测规则](physical/v1/README.md) · [类型表](physical/v1/types.tsv) · [候选映射](physical/v1/legacy.tsv) · [JSON Schema](physical/v1/wire.schema.json) · [样例](physical/v1/sample.json) · [冻结清单](physical/v1/lock.json)
- [双词典读取与身份核验](joint/v1/README.md) · [参考程序](joint/v1/joint.py)
- [场景记忆及七类事件](scene/v1/README.md) · [参考程序](scene/v1/scene.py) · [轻量查询导出](scene/v1/export.py)
- [接入工作流程](INTEGRATION.md) · [常见物品核对](COVERAGE.md)

## 不可混淆的字段
NM 表达概念及用途候选；PHY 表达物理类型及独立观测；issuer+subject 表达永久实物身份；site 表达授权范围；SKU、批次、灌装、位置、当前用途分别维护。四字母必须带命名空间，前三位为 NM 登记块，末位为登记号，不得从字母推断属性。PHY 四字母是助记码，不是四级路径。形状、品牌、容量、材质变化不自动发新号。玻璃不自动推出安全夹力，塑料不自动推出可挤压。盎司是单位，盎司杯是器具；液量与质量不可直接等同。

## 版本治理
旧号不重用、不覆盖、不静默改义。新增先查别名、规格、用途、状态，确需新概念才通过独立版本及 PR 发布，保留旧版和映射。客户现场数据不进入公开仓库。词典命中、二维码解码、候选排序均不授权动作。当前参考实现不含真实相机、贴标机或机器人控制；实体与安全验收另行进行。
