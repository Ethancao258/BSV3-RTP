# 外部接入工作流程

1. 从本目录 README 和 manifest 发现冻结版本，固定可信 Git commit；核验 NM manifest、PHY lock 及来源 blob。加载失败停止，不自动切换未知版本。
2. 视觉发现建立临时 track_id，记录多视角及时间；通过 joint.query 查询 NM 或 PHY 候选。仅外观不证明用途、内容物或材质。场景排序不删除全局候选；多个 PHY 假设取并集。
3. 独立核验实物身份、用途和观测证据。扫码必须按原签发协议及有效快照查找；复制标签、换签、断轨须独立复核。未知留待采样，不强行建档。
4. 新实例由授权签发方生成中性身份令牌；打印、贴附、复读、在位核验成功后才登记。现有标签不强制重印。自动硬件流程尚待验证。
5. 按 PHY schema 记录单位、坐标、部位、条件、协议、来源、有效期；未知不填零。几何和物性独立；换液、湿润、夹具变化使相关证据失效。
6. 按 scene 事件契约维护 REGISTER、SIGHT、LEARN、FORGET、USE、REFILL、RETIRE；实见位置不覆盖标准位置，模型猜测不自证训练标签，客户数据隔离。上游负责鉴权、撤销、时钟及事务。
7. 任务执行前独立核验物料、卫生、力学、设备能力与安全条件。HOLD/INCOMPLETE/OBSERVATIONS_ONLY 均不授权动作。真实控制、急停与结果验证由独立适配层负责。
8. 执行回归：python3 research/workspace/DEAA/nm-dict/v1/test_nm.py；python3 dictionary/physical/v1/test_phy.py；python3 dictionary/joint/v1/test_joint.py；python3 dictionary/scene/v1/test_scene.py；python3 scripts/validate_rtp.py。
9. 实店先只读：换位、换液、换标、重复码、过期、同形异用、供应商换瓶。任何危险误绑定立即暂停。软件测试不等于实体通过。

参考实现：Python 3.10+ 标准库。其他语言可读取 catalog.json（其中两个 TSV 字段须按表头解析），或运行 joint.py --export 获取完整属性及候选数据，运行 scene/v1/export.py 获取轻量索引。不得把 catalog 当成实时资产库。
