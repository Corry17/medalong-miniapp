-- 家庭成员。身份唯一落库点。建群时创建者 role=companion、member_role=owner。

CREATE TABLE `family_member` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `family_id` BIGINT UNSIGNED NOT NULL COMMENT '所属家庭',
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '成员',
  `role` VARCHAR(16) NOT NULL COMMENT 'patient / companion',
  `member_role` VARCHAR(16) NOT NULL DEFAULT 'member' COMMENT 'owner / admin / member',
  `status` VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT 'active / left / removed',
  `joined_at` DATETIME(3) NOT NULL COMMENT '最后一次加入时间',
  `left_at` DATETIME(3) NULL COMMENT '最后一次离开时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_family_member_family_user` (`family_id`, `user_id`),
  KEY `idx_family_member_user_status` (`user_id`, `status`),
  KEY `idx_family_member_family_role_status` (`family_id`, `role`, `status`),
  CONSTRAINT `fk_family_member_family` FOREIGN KEY (`family_id`) REFERENCES `family` (`id`),
  CONSTRAINT `fk_family_member_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='家庭成员';
