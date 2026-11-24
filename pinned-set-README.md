# AP2 crosswalk pinned set v0.1（交 stafordtituss 用）
- checker.py：三组向量 A1/A2/A3，无第三方依赖，`python3 checker.py pinned-set-bundle.json` exit 0=全 achieved
- 依据 schema：AP2 仓 GitHub API 实拉（manifest.sha256 数据锁）
- 关键实证：①payment_receipt schema 无 amount 字段（发行属性，checker 修不了——与 stafordtituss 陈述一致）②receipt_status 枚举仅 Success/Error=「未决」在 AP2 词典中无法表达→A2 向量的词典扩展价值
- 边界如实：本 checker 只覆盖结构判定层；SD-JWT 签名验证不在 v0.1 范围（gap 如实印出）
