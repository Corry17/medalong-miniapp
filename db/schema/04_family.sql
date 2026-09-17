-- 家庭。软删（status），不物理删除。管理员看 family_member.member_role，creator_id 仅作审计。

CREATE TABLE `family` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键，不对外暴露',
  `name` VARCHAR(64) NOT NULL COMMENT '如「妈妈的就诊群」',
  `status` VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT 'active / archived / deleted',
  `creator_id` BIGINT UNSIGNED NOT NULL COMMENT '建群的人，审计用',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  PRIMARY KEY (`id`),
  KEY `idx_family_creator` (`creator_id`),
  CONSTRAINT `fk_family_creator` FOREIGN KEY (`creator_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='家庭';
