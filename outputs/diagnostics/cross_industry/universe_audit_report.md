# Stage VIII-1 Cross-Industry Universe Audit

## Scope and outcome blindness

This audit uses taxonomy membership, verified listing/provider metadata, date-only local history coverage, and the frozen independent A-share calendar. It does not calculate or inspect returns, correlations, pair selection, cointegration, spreads, stationarity, signals, or performance.

## Taxonomy source

- Primary inventory source: `data/raw/metadata/taxonomy/company(2).parquet`.
- Available hierarchy: `c1_name` (30 values), `c2_name` (133), and `c3_name` (319). No industry-code columns are present.
- The file contains 2,483 unique `.SH`/`.SZ` security codes with complete C1/C2/C3 labels.
- Provider, taxonomy version, and effective date are not encoded. Membership is a current/static snapshot, not point-in-time.
- Embedded metadata identifies PyArrow 24.0.0 / pandas 3.0.2 serialization, not the taxonomy provider or observation date.
- `company(1)(1).parquet` is a second unexplained snapshot with 1,172 codes; it is not merged because the relationship between snapshots is unknown.

## Frozen technical eligibility rule

The common comparison unit is an exact C3 path. A candidate must have complete listing-date and Sina-provider assessment, at least 80% verified Sina availability, at least six potentially eligible stocks in every complete 2018–2025 formation window under the frozen 95% coverage rule, and therefore at least 15 possible unordered pairs in every window. Six is the mechanical minimum for ranking five other stocks; 15 is C(6,2). These thresholds use no mean-reversion outcome.

## Classification result

- C3 industries inventoried: 319.
- Technically eligible external industries confirmed: 0.
- Eligible pharma development reference: 1.
- Technically insufficient from static size/complete assessment: 167.
- Ambiguous pending metadata/provider assessment: 151.

The absence of a local Sina file is not treated as provider failure. Outside the 63-stock pharma reference, the repository has no verified all-industry listing/provider ledger, so sufficiently large C3 industries remain ambiguous.

## Full C3 inventory

The machine-readable CSV contains exchange composition, listing-date distribution, and per-window assessed/eligible/pair fields for all hierarchy levels. The compact C3 table below reports the requested classification.

| C1 | C2 | C3 | Stocks | SH | SZ | Sina verified | Metadata status | Classification |
|---|---|---|---:|---:|---:|---:|---|---|
| 交通运输 | 公交 | 公交 | 3 | 3 | 0 | 0 | partial | technically_insufficient |
| 交通运输 | 机场 | 机场 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 交通运输 | 港口 | 港口 | 11 | 6 | 5 | 0 | partial | ambiguous_requires_metadata |
| 交通运输 | 物流 | 中间产品及消费品供应链服务 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 交通运输 | 物流 | 仓储物流 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 交通运输 | 物流 | 公路货运 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 交通运输 | 物流 | 原材料供应链服务 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 交通运输 | 物流 | 快递 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 交通运输 | 物流 | 跨境物流 | 4 | 4 | 0 | 0 | partial | technically_insufficient |
| 交通运输 | 航空运输 | 航空运输 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 交通运输 | 航运港口 | 航运 | 11 | 9 | 2 | 0 | partial | ambiguous_requires_metadata |
| 交通运输 | 铁路运输 | 铁路运输 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 交通运输 | 高速公路 | 高速公路 | 15 | 10 | 5 | 0 | partial | ambiguous_requires_metadata |
| 传媒 | 出版 | 大众出版 | 14 | 9 | 5 | 0 | partial | ambiguous_requires_metadata |
| 传媒 | 出版 | 教育出版 | 5 | 4 | 1 | 0 | partial | technically_insufficient |
| 传媒 | 广告营销 | 广告媒体 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 传媒 | 广告营销 | 营销代理 | 17 | 4 | 13 | 0 | partial | ambiguous_requires_metadata |
| 传媒 | 影视院线 | 影视动漫制作 | 14 | 3 | 11 | 0 | partial | ambiguous_requires_metadata |
| 传媒 | 影视院线 | 院线 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 传媒 | 数字媒体 | 其他数字媒体 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 传媒 | 数字媒体 | 图片媒体 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 传媒 | 数字媒体 | 文字媒体 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 传媒 | 数字媒体 | 视频媒体 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 传媒 | 数字媒体 | 门户网站 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 传媒 | 游戏 | 游戏 | 29 | 3 | 26 | 0 | partial | ambiguous_requires_metadata |
| 传媒 | 电视广播 | 电视广播 | 9 | 5 | 4 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 燃气 | 燃气 | 15 | 9 | 6 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 环境治理 | 固废治理 | 16 | 7 | 9 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 环境治理 | 大气治理 | 4 | 0 | 4 | 0 | partial | technically_insufficient |
| 公用事业 | 环境治理 | 水务及水治理 | 19 | 9 | 10 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 环境治理 | 综合环境治理 | 6 | 0 | 6 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 电力 | 光伏发电 | 10 | 5 | 5 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 电力 | 其他能源发电 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 公用事业 | 电力 | 水力发电 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 公用事业 | 电力 | 火力发电 | 16 | 6 | 10 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 电力 | 热力服务 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 电力 | 电能综合服务 | 11 | 8 | 3 | 0 | partial | ambiguous_requires_metadata |
| 公用事业 | 电力 | 风力发电 | 7 | 4 | 3 | 0 | partial | ambiguous_requires_metadata |
| 农林牧渔 | 养殖业 | 其他养殖 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 农林牧渔 | 养殖业 | 生猪养殖 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 农林牧渔 | 养殖业 | 肉鸡养殖 | 6 | 0 | 6 | 0 | partial | ambiguous_requires_metadata |
| 农林牧渔 | 农业综合 | 农业综合 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 农林牧渔 | 农产品加工 | 其他农产品加工 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 农林牧渔 | 农产品加工 | 果蔬加工 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 农林牧渔 | 农产品加工 | 粮油加工 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 农林牧渔 | 动物保健 | 动物保健 | 8 | 6 | 2 | 0 | partial | ambiguous_requires_metadata |
| 农林牧渔 | 林业 | 林业 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 农林牧渔 | 种植业 | 其他种植业 | 2 | 2 | 0 | 0 | partial | technically_insufficient |
| 农林牧渔 | 种植业 | 种子 | 7 | 3 | 4 | 0 | partial | ambiguous_requires_metadata |
| 农林牧渔 | 种植业 | 粮食种植 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 农林牧渔 | 种植业 | 食用菌 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 农林牧渔 | 饲料 | 宠物食品 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 农林牧渔 | 饲料 | 水产养殖 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 农林牧渔 | 饲料 | 海洋捕捞 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 农林牧渔 | 饲料 | 畜禽饲料 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 医药生物 | 中药 | 中药 | 44 | 20 | 24 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 化学制药 | 医药化学制剂 | 63 | 20 | 43 | 59 | complete | eligible_pharma_reference |
| 医药生物 | 化学制药 | 原料药 | 22 | 8 | 14 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医疗器械 | 体外诊断 | 22 | 8 | 14 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医疗器械 | 医疗耗材 | 27 | 15 | 12 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医疗器械 | 医疗设备 | 18 | 5 | 13 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医疗服务 | 其他医疗服务 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 医药生物 | 医疗服务 | 医疗研发外包 | 12 | 6 | 6 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医疗服务 | 医院 | 13 | 2 | 11 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医疗服务 | 诊断服务 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 医药生物 | 医药商业 | 医药流通 | 12 | 4 | 8 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 医药商业 | 线下药店 | 4 | 3 | 1 | 0 | partial | technically_insufficient |
| 医药生物 | 生物制品 | 其他生物制品 | 17 | 8 | 9 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 生物制品 | 疫苗 | 7 | 3 | 4 | 0 | partial | ambiguous_requires_metadata |
| 医药生物 | 生物制品 | 血液制品 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 商贸零售 | 一般零售 | 商业物业经营 | 6 | 2 | 4 | 0 | partial | ambiguous_requires_metadata |
| 商贸零售 | 一般零售 | 多业态零售 | 12 | 10 | 2 | 0 | partial | ambiguous_requires_metadata |
| 商贸零售 | 一般零售 | 百货 | 14 | 7 | 7 | 0 | partial | ambiguous_requires_metadata |
| 商贸零售 | 一般零售 | 超市 | 7 | 3 | 4 | 0 | partial | ambiguous_requires_metadata |
| 商贸零售 | 专业零售 | 专业连锁 | 5 | 0 | 5 | 0 | partial | technically_insufficient |
| 商贸零售 | 互联网电商 | 电商服务 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 商贸零售 | 互联网电商 | 综合电商 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 商贸零售 | 互联网电商 | 跨境电商 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 商贸零售 | 贸易 | 贸易 | 11 | 9 | 2 | 0 | partial | ambiguous_requires_metadata |
| 国防军工 | 军工电子 | 军工电子 | 32 | 8 | 24 | 0 | partial | ambiguous_requires_metadata |
| 国防军工 | 地面兵装 | 地面兵装 | 5 | 2 | 3 | 0 | partial | technically_insufficient |
| 国防军工 | 航天装备 | 航天装备 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 国防军工 | 航海装备 | 航海装备 | 6 | 4 | 2 | 0 | partial | ambiguous_requires_metadata |
| 国防军工 | 航空装备 | 航空装备 | 24 | 6 | 18 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 农化制品 | 磷肥及磷化工 | 6 | 4 | 2 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学制品 | 其他化学制品 | 18 | 6 | 12 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学制品 | 农药 | 13 | 4 | 9 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学制品 | 复合肥 | 5 | 0 | 5 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 有机硅 | 5 | 2 | 3 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 民爆制品 | 8 | 1 | 7 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学制品 | 氟化工 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 氮肥 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 涂料油墨 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 纺织化学制品 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 聚氨酯 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 钾肥 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学制品 | 食品及饲料添加剂 | 11 | 5 | 6 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学原料 | 其他化学原料 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学原料 | 无机盐 | 6 | 5 | 1 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学原料 | 氯碱 | 9 | 5 | 4 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 化学原料 | 煤化工 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学原料 | 纯碱 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 基础化工 | 化学原料 | 钛白粉 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 基础化工 | 化学纤维 | 其他化学纤维 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 基础化工 | 化学纤维 | 氨纶 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学纤维 | 涤纶 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 基础化工 | 化学纤维 | 粘胶 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 化学纤维 | 锦纶 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 基础化工 | 塑料 | 其他塑料制品 | 6 | 2 | 4 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 塑料 | 合成树脂 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 基础化工 | 塑料 | 改性塑料 | 4 | 0 | 4 | 0 | partial | technically_insufficient |
| 基础化工 | 塑料 | 膜材料 | 8 | 2 | 6 | 0 | partial | ambiguous_requires_metadata |
| 基础化工 | 橡胶 | 其他橡胶制品 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 基础化工 | 橡胶 | 炭黑 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 基础化工 | 非金属材料 | 非金属材料 | 4 | 3 | 1 | 0 | partial | technically_insufficient |
| 家用电器 | 其他家电 | 其他家电 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 家用电器 | 厨卫电器 | 卫浴电器 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 家用电器 | 厨卫电器 | 厨房电器 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 家用电器 | 家电零部件 | 家电零部件 | 9 | 2 | 7 | 0 | partial | ambiguous_requires_metadata |
| 家用电器 | 小家电 | 厨房小家电 | 5 | 0 | 5 | 0 | partial | technically_insufficient |
| 家用电器 | 照明设备 | 照明设备 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 家用电器 | 白色家电 | 冰洗 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 家用电器 | 白色家电 | 空调 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 家用电器 | 视听器材 | 彩电 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 家用电器 | 黑色家电 | 其他黑色家电 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 建筑材料 | 其他建材 | 其他建材 | 7 | 0 | 7 | 0 | partial | ambiguous_requires_metadata |
| 建筑材料 | 其他建材 | 管材 | 5 | 0 | 5 | 0 | partial | technically_insufficient |
| 建筑材料 | 其他建材 | 耐火材料 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 建筑材料 | 水泥 | 水泥制品 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 建筑材料 | 水泥制造 | 水泥制造 | 12 | 7 | 5 | 0 | partial | ambiguous_requires_metadata |
| 建筑材料 | 玻璃制造 | 玻璃制造 | 7 | 5 | 2 | 0 | partial | ambiguous_requires_metadata |
| 建筑材料 | 玻璃纤维 | 玻纤制造 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 建筑材料 | 装修建材 | 防水材料 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 建筑装饰 | 专业工程 | 其他专业工程 | 8 | 3 | 5 | 0 | partial | ambiguous_requires_metadata |
| 建筑装饰 | 专业工程 | 化学工程 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 建筑装饰 | 专业工程 | 国际工程 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 建筑装饰 | 专业工程 | 钢结构 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 建筑装饰 | 园林工程 | 园林工程 | 8 | 1 | 7 | 0 | partial | ambiguous_requires_metadata |
| 建筑装饰 | 基础建设 | 基建市政工程 | 13 | 6 | 7 | 0 | partial | ambiguous_requires_metadata |
| 建筑装饰 | 工程咨询服务 | 工程咨询服务 | 7 | 6 | 1 | 0 | partial | ambiguous_requires_metadata |
| 建筑装饰 | 房屋建设 | 房屋建设 | 4 | 3 | 1 | 0 | partial | technically_insufficient |
| 建筑装饰 | 房屋建设 | 涂料 | 2 | 2 | 0 | 0 | partial | technically_insufficient |
| 建筑装饰 | 装修装饰 | 装修装饰 | 13 | 2 | 11 | 0 | partial | ambiguous_requires_metadata |
| 房地产 | 房地产开发 | 产业地产 | 8 | 8 | 0 | 0 | partial | ambiguous_requires_metadata |
| 房地产 | 房地产开发 | 住宅开发 | 65 | 37 | 28 | 0 | partial | ambiguous_requires_metadata |
| 房地产 | 房地产开发 | 商业地产 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 房地产 | 房地产服务 | 房产租赁经纪 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 房地产 | 房地产服务 | 物业管理 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 有色金属 | 小金属 | 其他小金属 | 8 | 3 | 5 | 0 | partial | ambiguous_requires_metadata |
| 有色金属 | 小金属 | 钼 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 有色金属 | 工业金属 | 铅锌 | 11 | 5 | 6 | 0 | partial | ambiguous_requires_metadata |
| 有色金属 | 工业金属 | 铜 | 6 | 2 | 4 | 0 | partial | ambiguous_requires_metadata |
| 有色金属 | 工业金属 | 铝 | 17 | 7 | 10 | 0 | partial | ambiguous_requires_metadata |
| 有色金属 | 稀有金属 | 稀土 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 有色金属 | 稀有金属 | 钨 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 有色金属 | 能源金属 | 钴 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 有色金属 | 能源金属 | 锂 | 9 | 0 | 9 | 0 | partial | ambiguous_requires_metadata |
| 有色金属 | 贵金属 | 白银 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 有色金属 | 贵金属 | 黄金 | 7 | 3 | 4 | 0 | partial | ambiguous_requires_metadata |
| 有色金属 | 金属新材料 | 其他金属新材料 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 有色金属 | 金属新材料 | 磁性材料 | 6 | 1 | 5 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 专用设备 | 其他专用设备 | 29 | 11 | 18 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 专用设备 | 农用机械 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 机械设备 | 专用设备 | 印刷包装机械 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 机械设备 | 专用设备 | 楼宇设备 | 5 | 2 | 3 | 0 | partial | technically_insufficient |
| 机械设备 | 专用设备 | 环保设备 | 11 | 4 | 7 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 专用设备 | 纺织服饰设备 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 机械设备 | 专用设备 | 能源及重型设备 | 17 | 8 | 9 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 工程机械 | 工程机械器件 | 2 | 2 | 0 | 0 | partial | technically_insufficient |
| 机械设备 | 工程机械 | 工程机械整机 | 8 | 6 | 2 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 自动化设备 | 其他自动化设备 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 机械设备 | 自动化设备 | 工控设备 | 10 | 3 | 7 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 自动化设备 | 机器人 | 10 | 3 | 7 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 自动化设备 | 激光设备 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 机械设备 | 轨交设备 | 轨交设备 | 10 | 4 | 6 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 通用设备 | 仪器仪表 | 13 | 3 | 10 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 通用设备 | 其他通用设备 | 12 | 3 | 9 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 通用设备 | 制冷空调设备 | 9 | 4 | 5 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 通用设备 | 机床工具 | 7 | 1 | 6 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 通用设备 | 磨具磨料 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 机械设备 | 通用设备 | 金属制品 | 12 | 6 | 6 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 摩托车及其他 | 其他运输设备 | 3 | 3 | 0 | 0 | partial | technically_insufficient |
| 汽车 | 摩托车及其他 | 摩托车 | 4 | 3 | 1 | 0 | partial | technically_insufficient |
| 汽车 | 汽车整车 | 商用载客车 | 5 | 3 | 2 | 0 | partial | technically_insufficient |
| 汽车 | 汽车整车 | 商用载货车 | 6 | 2 | 4 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 汽车服务 | 汽车经销商 | 9 | 7 | 2 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 汽车服务 | 汽车综合服务 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 汽车 | 汽车零部件 | 其他汽车零部件 | 14 | 6 | 8 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 汽车零部件 | 底盘与发动机系统 | 30 | 9 | 21 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 汽车零部件 | 汽车电子电气系统 | 11 | 3 | 8 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 汽车零部件 | 车身附件及饰件 | 14 | 8 | 6 | 0 | partial | ambiguous_requires_metadata |
| 汽车 | 汽车零部件 | 轮胎轮毂 | 12 | 5 | 7 | 0 | partial | ambiguous_requires_metadata |
| 煤炭 | 焦炭 | 焦炭 | 6 | 6 | 0 | 0 | partial | ambiguous_requires_metadata |
| 煤炭 | 煤炭开采 | 动力煤 | 12 | 10 | 2 | 0 | partial | ambiguous_requires_metadata |
| 煤炭 | 煤炭开采 | 焦煤 | 7 | 7 | 0 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 光伏设备 | 光伏加工设备 | 9 | 4 | 5 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 光伏设备 | 光伏电池组件 | 6 | 2 | 4 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 光伏设备 | 光伏辅材 | 10 | 5 | 5 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 光伏设备 | 硅料硅片 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 电力设备 | 光伏设备 | 逆变器 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 电力设备 | 电机 | 电机 | 8 | 2 | 6 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电池 | 燃料电池 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 电力设备 | 电池 | 电池化学品 | 21 | 8 | 13 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电池 | 蓄电池及其他电池 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 电力设备 | 电池 | 锂电专用设备 | 8 | 3 | 5 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电池 | 锂电池 | 13 | 4 | 9 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电源设备 | 其他电源设备 | 12 | 1 | 11 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电源设备 | 火电设备 | 4 | 0 | 4 | 0 | partial | technically_insufficient |
| 电力设备 | 电源设备 | 综合电力设备商 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 电力设备 | 电网设备 | 电工仪器仪表 | 7 | 1 | 6 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电网设备 | 电网自动化设备 | 10 | 3 | 7 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电网设备 | 线缆部件及其他 | 17 | 8 | 9 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电网设备 | 输变电设备 | 15 | 4 | 11 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 电网设备 | 配电设备 | 9 | 4 | 5 | 0 | partial | ambiguous_requires_metadata |
| 电力设备 | 风电设备 | 风电整机 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 电力设备 | 风电设备 | 风电零部件 | 13 | 5 | 8 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 元件 | 印制电路板 | 15 | 5 | 10 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 元件 | 被动元件 | 6 | 2 | 4 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 光学光电子 | LED | 15 | 0 | 15 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 光学光电子 | 光学元件 | 8 | 3 | 5 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 光学光电子 | 面板 | 16 | 5 | 11 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 其他电子 | 其他电子 | 20 | 3 | 17 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 半导体 | 分立器件 | 11 | 7 | 4 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 半导体 | 半导体材料 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 电子 | 半导体 | 半导体设备 | 5 | 4 | 1 | 0 | partial | technically_insufficient |
| 电子 | 半导体 | 数字芯片设计 | 14 | 7 | 7 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 半导体 | 模拟芯片设计 | 14 | 11 | 3 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 半导体 | 集成电路制造 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 电子 | 半导体 | 集成电路封测 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 消费电子 | 品牌消费电子 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 电子 | 消费电子 | 消费电子零部件及组装 | 32 | 7 | 25 | 0 | partial | ambiguous_requires_metadata |
| 电子 | 电子化学品 | 电子化学品 | 15 | 4 | 11 | 0 | partial | ambiguous_requires_metadata |
| 石油石化 | 油服工程 | 油气及炼化工程 | 7 | 3 | 4 | 0 | partial | ambiguous_requires_metadata |
| 石油石化 | 油服工程 | 油田服务 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 石油石化 | 油气开采 | 油气开采 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 石油石化 | 炼化及贸易 | 其他石化 | 6 | 1 | 5 | 0 | partial | ambiguous_requires_metadata |
| 石油石化 | 炼化及贸易 | 油品石化贸易 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 石油石化 | 炼化及贸易 | 炼油化工 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 社会服务 | 专业服务 | 人力资源服务 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 社会服务 | 专业服务 | 会展服务 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 社会服务 | 专业服务 | 检测服务 | 7 | 1 | 6 | 0 | partial | ambiguous_requires_metadata |
| 社会服务 | 体育 | 体育 | 2 | 2 | 0 | 0 | partial | technically_insufficient |
| 社会服务 | 教育 | 培训教育 | 7 | 2 | 5 | 0 | partial | ambiguous_requires_metadata |
| 社会服务 | 教育 | 教育运营及其他 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 社会服务 | 旅游及景区 | 人工景区 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 社会服务 | 旅游及景区 | 旅游综合 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 社会服务 | 旅游景区 | 自然景区 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 社会服务 | 酒店餐饮 | 酒店 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 社会服务 | 酒店餐饮 | 餐饮 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 纺织服饰 | 服装家纺 | 家纺 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 纺织服饰 | 服装家纺 | 运动服装 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 纺织服饰 | 服装家纺 | 非运动服装 | 18 | 9 | 9 | 0 | partial | ambiguous_requires_metadata |
| 纺织服饰 | 服装家纺 | 鞋帽及其他 | 6 | 4 | 2 | 0 | partial | ambiguous_requires_metadata |
| 纺织服饰 | 纺织制造 | 其他纺织 | 7 | 3 | 4 | 0 | partial | ambiguous_requires_metadata |
| 纺织服饰 | 纺织制造 | 印染 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 纺织服饰 | 纺织制造 | 棉纺 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 纺织服饰 | 纺织制造 | 辅料 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 纺织服饰 | 饰品 | 其他饰品 | 2 | 2 | 0 | 0 | partial | technically_insufficient |
| 纺织服饰 | 饰品 | 钟表珠宝 | 10 | 3 | 7 | 0 | partial | ambiguous_requires_metadata |
| 综合 | 综合 | 综合 | 11 | 6 | 5 | 0 | partial | ambiguous_requires_metadata |
| 美容护理 | 个护用品 | 洗护用品 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 美容护理 | 个护用品 | 生活用纸 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 美容护理 | 化妆品 | 化妆品制造及其他 | 4 | 0 | 4 | 0 | partial | technically_insufficient |
| 美容护理 | 化妆品 | 品牌化妆品 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 美容护理 | 医疗美容 | 医美服务 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 计算机 | 计算机应用 | IT服务 | 82 | 23 | 59 | 0 | partial | ambiguous_requires_metadata |
| 计算机 | 计算机设备 | 其他计算机设备 | 29 | 5 | 24 | 0 | partial | ambiguous_requires_metadata |
| 计算机 | 计算机设备 | 安防设备 | 8 | 2 | 6 | 0 | partial | ambiguous_requires_metadata |
| 计算机 | 软件开发 | 垂直应用软件 | 51 | 9 | 42 | 0 | partial | ambiguous_requires_metadata |
| 计算机 | 软件开发 | 横向通用软件 | 18 | 7 | 11 | 0 | partial | ambiguous_requires_metadata |
| 轻工制造 | 包装印刷 | 印刷 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 轻工制造 | 包装印刷 | 塑料包装 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 轻工制造 | 包装印刷 | 纸包装 | 10 | 4 | 6 | 0 | partial | ambiguous_requires_metadata |
| 轻工制造 | 包装印刷 | 综合包装 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 轻工制造 | 包装印刷 | 金属包装 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 轻工制造 | 家居用品 | 其他家居用品 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 轻工制造 | 家居用品 | 卫浴制品 | 6 | 3 | 3 | 0 | partial | ambiguous_requires_metadata |
| 轻工制造 | 家居用品 | 定制家居 | 7 | 4 | 3 | 0 | partial | ambiguous_requires_metadata |
| 轻工制造 | 家居用品 | 成品家居 | 10 | 7 | 3 | 0 | partial | ambiguous_requires_metadata |
| 轻工制造 | 家居用品 | 瓷砖地板 | 5 | 0 | 5 | 0 | partial | technically_insufficient |
| 轻工制造 | 文娱用品 | 娱乐用品 | 4 | 1 | 3 | 0 | partial | technically_insufficient |
| 轻工制造 | 文娱用品 | 文化用品 | 2 | 0 | 2 | 0 | partial | technically_insufficient |
| 轻工制造 | 造纸 | 大宗用纸 | 8 | 5 | 3 | 0 | partial | ambiguous_requires_metadata |
| 轻工制造 | 造纸 | 特种纸 | 7 | 4 | 3 | 0 | partial | ambiguous_requires_metadata |
| 通信 | 通信服务 | 通信工程及服务 | 10 | 1 | 9 | 0 | partial | ambiguous_requires_metadata |
| 通信 | 通信服务 | 通信应用增值服务 | 7 | 0 | 7 | 0 | partial | ambiguous_requires_metadata |
| 通信 | 通信设备 | 其他通信设备 | 5 | 2 | 3 | 0 | partial | technically_insufficient |
| 通信 | 通信设备 | 通信线缆及配套 | 5 | 2 | 3 | 0 | partial | technically_insufficient |
| 通信 | 通信设备 | 通信终端及配件 | 19 | 8 | 11 | 0 | partial | ambiguous_requires_metadata |
| 通信 | 通信设备 | 通信网络设备及器件 | 18 | 1 | 17 | 0 | partial | ambiguous_requires_metadata |
| 钢铁 | 冶钢原料 | 冶钢辅料 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 钢铁 | 冶钢原料 | 铁矿石 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 钢铁 | 普钢 | 板材 | 7 | 5 | 2 | 0 | partial | ambiguous_requires_metadata |
| 钢铁 | 普钢 | 钢铁管材 | 1 | 1 | 0 | 0 | partial | technically_insufficient |
| 钢铁 | 普钢 | 长材 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 钢铁 | 特钢 | 特钢 | 8 | 3 | 5 | 0 | partial | ambiguous_requires_metadata |
| 银行 | 农商行 | 农商行 | 6 | 4 | 2 | 0 | partial | ambiguous_requires_metadata |
| 银行 | 城商行 | 城商行 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 非银金融 | 保险 | 保险 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 信托 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 其他多元金融 | 1 | 0 | 1 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 期货 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 租赁 | 2 | 1 | 1 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 资产管理 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 金融信息服务 | 3 | 0 | 3 | 0 | partial | technically_insufficient |
| 非银金融 | 多元金融 | 金融控股 | 9 | 6 | 3 | 0 | partial | ambiguous_requires_metadata |
| 非银金融 | 证券 | 证券 | 10 | 6 | 4 | 0 | partial | ambiguous_requires_metadata |
| 食品饮料 | 休闲食品 | 烘焙食品 | 4 | 3 | 1 | 0 | partial | technically_insufficient |
| 食品饮料 | 休闲食品 | 熟食 | 3 | 2 | 1 | 0 | partial | technically_insufficient |
| 食品饮料 | 休闲食品 | 零食 | 8 | 2 | 6 | 0 | partial | ambiguous_requires_metadata |
| 食品饮料 | 食品加工 | 乳品 | 7 | 2 | 5 | 0 | partial | ambiguous_requires_metadata |
| 食品饮料 | 食品加工 | 保健品 | 4 | 2 | 2 | 0 | partial | technically_insufficient |
| 食品饮料 | 食品加工 | 肉制品 | 5 | 1 | 4 | 0 | partial | technically_insufficient |
| 食品饮料 | 食品加工 | 调味发酵品 | 7 | 5 | 2 | 0 | partial | ambiguous_requires_metadata |
| 食品饮料 | 食品加工 | 预加工食品 | 5 | 2 | 3 | 0 | partial | technically_insufficient |
| 食品饮料 | 饮料制造 | 其他酒类 | 8 | 6 | 2 | 0 | partial | ambiguous_requires_metadata |
| 食品饮料 | 饮料制造 | 啤酒 | 3 | 1 | 2 | 0 | partial | technically_insufficient |
| 食品饮料 | 饮料制造 | 白酒 | 9 | 6 | 3 | 0 | partial | ambiguous_requires_metadata |
| 食品饮料 | 饮料制造 | 软饮料 | 4 | 3 | 1 | 0 | partial | technically_insufficient |

## Development / held-out split

No split is finalized. A deterministic candidate rule is: sort technically eligible non-pharma C3 paths by `(c1_name, c2_name, c3_name)` using Unicode code-point order; within each C1 stratum, assign every third industry to held-out and the others to development, with a global deterministic rebalancing step if this leaves fewer than three held-out industries. However, the desired held-out fraction, minimum held-out count, and whether C1-stratified allocation adequately preserves structural diversity are substantive researcher decisions and must be frozen before outcomes.

Pharma remains the discovery/development reference and can never count as external replication evidence. The frozen pharma study is not rerun.

## Decisions required before Stage VIII-A

1. Resolve taxonomy provider/version/effective date and snapshot policy.
2. Authorize outcome-blind collection of listing and Sina availability data for non-pharma candidates.
3. Freeze held-out fraction, minimum held-out count, and deterministic stratification rule before any Stage VIII outcome is inspected.

Stage VIII-A is blocked by missing non-pharma technical metadata, not by an observed empirical result.
