-- 给已建好的库补 user.default_view。空库不需要执行，直接跑 db/schema/01_user.sql 就带这一列。
--
-- 这个目录是 Alembic 接入前的临时过渡：手工建过表的库靠这里的增量脚本跟上 schema/ 的变化。
-- Alembic 落地后本目录作废，改表一律走 `make migration`。
--
-- 背景：注册第 3 步「选择你的身份」要有落点。身份本身是「用户 × 家庭」的属性、
-- 存在 family_member.role；这一列只是首页默认视角（界面布局与适老化默认值），不参与权限判断。
--
-- 可空且不给 DEFAULT 是故意的：NULL 表示还没选过，登录时据此决定要不要弹第 3 步。
-- 一旦给了默认值，「选了患者本人」和「没选过」就是同一个值，这个判断就做不了了。

ALTER TABLE `user`
  ADD COLUMN `default_view` VARCHAR(16) NULL
    COMMENT '首页默认视角：self=患者本人 / family=家属；NULL=还没选过，登录时弹第 3 步。只影响布局与适老化默认值，不参与权限判断'
    AFTER `avatar_url`;
