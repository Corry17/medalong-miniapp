-- 邀请链接。链接里只带 token。接受时必须与写入 family_member 同事务，用条件更新抢名额。

CREATE TABLE `family_invitation` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `family_id` BIGINT UNSIGNED NOT NULL COMMENT '邀请加入的家庭',
  `inviter_id` BIGINT UNSIGNED NOT NULL COMMENT '邀请人',
  `token` CHAR(32) NOT NULL COMMENT 'URL 安全随机串，链接凭据',
  `expires_at` DATETIME(3) NOT NULL COMMENT '过期时间，建议 7 天',
  `max_uses` SMALLINT UNSIGNED NOT NULL COMMENT '最多成功接受次数；1=定向，>1=群发',
  `used_count` SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '已成功接受次数；拒绝不消耗',
  `status` VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT 'active / revoked / exhausted / expired',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_family_invitation_token` (`token`),
  KEY `idx_family_invitation_family_status` (`family_id`, `status`),
  CONSTRAINT `fk_family_invitation_family` FOREIGN KEY (`family_id`) REFERENCES `family` (`id`),
  CONSTRAINT `fk_family_invitation_inviter` FOREIGN KEY (`inviter_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='家庭邀请';
