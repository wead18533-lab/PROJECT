# 作者分析功能使用指南

## 功能概述

这个更新添加了完整的作者数据分析功能，让你可以：
1. **统计哪些作者的视频数据最好** - 按播放量、互动率等维度排名
2. **分析作者为什么火** - 深度分析标签、标题、发布时间等因素

## 实现细节

### 1. 爬虫端修改（crawler_project）

#### parser.py
- ✅ 添加了作者信息提取：从API返回的`owner`字段中获取`作者名称`和`作者ID`

#### db.py  
- ✅ 修改了`insert_video()`函数，添加了作者和作者ID字段的入库

### 2. 数据库升级

执行迁移脚本添加作者字段：
```bash
mysql -h localhost -u root -p bilibili < migrate_add_author.sql
```

或者手动执行：
```sql
ALTER TABLE bilibili视频数据 
ADD COLUMN 作者 VARCHAR(200) DEFAULT '',
ADD COLUMN 作者ID VARCHAR(50) DEFAULT '';
```

### 3. 分析端修改（analysis_project）

#### analysis/data_loader.py
- ✅ 新增作者和作者ID字段的读取

#### analysis/author_analysis.py（新文件）
提供了以下分析功能：

1. **author_statistics(df)** - 按作者统计
   - 视频数量、总播放量、平均播放量、最高播放量
   - 总点赞、投币、收藏、转发及各项平均值
   - 返回TOP20作者

2. **author_engagement_analysis(df)** - 互动分析
   - 计算每位作者的：点赞率、投币率、收藏率、转发率
   - 返回TOP20作者的互动指标

3. **author_content_analysis(df, author_name)** - 深度分析某作者
   - 视频总数、总播放量、最高播放量
   - 标签热度排行
   - 平均标题长度
   - 最高播放量视频详情
   - 各项互动率
   - 标题关键词排行

4. **author_comparison(df, author1, author2)** - 对比两位作者
   - 对比视频数、总播放量、平均播放量
   - 对比各项互动率

#### author_visualization.py（新文件）
数据可视化函数：

1. **generate_author_rank()** - 作者播放量排行TOP20
2. **generate_author_videos_count()** - 作者视频数量排行
3. **generate_author_engagement()** - 作者互动率对比
4. **generate_author_performance_scatter()** - 作者表现散点图

### 4. Flask API 新增端点

#### 获取作者统计
```
GET /analysis/authors
```
返回TOP20作者的统计数据

#### 获取作者互动分析
```
GET /analysis/authors/engagement  
```
返回作者的互动率数据

#### 获取某作者详细分析
```
GET /analysis/authors/<author_name>
```
返回该作者的深度分析结果，包括：
- 视频统计
- 热门标签
- 标题特征
- 互动指标
- 最高播放视频

#### 对比两位作者
```
GET /analysis/authors/compare?author1=xxx&author2=yyy
```
或
```
POST /analysis/authors/compare
{
  "author1": "作者A",
  "author2": "作者B"
}
```

#### 生成所有作者分析图表
```
GET /analysis/authors/charts
```
生成作者分析的所有可视化图表

### 5. 接下来的步骤

1. **运行数据库迁移脚本**
   ```bash
   mysql -h localhost -u root -p bilibili < migrate_add_author.sql
   ```

2. **重新爬取数据**（新爬取的视频会包含作者信息）
   ```bash
   python app.py  # crawler_project中的爬虫
   ```

3. **访问分析页面**
   - 打开 `http://localhost:5000/`
   - 查看首页的新增作者分析图表
   - 使用API获取详细数据

## 示例用法

### Python中使用分析函数

```python
from analysis import load_data, author_statistics, author_content_analysis

# 加载数据
df = load_data()

# 获取TOP20作者统计
top_authors = author_statistics(df)
print(top_authors)

# 深度分析某个作者为什么火
author_detail = author_content_analysis(df, "某作者名称")
print(author_detail)
```

### 前端调用API

```javascript
// 获取作者排行
fetch('/analysis/authors')
  .then(r => r.json())
  .then(data => console.log(data))

// 获取某作者详情
fetch('/analysis/authors/李佳琦')
  .then(r => r.json())
  .then(data => console.log(data))

// 对比两位作者
fetch('/analysis/authors/compare?author1=李佳琦&author2=薇娅')
  .then(r => r.json())
  .then(data => console.log(data))
```

## 数据结构说明

### author_statistics() 返回格式
```
                视频数量   总播放量  平均播放量  最高播放量  总点赞  平均点赞  ...
作者名称1      3       1000000      333333.33   500000    10000   3333.33  ...
作者名称2      5       2000000      400000      600000    20000   4000    ...
```

### author_content_analysis() 返回格式
```
{
  "作者": "作者名称",
  "视频总数": 10,
  "总播放量": 5000000,
  "平均播放量": 500000,
  "最高播放量": 1000000,
  "总点赞": 50000,
  "平均互动指数": 5555.5,
  "top_tags": [("标签1", 5), ("标签2", 3), ...],
  "平均标题长度": 28.5,
  "最高播放量视频": {
    "标题": "...",
    "播放量": 1000000,
    "标签": "..."
  },
  "平均点赞率": 1.23,
  "平均投币率": 0.56,
  "平均收藏率": 0.89,
  "平均转发率": 0.34,
  "标题关键词": [("词1", 5), ("词2", 3), ...],
  "发布频率": 8
}
```

## 常见问题

### Q: 数据库中的历史数据没有作者信息怎么办？
A: 已有的数据会显示为空字符串。重新爬取数据时会获取作者信息。

### Q: 如何只分析某个特定作者的视频？
A: 使用 `df[df["作者"] == "作者名称"]` 过滤数据

### Q: 如何导出作者分析结果？
A: API返回JSON格式数据，可以直接使用或转换成CSV/Excel

## 注意事项

- ⚠️ 作者名称需要精确匹配（大小写敏感）
- ⚠️ 空作者名称的视频会被过滤掉
- ⚠️ 作者分析需要至少有一定量的数据（建议100+视频）
- ⚠️ 互动率计算基于播放量，播放量为0的视频会被忽略
