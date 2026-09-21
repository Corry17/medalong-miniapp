-- 用户授权记录。只 INSERT，永不 UPDATE：这是向监管证明「谁在何时同意了哪一版」的证据。
-- 撤回是再插一条 action=revoke。当前状态 = 同 user+code 下 id 最大的那条。
-- 签署人永远是 user_id 自己，患者与家属各有各的记录，不存在代签。
-- agreement_code 故意不建外键。协议行以后可能归档或清理，授权日志必须比协议活得更久，加了外键就会在清理时被卡住或被级联影响。

CREATE TABLE `user_authorization_log` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键，同时充当时序',
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '签署人',
  `agreement_code` VARCHAR(32) NOT NULL COMMENT '对应 agreement.code，不做外键：协议行可归档，日志必须留存',
  `agreement_version` VARCHAR(16) NOT NULL COMMENT '操作时的协议版本，必填；只记 code 无法举证',
  `action` VARCHAR(16) NOT NULL COMMENT 'agree / reject / revoke。reject 也要记，用于证明用户看到了并选择拒绝',
  `ip_address` VARCHAR(45) NULL COMMENT '操作 IP，由后端从请求取；长度兼容 IPv6。须在隐私政策中告知收集',
  `device_info` VARCHAR(255) NULL COMMENT '机型 + 系统 + 小程序版本；不存设备唯一标识，避免触发更严的合规义务',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  -- 闸门查询：WHERE user_id=? AND agreement_code=? ORDER BY id DESC LIMIT 1
  KEY `idx_ual_user_code_id` (`user_id`, `agreement_code`, `id`),
  KEY `idx_ual_audit` (`agreement_code`, `created_at`),
  CONSTRAINT `fk_ual_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='用户授权记录';
