-- 患者特有资料。病史/过敏史按加密列建表。
-- 测试期 key_version=0、IV 为 NULL，UTF-8 明文直接写入密文列。

CREATE TABLE `patient_info` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '患者账号，一人一行',
  `medical_history` VARBINARY(4096) NULL COMMENT '病史密文；key_version=0 时为 UTF-8 明文',
  `medical_history_iv` BINARY(12) NULL COMMENT '病史 IV；明文直写时为 NULL',
  `allergy` VARBINARY(4096) NULL COMMENT '过敏史密文；规则同 medical_history',
  `allergy_iv` BINARY(12) NULL COMMENT '过敏史 IV；明文直写时为 NULL',
  `key_version` SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '0=明文；>=1 对应 FIELD_ENCRYPTION_KEYS',
  `blood_type` VARCHAR(8) NULL COMMENT '血型，明文',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_patient_info_user` (`user_id`),
  CONSTRAINT `fk_patient_info_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='患者资料';
