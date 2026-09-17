-- 就诊室。family_id 可空：无家庭患者也可给自己建就诊。
-- 不建 patient_id+department+date 硬唯一键，重复由应用层软提示。

CREATE TABLE `consultation` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键，不对外暴露',
  `public_id` CHAR(26) NOT NULL COMMENT 'ULID，API 与分享链接使用',
  `family_id` BIGINT UNSIGNED NULL COMMENT 'NULL=仅患者本人可见；有值=家庭 active 成员可见',
  `patient_id` BIGINT UNSIGNED NOT NULL COMMENT '就诊人',
  `created_by` BIGINT UNSIGNED NOT NULL COMMENT '创建者',
  `companion_id` BIGINT UNSIGNED NULL COMMENT '本次就诊最终陪诊人；就诊中在线态在 Redis',
  `consultation_type` VARCHAR(16) NULL COMMENT '初诊 / 复诊',
  `department` VARCHAR(64) NOT NULL COMMENT '科室，手填；同一天多条就诊靠日期+科室区分',
  `hospital` VARCHAR(128) NULL COMMENT '医院，手填，可后补',
  `consultation_date` DATE NOT NULL COMMENT '就诊日期，列表展示用',
  `status` VARCHAR(32) NOT NULL DEFAULT 'created' COMMENT 'created / prep_in_progress / prep_confirmed / in_progress / summarizing / completed / summary_failed / cancelled',
  `started_at` DATETIME(3) NULL COMMENT '开始就诊 UTC',
  `ended_at` DATETIME(3) NULL COMMENT '结束就诊 UTC',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_by` BIGINT UNSIGNED NULL COMMENT '最后修改人',
  `deleted_at` DATETIME(3) NULL COMMENT '软删',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_consultation_public_id` (`public_id`),
  KEY `idx_consultation_family_date` (`family_id`, `consultation_date`),
  KEY `idx_consultation_patient_date` (`patient_id`, `consultation_date`),
  KEY `idx_consultation_status` (`status`),
  CONSTRAINT `fk_consultation_family` FOREIGN KEY (`family_id`) REFERENCES `family` (`id`),
  CONSTRAINT `fk_consultation_patient` FOREIGN KEY (`patient_id`) REFERENCES `user` (`id`),
  CONSTRAINT `fk_consultation_created_by` FOREIGN KEY (`created_by`) REFERENCES `user` (`id`),
  CONSTRAINT `fk_consultation_companion` FOREIGN KEY (`companion_id`) REFERENCES `user` (`id`),
  CONSTRAINT `fk_consultation_updated_by` FOREIGN KEY (`updated_by`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='就诊室';
