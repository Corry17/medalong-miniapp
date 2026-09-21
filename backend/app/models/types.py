"""跨方言列类型。

线上是 MySQL 8，单测跑 SQLite，所以 MySQL 专有类型（BIGINT UNSIGNED、DATETIME(3)、
MEDIUMTEXT）一律用 with_variant 声明：建表语句仍和 db/schema/*.sql 一致，SQLite 上退化成
通用类型。不要在模型里直接写 mysql.* 类型，否则单测建不了表。
"""

from __future__ import annotations

from sqlalchemy import BigInteger, DateTime, Integer, SmallInteger, Text
from sqlalchemy.dialects import mysql

# 主键与外键：BIGINT UNSIGNED。
# SQLite 只把 INTEGER PRIMARY KEY 当 rowid 别名，写成 BIGINT 会导致自增失效、单测插不进数据，
# 所以额外声明 sqlite variant。
BigIntPk = (
    BigInteger()
    .with_variant(mysql.BIGINT(unsigned=True), "mysql")
    .with_variant(Integer(), "sqlite")
)

# 时间：一律 DATETIME(3) 存 UTC，不用 TIMESTAMP（会按会话时区来回转换）
UtcDateTime = DateTime().with_variant(mysql.DATETIME(fsp=3), "mysql")

# 布尔标记：TINYINT UNSIGNED
TinyFlag = SmallInteger().with_variant(mysql.TINYINT(unsigned=True), "mysql")

# 小计数：SMALLINT UNSIGNED，如邀请的名额与已用次数
SmallUInt = SmallInteger().with_variant(mysql.SMALLINT(unsigned=True), "mysql")

# 长文本：协议全文用 MEDIUMTEXT
MediumText = Text().with_variant(mysql.MEDIUMTEXT(), "mysql")
