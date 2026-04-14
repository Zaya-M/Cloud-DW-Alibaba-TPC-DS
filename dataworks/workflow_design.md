# ============================================================
# 文件：dataworks/workflow_design.md
# 作用：DataWorks 工作流设计说明
# 这个文件记录你在DataWorks中手动配置的工作流截图和说明
# 面试时这是展示"云平台经验"的核心材料
# ============================================================

DATAWORKS_GUIDE = """
# DataWorks 工作流配置指南

## 为什么要在 DataWorks 里配置工作流？

虽然我们有 Python 代码可以执行 ETL，但在真实工作中，
数据工程师通常用 DataWorks 的可视化工作流来管理调度——
这样非技术人员也能看到数据流向，出问题也容易排查。

在 DataWorks 配置工作流后，可以截图放进 README，
向面试官展示你真正用过阿里云生产环境工具。

## 配置步骤

### Step 1：登录 DataWorks 控制台
地址：https://dataworks.aliyun.com
进入你的工作空间 → 数据开发 (DataStudio)

### Step 2：创建 ODPS SQL 节点
在左侧 → 新建节点 → ODPS SQL
分别创建以下节点（对应你的 SQL 文件）：

节点名称              | 对应SQL文件
ods_to_dwd_store_sales | sql/etl/ods_to_dwd.sql
dwd_to_dws_sales       | sql/etl/dwd_to_dws.sql（月度品类汇总部分）
dwd_to_dws_brand       | sql/etl/dwd_to_dws.sql（品牌排行部分）
dws_to_ads_trend       | sql/etl/dws_to_ads.sql（月度趋势部分）
dws_to_ads_top10       | sql/etl/dws_to_ads.sql（TOP10品类部分）
dws_to_ads_kpi         | sql/etl/dws_to_ads.sql（KPI汇总部分）

### Step 3：设置调度参数
每个节点的调度参数设置：
- 业务日期：${bizdate}（DataWorks系统参数，自动传入）
- 将 ${ds} 映射到 ${bizdate} 取年月：${yyyyMM}

### Step 4：配置节点依赖关系（这是最重要的截图！）
在 DataWorks 中，把节点按以下顺序连线：

ods_to_dwd_store_sales
         ↓
dwd_to_dws_sales ──→ dwd_to_dws_brand
         ↓                    ↓
dws_to_ads_trend         （合并）
dws_to_ads_top10              ↓
dws_to_ads_kpi         （全部完成）

### Step 5：截图（最重要！）
截图内容：
1. DataWorks 工作流画布截图（显示节点依赖图）
2. 某个节点的 SQL 代码截图
3. 运行成功后的绿色状态截图
4. MaxCompute 表数据预览截图（点进去看几行数据）

把这4张截图放进 README，这就是最有说服力的云平台经验证明。

### Step 6：调度配置
- 调度类型：月调度（每月1号0点自动触发）
- 或：手动触发（用于演示）

## 不在DataWorks配置的替代方案
如果阿里云配置遇到困难，可以：
1. 先用 Python main.py 跑通 ETL
2. 截图 main.py 的运行日志（显示亿级数据处理）
3. 在 DataWorks 界面手动执行一次 SQL 并截图
4. 这样也可以说"数据开发在 DataWorks 中执行，ETL 逻辑用 Python 封装"
"""
