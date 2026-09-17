-- 就诊中消息。partial 不落库。seq 由 Redis INCR 分配。
-- 测试期允许 key_version=0、content_iv 为 NULL，明文写入 content_encrypted。

CREATE TABLE `consultation_message` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `consultation_id` BIGINT UNSIGNED NOT NULL COMMENT '所属就诊',
  `seq` BIGINT UNSIGNED NOT NULL COMMENT '就诊室内单调序号，断线补发用',
  `user_id` BIGINT UNSIGNED NULL COMMENT '发送者；医生/AI 为 NULL',
  `role` VARCHAR(16) NOT NULL COMMENT 'doctor / patient / companion / ai / ai_reminder / unknown',
  `speaker_label` VARCHAR(16) NULL COMMENT 'ASR speaker_0 / speaker_1',
  `asr_segment_id` CHAR(26) NULL COMMENT '同一句话的稳定标识',
  `is_final` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '只存 final',
  `content_encrypted` VARBINARY(4096) NOT NULL COMMENT 'GCM 密文；key_version=0 时为 UTF-8 明文',
  `content_iv` BINARY(12) NULL COMMENT 'IV；明文直写时为 NULL',
  `key_version` SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '0=明文；>=1 为密钥版本',
  `client_msg_id` CHAR(26) NULL COMMENT '客户端幂等键',
  `spoken_at` DATETIME(3) NOT NULL COMMENT '说话时间，仅展示',
  `created_at` DATETIME(3) NOT NULL COMMENT '入库 UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_consultation_message_seq` (`consultation_id`, `seq`),
  UNIQUE KEY `uk_consultation_message_client` (`consultation_id`, `client_msg_id`),
  KEY `idx_consultation_message_seq` (`consultation_id`, `seq`),
  CONSTRAINT `fk_consultation_message_consultation` FOREIGN KEY (`consultation_id`) REFERENCES `consultation` (`id`),
  CONSTRAINT `fk_consultation_message_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='就诊中消息';
