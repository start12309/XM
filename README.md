# 内部项目管理与交付管理系统 MVP

本项目是一个用于候选人评审和内部 PoC 的轻量 MVP，目标是管理项目、合同、成员、工时、成本、进度风险和交付过程。

## 运行方式

当前版本使用 Python 标准库和 SQLite，无需安装 Flask/FastAPI。

```powershell
D:\anaconda\envs\DOgrasping\python.exe XM.py seed
D:\anaconda\envs\DOgrasping\python.exe XM.py serve --port 8000
```

浏览器访问：

```text
http://127.0.0.1:8000
```

也可以查看 JSON 看板：

```powershell
D:\anaconda\envs\DOgrasping\python.exe XM.py dashboard
```

## 功能范围

已实现：

- 项目组合看板：项目数、合同金额、开票、收款、成本、风险、审批。
- 项目详情页：项目基本信息、合同、发票、收款、任务、风险、交付、问题、成员、附件、成本汇总。
- 快速录入：项目、任务、风险、工时、发票、收款、审批、附件路径。
- 审批动作：提交审批、通过、驳回；变更申请审批会同步更新状态。
- 金额校验：开票金额不能超过合同金额，收款金额不能超过发票未收余额。
- 预警：预算超支、任务延期、高危风险。
- 附件管理：模拟文件上传，记录文件名和文件路径。

未实现：

- 正式登录鉴权。
- 真正的文件二进制上传。
- 多租户、审计日志、消息通知。
- 生产级部署和数据库迁移。

## 数据库说明

`schema.sql` 是 MySQL/MariaDB 风格的完整业务库设计。`XM.py` 内置 SQLite 建表脚本，已补齐与 `schema.sql` 对应的 30 张核心表：

- 基础主数据：`sys_user`、`sys_role`、`sys_user_role`、`org_department`、`hr_employee`
- 客户供应商：`crm_customer`、`scm_supplier`
- 项目：`pm_project_profile`、`pm_project_member`、`pm_project_baseline`、`pm_task`、`pm_task_dependency`
- 合同回款：`pm_contract`、`pm_contract_party`、`pm_contract_milestone`、`pm_invoice`、`pm_payment`
- 成本工时：`pm_cost_budget`、`pm_cost_commitment`、`pm_cost_ledger`、`pm_timesheet_allocation`
- 风险问题：`pm_risk`、`pm_risk_action`、`pm_issue`
- 交付验收：`pm_delivery_milestone`、`pm_delivery_artifact`、`pm_acceptance_record`
- 流程附件：`pm_change_request`、`wf_approval_record`、`doc_attachment`

SQLite 数据库文件默认生成在：

```text
project_delivery_mvp.db
```

## 评审说明

这个 MVP 适合展示：

- AI 辅助业务建模能力。
- 从需求到数据库再到可运行原型的落地能力。
- 项目、合同、工时、成本、风险、交付之间的数据闭环。

后续若要真实上线，建议迁移到 Flask/FastAPI + MySQL/PostgreSQL，并增加登录权限、接口测试、迁移脚本和部署流水线。
