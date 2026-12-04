# AP2 crosswalk pinned set v0.1（交 stafordtituss 用）
- checker.py：三组向量 A1/A2/A3，无第三方依赖，`python3 checker.py pinned-set-bundle.json` exit 0=全 achieved
- 依据 schema：AP2 仓 GitHub API 实拉（manifest.sha256 数据锁）
- 关键实证：①payment_receipt schema 无 amount 字段（发行属性，checker 修不了——与 stafordtituss 陈述一致）②receipt_status 枚举仅 Success/Error=「未决」在 AP2 词典中无法表达→A2 向量的词典扩展价值
- 边界如实：本 checker 只覆盖结构判定层；SD-JWT 签名验证不在 v0.1 范围（gap 如实印出）


# v0.2 (2026-12-04)
- +C1 (EMILIA case01): confirmed reversal 仅当 provider record 匹配操作且明示完成——否则 indeterminate（match 无完成）或 unresolved（不匹配），绝不升格 confirmed
- +C4 (EMILIA case04): dated lookup 无记录=indeterminate 非失败
- 变异自证：未明示完成→indeterminate / 不匹配→unresolved 三变异 PASS；A1-A3 回归 PASS
- SD-JWT gap 不变如实印
