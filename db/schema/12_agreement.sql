-- 协议正文与版本。一行 = 一个协议的一个版本，已发布行禁止改正文，改字只能出新版本。
-- 摘要卡文案（注册流程里的授权卡）hardcode 在小程序端，这里只存点开后看到的全文。
-- 协议是对外公开文本，不属于敏感个人信息，不走加密列。

CREATE TABLE `agreement` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `code` VARCHAR(32) NOT NULL COMMENT 'user_agreement / privacy_policy / service_assist / human_qc / research_optimize / asr_sensitive',
  `version` VARCHAR(16) NOT NULL COMMENT '如 v1.0.0',
  `title` VARCHAR(64) NOT NULL COMMENT '如「语音转写与敏感信息授权书」',
  `consent_type` VARCHAR(16) NOT NULL COMMENT 'required=不同意无法完成注册；optional=可跳过，功能级影响由各业务接口按 code 判断',
  `content` MEDIUMTEXT NOT NULL COMMENT '协议全文，Markdown',
  `content_hash` CHAR(64) NOT NULL COMMENT '发布时对 content 算 SHA-256；前端按此缓存全文，另供发布后自检',
  `is_current` TINYINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '1=该 code 当前生效版本；同 code 只允许一行为 1',
  -- 生成列，只为下面那个唯一键服务：把「同 code 只有一个生效版本」交给数据库，
  -- 而不是靠运营后台两条 UPDATE 的执行顺序。MySQL 唯一键忽略 NULL，历史版本可以有任意多行。
  -- 用 CASE WHEN 而不是 MySQL 专有的 IF()，同一份 ORM 定义要能在 SQLite 上跑单测
  `current_code` VARCHAR(32) GENERATED ALWAYS AS (CASE WHEN `is_current` = 1 THEN `code` END) STORED
    COMMENT '生成列：is_current=1 时等于 code，否则 NULL。应用层不要读写',
  `require_reconsent` TINYINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '1=已同意过旧版的用户下次进来重新弹',
  `update_desc` VARCHAR(255) NULL COMMENT '更新说明，如「新增语音数据留存条款」',
  `published_at` DATETIME(3) NULL COMMENT '发布时间 UTC；NULL=草稿',
  `created_at` DATETIME(3) NOT NULL COMMENT 'UTC',
  `updated_at` DATETIME(3) NOT NULL COMMENT 'UTC；正文不变，翻转 is_current 时会更新',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_agreement_code_version` (`code`, `version`),
  UNIQUE KEY `uk_agreement_current_code` (`current_code`),
  KEY `idx_agreement_current_consent` (`is_current`, `consent_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='协议正文与版本';
