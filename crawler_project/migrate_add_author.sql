-- 迁移脚本：添加作者字段到bilibili视频数据表
-- 运行这个脚本来升级数据库，添加作者相关字段

USE bilibili;

-- 检查是否已存在作者字段，如果不存在则添加
ALTER TABLE bilibili视频数据 
ADD COLUMN IF NOT EXISTS 作者 VARCHAR(200) DEFAULT '' COMMENT '视频作者名称',
ADD COLUMN IF NOT EXISTS 作者ID VARCHAR(50) DEFAULT '' COMMENT '视频作者UID';

-- 为作者字段添加索引，便于查询
ALTER TABLE bilibili视频数据 
ADD INDEX IF NOT EXISTS idx_author (作者),
ADD INDEX IF NOT EXISTS idx_author_id (作者ID);

-- 完成迁移
SELECT '迁移成功！已添加作者相关字段' AS message;

-- 验证表结构
DESCRIBE bilibili视频数据;
