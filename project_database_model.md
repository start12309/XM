# 内部项目管理与交付管理系统数据库模型草案

## 目标

这份草案以 ERPNext 为底座，优先复用其已有对象：

- 项目：Project、Task、Milestone
- 成员：User、Employee、Department
- 工时：Timesheet、Timesheet Detail
- 成本：Expense Claim、Purchase Invoice、Sales Invoice、Journal Entry
- 交付：Delivery Note、File、Communication、Comment

在此基础上补充内部项目管理常见但 ERPNext 默认不足的域：

- 合同生命周期管理
- 项目成员分工与角色
- 项目预算与成本台账
- 风险登记与闭环
- 交付里程碑、验收与交付物

## 设计原则

1. 复用 ERPNext 标准对象，不重复建“员工”“工时”“费用”等基础主数据。
2. 自定义表只保存业务增强信息，并通过 ERPNext 文档名做关联。
3. 所有核心表都要有状态字段，方便工作流和审批。
4. 成本要支持“预算、承诺、实际”三层口径，避免只记实际发生额。
5. 风险和交付必须可追踪责任人、计划完成时间、关闭时间。

## 建议的模块划分

### 1. 项目域

- `pm_project_profile`：项目扩展信息
- `pm_project_member`：项目成员与角色
- `pm_project_baseline`：项目基线预算、工期、范围

### 2. 合同域

- `pm_contract`：合同主表
- `pm_contract_party`：合同主体、客户、供应商、分包方
- `pm_contract_milestone`：合同节点、付款节点、交付节点

### 3. 工时与成本域

- `pm_cost_budget`：预算台账
- `pm_cost_ledger`：成本台账
- `pm_cost_commitment`：已承诺未发生成本，例如已下采购单
- `pm_timesheet_allocation`：工时分摊到项目/合同/交付物

### 4. 风险域

- `pm_risk`：风险登记册
- `pm_risk_action`：风险应对动作

### 5. 交付域

- `pm_delivery_milestone`：交付里程碑
- `pm_delivery_artifact`：交付物清单
- `pm_acceptance_record`：验收记录

## ER 关系图

```mermaid
erDiagram
    PM_PROJECT_PROFILE ||--o{ PM_PROJECT_MEMBER : has
    PM_PROJECT_PROFILE ||--o{ PM_CONTRACT : links
    PM_PROJECT_PROFILE ||--o{ PM_PROJECT_BASELINE : baselines
    PM_PROJECT_PROFILE ||--o{ PM_COST_BUDGET : budgets
    PM_PROJECT_PROFILE ||--o{ PM_COST_LEDGER : records
    PM_PROJECT_PROFILE ||--o{ PM_RISK : tracks
    PM_PROJECT_PROFILE ||--o{ PM_DELIVERY_MILESTONE : plans
    PM_PROJECT_PROFILE ||--o{ PM_DELIVERY_ARTIFACT : delivers

    PM_CONTRACT ||--o{ PM_CONTRACT_PARTY : parties
    PM_CONTRACT ||--o{ PM_CONTRACT_MILESTONE : milestones
    PM_CONTRACT ||--o{ PM_COST_COMMITMENT : commitments
    PM_CONTRACT ||--o{ PM_COST_LEDGER : actual_costs

    PM_RISK ||--o{ PM_RISK_ACTION : actions
    PM_DELIVERY_MILESTONE ||--o{ PM_ACCEPTANCE_RECORD : acceptance
```

## 表结构说明

### pm_project_profile

项目扩展信息表，建议 1:1 关联 ERPNext 的 Project。

关键字段：

- `project_name`：ERPNext Project 名称
- `project_code`：项目编码
- `project_manager`：项目经理，对应 ERPNext User 或 Employee
- `sponsor`：项目发起人
- `delivery_type`：交付类型，按项目/产品/实施/运维
- `status`：草稿、进行中、暂停、关闭、取消

### pm_project_member

项目成员分工表，解决一个员工在一个项目下多个角色的问题。

关键字段：

- `project_name`
- `employee_name`
- `role_name`：项目经理、实施顾问、测试、财务、交付经理等
- `allocation_pct`：投入比例
- `start_date`、`end_date`
- `billing_rate`：可选，计费单价

### pm_contract

合同主表，支持一个项目绑定多个合同。

关键字段：

- `contract_no`：合同编号
- `project_name`
- `customer_name`
- `contract_type`：主合同、补充协议、分包合同、采购合同
- `sign_date`、`start_date`、`end_date`
- `currency`
- `contract_amount`：合同金额
- `tax_amount`
- `payment_terms`
- `delivery_terms`
- `status`

### pm_contract_milestone

合同节点表，既可表示交付节点，也可表示付款节点。

关键字段：

- `contract_no`
- `milestone_code`
- `milestone_type`：交付、验收、付款、审批
- `planned_date`
- `actual_date`
- `amount_due`：如是付款节点可填
- `acceptance_rule`
- `status`

### pm_cost_budget

项目预算表，建议按成本科目拆分。

关键字段：

- `project_name`
- `cost_category`：人力、采购、差旅、外包、云资源、折旧
- `budget_amount`
- `budget_currency`
- `version_no`
- `approved_by`

### pm_cost_ledger

成本台账，记录实际发生额。

关键字段：

- `project_name`
- `contract_no`
- `cost_category`
- `source_type`：工时、采购、报销、付款、分摊
- `source_doc_name`
- `occurrence_date`
- `amount`
- `tax_amount`
- `vendor_name`
- `cost_center`

### pm_cost_commitment

承诺成本表，用来管控“已承诺但尚未发生”的成本。

关键字段：

- `project_name`
- `contract_no`
- `commitment_type`：采购订单、分包合同、已批预算
- `planned_amount`
- `committed_amount`
- `open_amount`
- `due_date`
- `status`

### pm_timesheet_allocation

工时分摊表，用来把 ERPNext 的 Timesheet 进一步分摊到项目、合同、交付物或成本科目。

关键字段：

- `timesheet_name`
- `project_name`
- `contract_no`
- `delivery_code`
- `employee_name`
- `work_date`
- `hours`
- `billable_hours`
- `billing_rate`
- `cost_amount`
- `source_detail_name`

### pm_risk

风险登记册，建议按项目维度管理，也允许挂到合同和里程碑。

关键字段：

- `project_name`
- `contract_no`
- `risk_code`
- `risk_type`：范围、进度、质量、资源、成本、合规、供应链
- `probability_score`
- `impact_score`
- `severity_score`
- `owner`
- `mitigation_plan`
- `contingency_plan`
- `status`

### pm_delivery_milestone

交付里程碑表，强调交付过程和验收节点。

关键字段：

- `project_name`
- `contract_no`
- `milestone_name`
- `deliverable_type`
- `planned_start_date`
- `planned_end_date`
- `actual_start_date`
- `actual_end_date`
- `acceptance_status`

### pm_acceptance_record

验收记录表，用于保留交付确认过程。

关键字段：

- `milestone_code`
- `acceptance_date`
- `acceptor_name`
- `result`：通过、部分通过、驳回
- `defect_count`
- `rectification_deadline`

## 推荐落地方式

如果你们直接用 ERPNext：

1. 先启用 ERPNext 标准的 Project、Timesheet、Expense Claim、Purchase Invoice、Sales Invoice。
2. 只新增上面这批 `pm_*` 自定义表。
3. 通过 ERPNext 的 DocType、Workflow、Permission Profile、Notification 做审批流。
4. 用报表层把预算、承诺、实际、毛利、风险暴露、里程碑延期统一展示。

如果你们只想做 MVP：

1. 第一阶段先上 `pm_project_profile`、`pm_contract`、`pm_project_member`、`pm_cost_ledger`、`pm_risk`、`pm_delivery_milestone`。
2. 第二阶段再补 `pm_cost_budget`、`pm_cost_commitment`、`pm_acceptance_record`。
3. 等流程稳定后，再反向对接 ERPNext 的主数据和财务单据。
