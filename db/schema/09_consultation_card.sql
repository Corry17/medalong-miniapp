-- 就诊卡。一条就诊一张。card_text 按加密列建表，测试期 key_version=0 写 UTF-8 明文。
-- 不用 TEXT：加密后字符集会破坏字节。

CREATE TABLE `consultation_card` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `consultation_id` BIGINT UNSIGNED NOT NULL COMMENT '所属就诊，一对一',
  `department` VARCHAR(64) NULL COMMENT '科室快照',
  `card_text` MEDIUMBLOB NULL COMMENT '就诊卡正文密文；key_version=0 时为 UTF-8 明文',
  `card_text_iv` BINARY(12) NULL COMMENT 'IV；明文直写时为 NULL',
  `key_version` SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '0=明文；>=1 为密钥版本',
  `status` VARCHAR(16) NOT NULL DEFAULT 'draft' COMMENT 'draft / confirmed',
  `confirmed_by` BIGINT UNSIGNED NULL COMMENT '确认人',
  `confirmed_at` DATETIME(3) NULL COMMENT '确认时间 UTC',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_consultation_card_consultation` (`consultation_id`),
  CONSTRAINT `fk_consultation_card_consultation` FOREIGN KEY (`consultation_id`) REFERENCES `consultation` (`id`),
  CONSTRAINT `fk_consultation_card_confirmed_by` FOREIGN KEY (`confirmed_by`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='就诊卡';
