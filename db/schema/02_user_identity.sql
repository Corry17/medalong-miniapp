-- 登录凭据。微信 openid 与微信手机号快速验证拿到的手机号各一行，指向同一个 user。

CREATE TABLE `user_identity` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '所属用户',
  `provider` VARCHAR(16) NOT NULL COMMENT 'wechat / phone（phone 来自微信手机号快速验证，不是短信）',
  `identifier` VARCHAR(128) NOT NULL COMMENT 'openid 或手机号',
  `unionid` VARCHAR(128) NULL COMMENT '仅 wechat；跨应用标识，未绑开放平台时为空',
  `verified_at` DATETIME(3) NULL COMMENT '微信返回手机号并绑定成功的时间',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_identity_provider_identifier` (`provider`, `identifier`),
  KEY `idx_user_identity_user` (`user_id`),
  CONSTRAINT `fk_user_identity_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='登录凭据';
