# 交付说明

## 1. 外网网站

部署到 Render 后，把 Render 生成的网站地址发给对方，例如：

```text
https://your-project-name.onrender.com
```

对方打开这个链接即可访问系统，无需在本地运行代码。

Render 部署配置：

```text
Runtime: Python
Build Command: pip install -r requirements.txt
Start Command: python XM.py serve --host 0.0.0.0 --port $PORT
```

## 2. 数据库交付物

本项目提供两种数据库交付物：

```text
schema.sql
project_delivery_mvp.db
```

说明：

- `schema.sql` 是完整数据库建表脚本，适合评审数据库设计。
- `project_delivery_mvp.db` 是 SQLite 演示数据库，包含初始化后的演示数据。

如果对方只要求数据库设计，提交 `schema.sql` 即可。

如果对方希望直接查看演示数据，同时提交 `project_delivery_mvp.db`。

## 3. 建议提交内容

建议最终提交：

```text
外网访问链接：https://your-project-name.onrender.com
数据库脚本：schema.sql
演示数据库：project_delivery_mvp.db
项目说明：README.md
交付说明：DELIVERY.md
核心代码：XM.py
```

## 4. 注意事项

Render 免费服务可能会休眠，第一次打开链接可能需要等待几十秒。

当前系统是 MVP 演示版本，使用 SQLite 数据库，适合评审和功能演示。正式生产使用建议迁移到 MySQL 或 PostgreSQL。
