-- Standalone MVP schema for internal project and delivery management.
-- Target domains: projects, contracts, members, timesheets, cost, schedule, risk, delivery, approval, billing and documents.

CREATE TABLE sys_user (
    user_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL,
    display_name VARCHAR(140) NOT NULL,
    email VARCHAR(140),
    phone VARCHAR(40),
    password_hash VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    last_login_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX uq_sys_user_username ON sys_user(username);
CREATE UNIQUE INDEX uq_sys_user_email ON sys_user(email);

CREATE TABLE sys_role (
    role_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    role_code VARCHAR(60) NOT NULL,
    role_name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX uq_sys_role_code ON sys_role(role_code);

CREATE TABLE sys_user_role (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    role_id BIGINT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sys_user_role_user
        FOREIGN KEY (user_id) REFERENCES sys_user(user_id),
    CONSTRAINT fk_sys_user_role_role
        FOREIGN KEY (role_id) REFERENCES sys_role(role_id)
);

CREATE UNIQUE INDEX uq_sys_user_role ON sys_user_role(user_id, role_id);

CREATE TABLE org_department (
    department_code VARCHAR(60) PRIMARY KEY,
    parent_department_code VARCHAR(60),
    department_name VARCHAR(140) NOT NULL,
    manager_employee_code VARCHAR(60),
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_org_department_parent
        FOREIGN KEY (parent_department_code) REFERENCES org_department(department_code)
);

CREATE TABLE hr_employee (
    employee_code VARCHAR(60) PRIMARY KEY,
    user_id BIGINT,
    department_code VARCHAR(60),
    employee_name VARCHAR(140) NOT NULL,
    employee_type VARCHAR(40) NOT NULL DEFAULT 'full_time',
    title VARCHAR(100),
    email VARCHAR(140),
    phone VARCHAR(40),
    standard_cost_rate NUMERIC(18,2),
    standard_billing_rate NUMERIC(18,2),
    hire_date DATE,
    leave_date DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_hr_employee_user
        FOREIGN KEY (user_id) REFERENCES sys_user(user_id),
    CONSTRAINT fk_hr_employee_department
        FOREIGN KEY (department_code) REFERENCES org_department(department_code)
);

CREATE INDEX idx_hr_employee_department ON hr_employee(department_code);
CREATE INDEX idx_hr_employee_user ON hr_employee(user_id);

ALTER TABLE org_department
    ADD CONSTRAINT fk_org_department_manager
    FOREIGN KEY (manager_employee_code) REFERENCES hr_employee(employee_code);

CREATE TABLE crm_customer (
    customer_code VARCHAR(60) PRIMARY KEY,
    customer_name VARCHAR(140) NOT NULL,
    customer_type VARCHAR(40) NOT NULL DEFAULT 'company',
    industry VARCHAR(80),
    contact_name VARCHAR(140),
    contact_phone VARCHAR(40),
    contact_email VARCHAR(140),
    billing_address TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_crm_customer_name ON crm_customer(customer_name);

CREATE TABLE scm_supplier (
    supplier_code VARCHAR(60) PRIMARY KEY,
    supplier_name VARCHAR(140) NOT NULL,
    supplier_type VARCHAR(40) NOT NULL DEFAULT 'company',
    contact_name VARCHAR(140),
    contact_phone VARCHAR(40),
    contact_email VARCHAR(140),
    billing_address TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_scm_supplier_name ON scm_supplier(supplier_name);

CREATE TABLE pm_project_profile (
    project_name VARCHAR(140) PRIMARY KEY,
    project_code VARCHAR(60) NOT NULL,
    customer_code VARCHAR(60),
    owning_department_code VARCHAR(60),
    project_manager_employee_code VARCHAR(60),
    project_manager VARCHAR(140),
    sponsor VARCHAR(140),
    delivery_type VARCHAR(40) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    planned_start_date DATE,
    planned_end_date DATE,
    actual_start_date DATE,
    actual_end_date DATE,
    budget_currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_project_profile_customer
        FOREIGN KEY (customer_code) REFERENCES crm_customer(customer_code),
    CONSTRAINT fk_pm_project_profile_department
        FOREIGN KEY (owning_department_code) REFERENCES org_department(department_code),
    CONSTRAINT fk_pm_project_profile_manager
        FOREIGN KEY (project_manager_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE UNIQUE INDEX uq_pm_project_profile_code ON pm_project_profile(project_code);
CREATE INDEX idx_pm_project_profile_customer ON pm_project_profile(customer_code);
CREATE INDEX idx_pm_project_profile_manager ON pm_project_profile(project_manager_employee_code);

CREATE TABLE pm_project_member (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    employee_code VARCHAR(60),
    employee_name VARCHAR(140) NOT NULL,
    role_name VARCHAR(80) NOT NULL,
    allocation_pct NUMERIC(5,2) NOT NULL DEFAULT 100,
    billing_rate NUMERIC(18,2),
    start_date DATE,
    end_date DATE,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_project_member_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_project_member_employee
        FOREIGN KEY (employee_code) REFERENCES hr_employee(employee_code)
);

CREATE INDEX idx_pm_project_member_project ON pm_project_member(project_name);
CREATE INDEX idx_pm_project_member_employee ON pm_project_member(employee_name);
CREATE INDEX idx_pm_project_member_employee_code ON pm_project_member(employee_code);

CREATE TABLE pm_contract (
    contract_no VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    customer_code VARCHAR(60),
    supplier_code VARCHAR(60),
    customer_name VARCHAR(140) NOT NULL,
    contract_type VARCHAR(40) NOT NULL,
    sign_date DATE,
    start_date DATE,
    end_date DATE,
    currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    contract_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    tax_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    payment_terms TEXT,
    delivery_terms TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    approval_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_contract_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_contract_customer
        FOREIGN KEY (customer_code) REFERENCES crm_customer(customer_code),
    CONSTRAINT fk_pm_contract_supplier
        FOREIGN KEY (supplier_code) REFERENCES scm_supplier(supplier_code)
);

CREATE INDEX idx_pm_contract_project ON pm_contract(project_name);
CREATE INDEX idx_pm_contract_customer ON pm_contract(customer_name);
CREATE INDEX idx_pm_contract_customer_code ON pm_contract(customer_code);
CREATE INDEX idx_pm_contract_supplier_code ON pm_contract(supplier_code);

CREATE TABLE pm_contract_party (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    contract_no VARCHAR(80) NOT NULL,
    party_role VARCHAR(40) NOT NULL,
    party_name VARCHAR(140) NOT NULL,
    contact_name VARCHAR(140),
    contact_phone VARCHAR(40),
    contact_email VARCHAR(140),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_contract_party_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE INDEX idx_pm_contract_party_contract ON pm_contract_party(contract_no);

CREATE TABLE pm_contract_milestone (
    milestone_code VARCHAR(80) PRIMARY KEY,
    contract_no VARCHAR(80) NOT NULL,
    milestone_type VARCHAR(40) NOT NULL,
    milestone_name VARCHAR(140) NOT NULL,
    planned_date DATE,
    actual_date DATE,
    amount_due NUMERIC(18,2) NOT NULL DEFAULT 0,
    acceptance_rule TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'planned',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_contract_milestone_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE INDEX idx_pm_contract_milestone_contract ON pm_contract_milestone(contract_no);

CREATE TABLE pm_invoice (
    invoice_no VARCHAR(80) PRIMARY KEY,
    contract_no VARCHAR(80) NOT NULL,
    project_name VARCHAR(140) NOT NULL,
    customer_code VARCHAR(60),
    invoice_type VARCHAR(40) NOT NULL DEFAULT 'sales',
    invoice_date DATE NOT NULL,
    due_date DATE,
    currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    invoice_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    tax_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    paid_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    approval_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_invoice_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    CONSTRAINT fk_pm_invoice_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_invoice_customer
        FOREIGN KEY (customer_code) REFERENCES crm_customer(customer_code)
);

CREATE INDEX idx_pm_invoice_contract ON pm_invoice(contract_no);
CREATE INDEX idx_pm_invoice_project ON pm_invoice(project_name);
CREATE INDEX idx_pm_invoice_customer ON pm_invoice(customer_code);
CREATE INDEX idx_pm_invoice_due_date ON pm_invoice(due_date);

CREATE TABLE pm_payment (
    payment_no VARCHAR(80) PRIMARY KEY,
    invoice_no VARCHAR(80),
    contract_no VARCHAR(80) NOT NULL,
    project_name VARCHAR(140) NOT NULL,
    payment_type VARCHAR(40) NOT NULL DEFAULT 'receipt',
    payment_date DATE NOT NULL,
    currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    payment_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    payment_method VARCHAR(40),
    payer_name VARCHAR(140),
    payee_name VARCHAR(140),
    status VARCHAR(20) NOT NULL DEFAULT 'confirmed',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_payment_invoice
        FOREIGN KEY (invoice_no) REFERENCES pm_invoice(invoice_no),
    CONSTRAINT fk_pm_payment_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    CONSTRAINT fk_pm_payment_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name)
);

CREATE INDEX idx_pm_payment_invoice ON pm_payment(invoice_no);
CREATE INDEX idx_pm_payment_contract ON pm_payment(contract_no);
CREATE INDEX idx_pm_payment_project ON pm_payment(project_name);
CREATE INDEX idx_pm_payment_date ON pm_payment(payment_date);

CREATE TABLE pm_project_baseline (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    baseline_version VARCHAR(30) NOT NULL,
    baseline_scope TEXT,
    baseline_budget NUMERIC(18,2) NOT NULL DEFAULT 0,
    baseline_duration_days INTEGER,
    approved_by VARCHAR(140),
    approved_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_project_baseline_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name)
);

CREATE UNIQUE INDEX uq_pm_project_baseline_version ON pm_project_baseline(project_name, baseline_version);

CREATE TABLE pm_task (
    task_code VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    parent_task_code VARCHAR(80),
    delivery_code VARCHAR(80),
    task_name VARCHAR(200) NOT NULL,
    task_type VARCHAR(40) NOT NULL DEFAULT 'task',
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    owner_employee_code VARCHAR(60),
    planned_start_date DATE,
    planned_end_date DATE,
    actual_start_date DATE,
    actual_end_date DATE,
    planned_hours NUMERIC(10,2) NOT NULL DEFAULT 0,
    actual_hours NUMERIC(10,2) NOT NULL DEFAULT 0,
    progress_pct NUMERIC(5,2) NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'todo',
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_task_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_task_parent
        FOREIGN KEY (parent_task_code) REFERENCES pm_task(task_code),
    CONSTRAINT fk_pm_task_owner
        FOREIGN KEY (owner_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE INDEX idx_pm_task_project ON pm_task(project_name);
CREATE INDEX idx_pm_task_parent ON pm_task(parent_task_code);
CREATE INDEX idx_pm_task_owner ON pm_task(owner_employee_code);
CREATE INDEX idx_pm_task_dates ON pm_task(planned_start_date, planned_end_date);

CREATE TABLE pm_task_dependency (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    predecessor_task_code VARCHAR(80) NOT NULL,
    successor_task_code VARCHAR(80) NOT NULL,
    dependency_type VARCHAR(20) NOT NULL DEFAULT 'finish_to_start',
    lag_days INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_task_dependency_predecessor
        FOREIGN KEY (predecessor_task_code) REFERENCES pm_task(task_code),
    CONSTRAINT fk_pm_task_dependency_successor
        FOREIGN KEY (successor_task_code) REFERENCES pm_task(task_code)
);

CREATE UNIQUE INDEX uq_pm_task_dependency ON pm_task_dependency(predecessor_task_code, successor_task_code);

CREATE TABLE pm_change_request (
    change_code VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    contract_no VARCHAR(80),
    requested_by_employee_code VARCHAR(60),
    owner_employee_code VARCHAR(60),
    change_type VARCHAR(40) NOT NULL,
    change_title VARCHAR(200) NOT NULL,
    change_description TEXT,
    scope_impact TEXT,
    schedule_impact_days INTEGER NOT NULL DEFAULT 0,
    cost_impact_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    revenue_impact_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    status VARCHAR(20) NOT NULL DEFAULT 'submitted',
    approval_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    requested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    approved_at TIMESTAMP NULL,
    closed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_change_request_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_change_request_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    CONSTRAINT fk_pm_change_request_requester
        FOREIGN KEY (requested_by_employee_code) REFERENCES hr_employee(employee_code),
    CONSTRAINT fk_pm_change_request_owner
        FOREIGN KEY (owner_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE INDEX idx_pm_change_request_project ON pm_change_request(project_name);
CREATE INDEX idx_pm_change_request_contract ON pm_change_request(contract_no);
CREATE INDEX idx_pm_change_request_status ON pm_change_request(status, approval_status);

CREATE TABLE pm_cost_budget (
    budget_id VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    cost_category VARCHAR(60) NOT NULL,
    budget_currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    budget_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    version_no INTEGER NOT NULL DEFAULT 1,
    approved_by VARCHAR(140),
    approved_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_cost_budget_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name)
);

CREATE INDEX idx_pm_cost_budget_project ON pm_cost_budget(project_name);

CREATE TABLE pm_cost_commitment (
    commitment_id VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    contract_no VARCHAR(80),
    commitment_type VARCHAR(40) NOT NULL,
    planned_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    committed_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    open_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    due_date DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_cost_commitment_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_cost_commitment_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE INDEX idx_pm_cost_commitment_project ON pm_cost_commitment(project_name);
CREATE INDEX idx_pm_cost_commitment_contract ON pm_cost_commitment(contract_no);

CREATE TABLE pm_cost_ledger (
    cost_entry_id VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    contract_no VARCHAR(80),
    cost_category VARCHAR(60) NOT NULL,
    source_type VARCHAR(40) NOT NULL,
    source_doc_name VARCHAR(140),
    occurrence_date DATE NOT NULL,
    currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    tax_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    vendor_name VARCHAR(140),
    cost_center VARCHAR(140),
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_cost_ledger_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_cost_ledger_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE INDEX idx_pm_cost_ledger_project ON pm_cost_ledger(project_name);
CREATE INDEX idx_pm_cost_ledger_contract ON pm_cost_ledger(contract_no);
CREATE INDEX idx_pm_cost_ledger_date ON pm_cost_ledger(occurrence_date);

CREATE TABLE pm_risk (
    risk_code VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    contract_no VARCHAR(80),
    risk_type VARCHAR(40) NOT NULL,
    risk_title VARCHAR(200) NOT NULL,
    risk_description TEXT,
    probability_score INTEGER NOT NULL DEFAULT 1,
    impact_score INTEGER NOT NULL DEFAULT 1,
    severity_score INTEGER NOT NULL DEFAULT 1,
    owner VARCHAR(140),
    mitigation_plan TEXT,
    contingency_plan TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    identified_at DATE,
    target_close_date DATE,
    closed_at DATE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_risk_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_risk_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE INDEX idx_pm_risk_project ON pm_risk(project_name);
CREATE INDEX idx_pm_risk_contract ON pm_risk(contract_no);

CREATE TABLE pm_risk_action (
    action_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    risk_code VARCHAR(80) NOT NULL,
    action_title VARCHAR(200) NOT NULL,
    action_owner VARCHAR(140),
    planned_date DATE,
    actual_date DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    action_note TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_risk_action_risk
        FOREIGN KEY (risk_code) REFERENCES pm_risk(risk_code)
);

CREATE INDEX idx_pm_risk_action_risk ON pm_risk_action(risk_code);

CREATE TABLE pm_delivery_milestone (
    delivery_code VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    contract_no VARCHAR(80),
    milestone_name VARCHAR(140) NOT NULL,
    deliverable_type VARCHAR(40) NOT NULL,
    planned_start_date DATE,
    planned_end_date DATE,
    actual_start_date DATE,
    actual_end_date DATE,
    acceptance_status VARCHAR(20) NOT NULL DEFAULT 'planned',
    owner VARCHAR(140),
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_delivery_milestone_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_delivery_milestone_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE INDEX idx_pm_delivery_milestone_project ON pm_delivery_milestone(project_name);
CREATE INDEX idx_pm_delivery_milestone_contract ON pm_delivery_milestone(contract_no);

CREATE TABLE pm_delivery_artifact (
    artifact_id VARCHAR(80) PRIMARY KEY,
    delivery_code VARCHAR(80) NOT NULL,
    artifact_name VARCHAR(200) NOT NULL,
    artifact_type VARCHAR(60) NOT NULL,
    file_name VARCHAR(255),
    file_url VARCHAR(500),
    version_no VARCHAR(30),
    owner VARCHAR(140),
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_delivery_artifact_delivery
        FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code)
);

CREATE INDEX idx_pm_delivery_artifact_delivery ON pm_delivery_artifact(delivery_code);

ALTER TABLE pm_task
    ADD CONSTRAINT fk_pm_task_delivery
    FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code);

CREATE TABLE pm_issue (
    issue_code VARCHAR(80) PRIMARY KEY,
    project_name VARCHAR(140) NOT NULL,
    task_code VARCHAR(80),
    delivery_code VARCHAR(80),
    issue_type VARCHAR(40) NOT NULL DEFAULT 'issue',
    issue_title VARCHAR(200) NOT NULL,
    issue_description TEXT,
    severity VARCHAR(20) NOT NULL DEFAULT 'medium',
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    reporter_employee_code VARCHAR(60),
    assignee_employee_code VARCHAR(60),
    found_date DATE,
    due_date DATE,
    resolved_at TIMESTAMP NULL,
    closed_at TIMESTAMP NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    resolution_note TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_issue_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_issue_task
        FOREIGN KEY (task_code) REFERENCES pm_task(task_code),
    CONSTRAINT fk_pm_issue_delivery
        FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code),
    CONSTRAINT fk_pm_issue_reporter
        FOREIGN KEY (reporter_employee_code) REFERENCES hr_employee(employee_code),
    CONSTRAINT fk_pm_issue_assignee
        FOREIGN KEY (assignee_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE INDEX idx_pm_issue_project ON pm_issue(project_name);
CREATE INDEX idx_pm_issue_task ON pm_issue(task_code);
CREATE INDEX idx_pm_issue_delivery ON pm_issue(delivery_code);
CREATE INDEX idx_pm_issue_assignee ON pm_issue(assignee_employee_code);
CREATE INDEX idx_pm_issue_status ON pm_issue(status, severity, priority);

CREATE TABLE pm_timesheet_allocation (
    allocation_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    timesheet_name VARCHAR(140) NOT NULL,
    project_name VARCHAR(140) NOT NULL,
    contract_no VARCHAR(80),
    delivery_code VARCHAR(80),
    task_code VARCHAR(80),
    employee_code VARCHAR(60),
    employee_name VARCHAR(140) NOT NULL,
    work_date DATE NOT NULL,
    hours NUMERIC(8,2) NOT NULL DEFAULT 0,
    billable_hours NUMERIC(8,2) NOT NULL DEFAULT 0,
    billing_rate NUMERIC(18,2),
    cost_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    source_detail_name VARCHAR(140),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_timesheet_allocation_project
        FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    CONSTRAINT fk_pm_timesheet_allocation_contract
        FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    CONSTRAINT fk_pm_timesheet_allocation_delivery
        FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code),
    CONSTRAINT fk_pm_timesheet_allocation_task
        FOREIGN KEY (task_code) REFERENCES pm_task(task_code),
    CONSTRAINT fk_pm_timesheet_allocation_employee
        FOREIGN KEY (employee_code) REFERENCES hr_employee(employee_code)
);

CREATE INDEX idx_pm_timesheet_allocation_project ON pm_timesheet_allocation(project_name);
CREATE INDEX idx_pm_timesheet_allocation_contract ON pm_timesheet_allocation(contract_no);
CREATE INDEX idx_pm_timesheet_allocation_delivery ON pm_timesheet_allocation(delivery_code);
CREATE INDEX idx_pm_timesheet_allocation_employee ON pm_timesheet_allocation(employee_name);
CREATE INDEX idx_pm_timesheet_allocation_task ON pm_timesheet_allocation(task_code);
CREATE INDEX idx_pm_timesheet_allocation_employee_code ON pm_timesheet_allocation(employee_code);

CREATE TABLE pm_acceptance_record (
    acceptance_id VARCHAR(80) PRIMARY KEY,
    delivery_code VARCHAR(80) NOT NULL,
    acceptance_date DATE,
    acceptor_name VARCHAR(140),
    result VARCHAR(20) NOT NULL DEFAULT 'pending',
    defect_count INTEGER NOT NULL DEFAULT 0,
    rectification_deadline DATE,
    acceptance_note TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pm_acceptance_record_delivery
        FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code)
);

CREATE INDEX idx_pm_acceptance_record_delivery ON pm_acceptance_record(delivery_code);

CREATE TABLE wf_approval_record (
    approval_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    ref_type VARCHAR(60) NOT NULL,
    ref_id VARCHAR(140) NOT NULL,
    approval_step VARCHAR(80) NOT NULL,
    approver_user_id BIGINT,
    approver_employee_code VARCHAR(60),
    decision VARCHAR(20) NOT NULL DEFAULT 'pending',
    comment TEXT,
    decided_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_wf_approval_record_user
        FOREIGN KEY (approver_user_id) REFERENCES sys_user(user_id),
    CONSTRAINT fk_wf_approval_record_employee
        FOREIGN KEY (approver_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE INDEX idx_wf_approval_record_ref ON wf_approval_record(ref_type, ref_id);
CREATE INDEX idx_wf_approval_record_approver ON wf_approval_record(approver_user_id);
CREATE INDEX idx_wf_approval_record_decision ON wf_approval_record(decision);

CREATE TABLE doc_attachment (
    attachment_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    ref_type VARCHAR(60) NOT NULL,
    ref_id VARCHAR(140) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_url VARCHAR(500) NOT NULL,
    file_type VARCHAR(80),
    file_size_bytes BIGINT,
    checksum VARCHAR(128),
    uploaded_by_user_id BIGINT,
    uploaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_doc_attachment_user
        FOREIGN KEY (uploaded_by_user_id) REFERENCES sys_user(user_id)
);

CREATE INDEX idx_doc_attachment_ref ON doc_attachment(ref_type, ref_id);
CREATE INDEX idx_doc_attachment_user ON doc_attachment(uploaded_by_user_id);
