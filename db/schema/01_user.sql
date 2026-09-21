-- 用户主体。所有业务外键指向这里，与登录方式无关。
-- 原文档 user_auth + user_profile 合并而来。无 role 列：
-- 身份是「用户 × 家庭」的属性，落在 family_member.role，同一个人可以在一个家庭里是家属、
-- 在另一个家庭里是患者。default_view 只是界面偏好，不要拿它做鉴权。
-- default_view 可空，NULL 表示还没选过身份：登录时据此决定要不要弹注册第 3 步。
-- 因此不给 DEFAULT——默认值会让「选了患者本人」和「没选过」变成同一个值。

CREATE TABLE `user` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `nickname` VARCHAR(64) NULL COMMENT '昵称',
  `avatar_url` VARCHAR(512) NULL COMMENT '头像 URL',
  `default_view` VARCHAR(16) NULL COMMENT '首页默认视角：self=患者本人 / family=家属；NULL=还没选过，登录时弹第 3 步。只影响布局与适老化默认值，不参与权限判断',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `last_login_at` DATETIME(3) NULL COMMENT '最近登录 UTC',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='用户主体';
