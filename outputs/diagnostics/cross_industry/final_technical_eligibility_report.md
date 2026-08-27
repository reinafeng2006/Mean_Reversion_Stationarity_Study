# Cross-Industry Final Technical Eligibility Report

## Frozen C3 rule

Exact C3 path; at least 80% verified Sina availability; at least six eligible stocks and 15 possible unordered pairs in every complete 2018–2025 window; existing listing/calendar rules and 95% formation coverage.

## Result

- `ELIGIBLE_EXTERNAL`: 25.
- `PHARMA_DEVELOPMENT_REFERENCE`: 1.
- `TECHNICALLY_INSUFFICIENT`: 293.
- `UNRESOLVED_METADATA`: 0.

The >=8 stop rule passes with 25 eligible external C3 industries. C3 remains the primary granularity.

## Eligible external C3 industries

| C1 | C2 | C3 | Stocks | Sina available | 2018 eligible | 2025 eligible |
|---|---|---|---:|---:|---:|---:|
| 交通运输 | 港口 | 港口 | 11 | 10 | 7 | 10 |
| 交通运输 | 高速公路 | 高速公路 | 15 | 15 | 9 | 15 |
| 公用事业 | 环境治理 | 水务及水治理 | 19 | 17 | 7 | 17 |
| 公用事业 | 电力 | 火力发电 | 16 | 16 | 10 | 16 |
| 公用事业 | 电力 | 电能综合服务 | 11 | 11 | 7 | 11 |
| 医药生物 | 中药 | 中药 | 44 | 42 | 23 | 42 |
| 医药生物 | 化学制药 | 原料药 | 22 | 22 | 6 | 21 |
| 医药生物 | 医疗器械 | 体外诊断 | 22 | 22 | 6 | 22 |
| 商贸零售 | 一般零售 | 多业态零售 | 12 | 12 | 6 | 12 |
| 商贸零售 | 一般零售 | 百货 | 14 | 14 | 9 | 14 |
| 国防军工 | 航空装备 | 航空装备 | 24 | 24 | 6 | 24 |
| 基础化工 | 化学制品 | 农药 | 13 | 13 | 7 | 13 |
| 建筑材料 | 水泥制造 | 水泥制造 | 12 | 12 | 9 | 12 |
| 房地产 | 房地产开发 | 产业地产 | 8 | 8 | 7 | 8 |
| 房地产 | 房地产开发 | 住宅开发 | 65 | 59 | 35 | 59 |
| 有色金属 | 工业金属 | 铝 | 17 | 17 | 9 | 17 |
| 机械设备 | 专用设备 | 其他专用设备 | 29 | 29 | 7 | 27 |
| 汽车 | 汽车零部件 | 底盘与发动机系统 | 30 | 30 | 15 | 30 |
| 煤炭 | 煤炭开采 | 动力煤 | 12 | 12 | 7 | 12 |
| 电子 | 消费电子 | 消费电子零部件及组装 | 32 | 32 | 7 | 32 |
| 纺织服饰 | 服装家纺 | 非运动服装 | 18 | 17 | 6 | 16 |
| 计算机 | 计算机应用 | IT服务 | 82 | 76 | 16 | 73 |
| 计算机 | 计算机设备 | 其他计算机设备 | 29 | 27 | 7 | 27 |
| 计算机 | 软件开发 | 垂直应用软件 | 51 | 50 | 11 | 47 |
| 轻工制造 | 造纸 | 大宗用纸 | 8 | 8 | 6 | 8 |

## Held-out policy and allocation issue

Pharma remains development-only. Approximately 25% of the final external list must later be held out, with a minimum of four, using a deterministic C1-stratified rule before outcomes. No split is executed here.

With 25 eligible industries, exact 25% allocation is 6.25 industries and is therefore not integral. Moreover, most C1 strata contain only one or two eligible paths; a simple within-stratum every-third rule would not meet the held-out minimum without a deterministic global rebalancing/tie-break rule. That allocation rule requires a researcher decision before Stage VIII outcomes.

Unresolved metadata paths: 0.
