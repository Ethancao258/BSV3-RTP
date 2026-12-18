# NINEMELD 统一读取接口 v1.0.0

[四级概念 NM](../../../research/workspace/DEAA/nm-dict/v1/README.md) · [物理类型与观测 PHY](../../physical/v1/README.md) · [双码实例](demo.json)

**一个入口，两本独立词典，一件实物一份当前记录。** NM 1.0.0 与 PHY 1.0.0 分别固定版本，保留旧 ID。业务键、配方、灌装批次和位置在外部管理。RTP 只标研发节点。

## 人读短码，程序读字段

展示可写 NM:VBAB · PHY:BOTL。不要解析拼接字符串或改印标签。前三字母 VBA 在当前注册表定位容器 / 瓶桶 / 瓶器，第四位 B 为预调瓶。通过注册表回读路径，不按单个字母猜含义。仅识别到瓶体时保留 14 个候选，包括喷雾瓶。14 是词表计数，不是用途概率。视觉不确认内容物。

- **检索**。query('NM:VBA') 按登记块查，query('预调瓶') 按词查，query('PHY:BOTL') 反查。legacy.tsv 仅提供候选。旧物料码、SKU、配方标签不可充当唯一瓶号。
- **扫码**。外部扫描器解码后，以站点、签发方和原始令牌在可信离线快照查找唯一有效实例。按相同实例、版本和有效期取一个已核准的当前用途。任务指定 expected_nm 时必须完全匹配。标签只作索引，不能直接信任码内的属性。复制标签、离线撤销和时钟可信度需在接入端处理。跨店移交保留签发方与实例号，更新站点与版本。
- **物性**。以实例、修订号、部位、条件、协议和时间窗口读取证据。相同双码下，玻璃可触发易碎复核，聚合物可刚可柔。湿润需复核滑移。换液、改用途或换夹具要使旧条件失效。换瓶新建实例。属性以 PHY 的单位和枚举为准，不以类型推断安全力。新材质暂用 other 并于外部保留材料凭证。
- **处理**。HOLD 表示冲突、过期、未知绑定或非法输入，停止自动处理并转人工。INCOMPLETE 缺证据或尚无对应任务规则。OBSERVATIONS_ONLY 只返回已核对的观察项。flags 为复核提示。三个状态始终 action_allowed=false。疑似破损应独立停机、隔离受影响区域与物料，按现场破损规程人工确认后另行复位。接口不感知碎裂，不执行清理。
- **迁移**。旧码可检索。无唯一实例绑定的标签保留为用途提示，不进入动作链。每次只送入一个目标窗口的 events。上游负责身份鉴权、签名、来源、校准、撤销和上下文有效性。异常不能降级为许可。当前只列瓶体观测清单，其他对象可查词，任务清单待逐类验证。

## 扩展与复现

同类新规格先加属性。假设出现宇航钛合金手套，可先登记 PHY:GLOV 候选，材质 metal，另存合金凭证。不能套用隔热手套。确有独立用途和可验证边界才在 NM 新版登记新词，块满另开块，旧号不回收。若实体边界也变了，另审 PHY 新版。同步发布显式映射并做回归，禁止就地改旧版。

在仓库根目录用 Python 3.10+ 执行，标准库即可。导出 JSON 供其他语言建立本地索引，程序须固定可信提交。演示数据完全合成。

```sh
python3 dictionary/joint/v1/joint.py NM:VBA
python3 dictionary/joint/v1/joint.py PHY:BOTL
python3 dictionary/joint/v1/joint.py --demo
python3 dictionary/joint/v1/joint.py --export > joint.json
python3 dictionary/joint/v1/test_joint.py
python3 scripts/validate_rtp.py
```

门店首轮只读。玻璃、刚性塑料、可变形塑料各一个独立实例，另加同形异用途干扰瓶。每个随机扫描 10 次，核对实例、任务用途与属性来源。另测错店、过期、重复标签、换液旧记录、缺力学证据。误绑定一次即暂停。40 次为流程试验，只有 4 个物理样本，不能外推全行业可靠性。

设计参考 [ECLASS 分类与属性](https://eclass.eu/support/faq)、[W3C 观测模型](https://www.w3.org/TR/vocab-ssn/)、[BEHAVIOR](https://behavior.stanford.edu/getting_started/important_concepts.html)。本项目自定义协议，未获上述组织认证。
