-- 就诊前 AI 追问对话。client_msg_id 可空；MySQL 唯一索引允许多个 NULL。

CREATE TABLE `consultation_prep_message` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `consultation_id` BIGINT UNSIGNED NOT NULL COMMENT '所属就诊',
  `user_id` BIGINT UNSIGNED NULL COMMENT '发送者；AI 消息为 NULL',
  `role` VARCHAR(16) NOT NULL COMMENT 'ai / patient / companion',
  `content` TEXT NOT NULL COMMENT '消息文本',
  `field_key` VARCHAR(32) NULL COMMENT 'chief_complaint / question / history / medication / exam',
  `client_msg_id` CHAR(26) NULL COMMENT '客户端幂等键',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_prep_message_client` (`consultation_id`, `client_msg_id`),
  KEY `idx_prep_message_consultation` (`consultation_id`, `id`),
  CONSTRAINT `fk_prep_message_consultation` FOREIGN KEY (`consultation_id`) REFERENCES `consultation` (`id`),
  CONSTRAINT `fk_prep_message_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='就诊前对话';
