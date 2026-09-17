-- 就诊摘要。summary_json 按加密列建表，不用 MySQL JSON 类型。
-- 测试期 key_version=0 写入 UTF-8 JSON 明文。next_visit_date 保持明文便于扫表。

CREATE TABLE `consultation_summary` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `consultation_id` BIGINT UNSIGNED NOT NULL COMMENT '所属就诊，一对一',
  `summary_json` MEDIUMBLOB NULL COMMENT '8 项 JSON 密文；key_version=0 时为 UTF-8 JSON 明文',
  `summary_json_iv` BINARY(12) NULL COMMENT 'IV；明文直写时为 NULL',
  `key_version` SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '0=明文；>=1 为密钥版本',
  `next_visit_date` DATE NULL COMMENT '复诊日，明文，提醒模块用',
  `version` INT UNSIGNED NOT NULL DEFAULT 1 COMMENT '乐观锁',
  `model_version` VARCHAR(64) NULL COMMENT '生成摘要的模型版本',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_consultation_summary_consultation` (`consultation_id`),
  CONSTRAINT `fk_consultation_summary_consultation` FOREIGN KEY (`consultation_id`) REFERENCES `consultation` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='就诊摘要';
