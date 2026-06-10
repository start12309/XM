from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import date
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "project_delivery_mvp.db"


SQLITE_SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sys_user (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    password_hash TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    last_login_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sys_role (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_code TEXT NOT NULL UNIQUE,
    role_name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sys_user_role (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES sys_user(user_id),
    FOREIGN KEY (role_id) REFERENCES sys_role(role_id)
);

CREATE TABLE IF NOT EXISTS org_department (
    department_code TEXT PRIMARY KEY,
    parent_department_code TEXT,
    department_name TEXT NOT NULL,
    manager_employee_code TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_department_code) REFERENCES org_department(department_code)
);

CREATE TABLE IF NOT EXISTS hr_employee (
    employee_code TEXT PRIMARY KEY,
    user_id INTEGER,
    department_code TEXT,
    employee_name TEXT NOT NULL,
    employee_type TEXT NOT NULL DEFAULT 'full_time',
    title TEXT,
    email TEXT,
    phone TEXT,
    standard_cost_rate REAL,
    standard_billing_rate REAL,
    hire_date TEXT,
    leave_date TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES sys_user(user_id),
    FOREIGN KEY (department_code) REFERENCES org_department(department_code)
);

CREATE TABLE IF NOT EXISTS crm_customer (
    customer_code TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    customer_type TEXT NOT NULL DEFAULT 'company',
    industry TEXT,
    contact_name TEXT,
    contact_phone TEXT,
    contact_email TEXT,
    billing_address TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scm_supplier (
    supplier_code TEXT PRIMARY KEY,
    supplier_name TEXT NOT NULL,
    supplier_type TEXT NOT NULL DEFAULT 'company',
    contact_name TEXT,
    contact_phone TEXT,
    contact_email TEXT,
    billing_address TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pm_project_profile (
    project_name TEXT PRIMARY KEY,
    project_code TEXT NOT NULL UNIQUE,
    customer_code TEXT,
    owning_department_code TEXT,
    project_manager_employee_code TEXT,
    project_manager TEXT,
    sponsor TEXT,
    delivery_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    planned_start_date TEXT,
    planned_end_date TEXT,
    actual_start_date TEXT,
    actual_end_date TEXT,
    budget_currency TEXT NOT NULL DEFAULT 'CNY',
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_code) REFERENCES crm_customer(customer_code),
    FOREIGN KEY (owning_department_code) REFERENCES org_department(department_code),
    FOREIGN KEY (project_manager_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE TABLE IF NOT EXISTS pm_project_member (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    employee_code TEXT,
    employee_name TEXT NOT NULL,
    role_name TEXT NOT NULL,
    allocation_pct REAL NOT NULL DEFAULT 100,
    billing_rate REAL,
    start_date TEXT,
    end_date TEXT,
    is_primary INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (employee_code) REFERENCES hr_employee(employee_code)
);

CREATE TABLE IF NOT EXISTS pm_contract (
    contract_no TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    customer_code TEXT,
    supplier_code TEXT,
    customer_name TEXT NOT NULL,
    contract_type TEXT NOT NULL,
    sign_date TEXT,
    start_date TEXT,
    end_date TEXT,
    currency TEXT NOT NULL DEFAULT 'CNY',
    contract_amount REAL NOT NULL DEFAULT 0,
    tax_amount REAL NOT NULL DEFAULT 0,
    payment_terms TEXT,
    delivery_terms TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    approval_status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (customer_code) REFERENCES crm_customer(customer_code),
    FOREIGN KEY (supplier_code) REFERENCES scm_supplier(supplier_code)
);

CREATE TABLE IF NOT EXISTS pm_contract_party (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contract_no TEXT NOT NULL,
    party_role TEXT NOT NULL,
    party_name TEXT NOT NULL,
    contact_name TEXT,
    contact_phone TEXT,
    contact_email TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE TABLE IF NOT EXISTS pm_contract_milestone (
    milestone_code TEXT PRIMARY KEY,
    contract_no TEXT NOT NULL,
    milestone_type TEXT NOT NULL,
    milestone_name TEXT NOT NULL,
    planned_date TEXT,
    actual_date TEXT,
    amount_due REAL NOT NULL DEFAULT 0,
    acceptance_rule TEXT,
    status TEXT NOT NULL DEFAULT 'planned',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE TABLE IF NOT EXISTS pm_invoice (
    invoice_no TEXT PRIMARY KEY,
    contract_no TEXT NOT NULL,
    project_name TEXT NOT NULL,
    customer_code TEXT,
    invoice_type TEXT NOT NULL DEFAULT 'sales',
    invoice_date TEXT NOT NULL,
    due_date TEXT,
    currency TEXT NOT NULL DEFAULT 'CNY',
    invoice_amount REAL NOT NULL DEFAULT 0,
    tax_amount REAL NOT NULL DEFAULT 0,
    paid_amount REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'draft',
    approval_status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (customer_code) REFERENCES crm_customer(customer_code)
);

CREATE TABLE IF NOT EXISTS pm_payment (
    payment_no TEXT PRIMARY KEY,
    invoice_no TEXT,
    contract_no TEXT NOT NULL,
    project_name TEXT NOT NULL,
    payment_type TEXT NOT NULL DEFAULT 'receipt',
    payment_date TEXT NOT NULL,
    currency TEXT NOT NULL DEFAULT 'CNY',
    payment_amount REAL NOT NULL DEFAULT 0,
    payment_method TEXT,
    payer_name TEXT,
    payee_name TEXT,
    status TEXT NOT NULL DEFAULT 'confirmed',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (invoice_no) REFERENCES pm_invoice(invoice_no),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name)
);

CREATE TABLE IF NOT EXISTS pm_project_baseline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    baseline_version TEXT NOT NULL,
    baseline_scope TEXT,
    baseline_budget REAL NOT NULL DEFAULT 0,
    baseline_duration_days INTEGER,
    approved_by TEXT,
    approved_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(project_name, baseline_version),
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name)
);

CREATE TABLE IF NOT EXISTS pm_task (
    task_code TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    parent_task_code TEXT,
    delivery_code TEXT,
    task_name TEXT NOT NULL,
    task_type TEXT NOT NULL DEFAULT 'task',
    priority TEXT NOT NULL DEFAULT 'medium',
    owner_employee_code TEXT,
    planned_start_date TEXT,
    planned_end_date TEXT,
    actual_start_date TEXT,
    actual_end_date TEXT,
    planned_hours REAL NOT NULL DEFAULT 0,
    actual_hours REAL NOT NULL DEFAULT 0,
    progress_pct REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'todo',
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (parent_task_code) REFERENCES pm_task(task_code),
    FOREIGN KEY (owner_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE TABLE IF NOT EXISTS pm_task_dependency (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    predecessor_task_code TEXT NOT NULL,
    successor_task_code TEXT NOT NULL,
    dependency_type TEXT NOT NULL DEFAULT 'finish_to_start',
    lag_days INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(predecessor_task_code, successor_task_code),
    FOREIGN KEY (predecessor_task_code) REFERENCES pm_task(task_code),
    FOREIGN KEY (successor_task_code) REFERENCES pm_task(task_code)
);

CREATE TABLE IF NOT EXISTS pm_cost_budget (
    budget_id TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    cost_category TEXT NOT NULL,
    budget_currency TEXT NOT NULL DEFAULT 'CNY',
    budget_amount REAL NOT NULL DEFAULT 0,
    version_no INTEGER NOT NULL DEFAULT 1,
    approved_by TEXT,
    approved_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name)
);

CREATE TABLE IF NOT EXISTS pm_cost_commitment (
    commitment_id TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    contract_no TEXT,
    commitment_type TEXT NOT NULL,
    planned_amount REAL NOT NULL DEFAULT 0,
    committed_amount REAL NOT NULL DEFAULT 0,
    open_amount REAL NOT NULL DEFAULT 0,
    due_date TEXT,
    status TEXT NOT NULL DEFAULT 'open',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE TABLE IF NOT EXISTS pm_cost_ledger (
    cost_entry_id TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    contract_no TEXT,
    cost_category TEXT NOT NULL,
    source_type TEXT NOT NULL,
    source_doc_name TEXT,
    occurrence_date TEXT NOT NULL,
    currency TEXT NOT NULL DEFAULT 'CNY',
    amount REAL NOT NULL DEFAULT 0,
    tax_amount REAL NOT NULL DEFAULT 0,
    vendor_name TEXT,
    cost_center TEXT,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE TABLE IF NOT EXISTS pm_timesheet_allocation (
    allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    timesheet_name TEXT NOT NULL,
    project_name TEXT NOT NULL,
    contract_no TEXT,
    delivery_code TEXT,
    task_code TEXT,
    employee_code TEXT,
    employee_name TEXT NOT NULL,
    work_date TEXT NOT NULL,
    hours REAL NOT NULL DEFAULT 0,
    billable_hours REAL NOT NULL DEFAULT 0,
    billing_rate REAL,
    cost_amount REAL NOT NULL DEFAULT 0,
    source_detail_name TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    FOREIGN KEY (task_code) REFERENCES pm_task(task_code),
    FOREIGN KEY (employee_code) REFERENCES hr_employee(employee_code)
);

CREATE TABLE IF NOT EXISTS pm_risk (
    risk_code TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    contract_no TEXT,
    risk_type TEXT NOT NULL,
    risk_title TEXT NOT NULL,
    risk_description TEXT,
    probability_score INTEGER NOT NULL DEFAULT 1,
    impact_score INTEGER NOT NULL DEFAULT 1,
    severity_score INTEGER NOT NULL DEFAULT 1,
    owner TEXT,
    mitigation_plan TEXT,
    contingency_plan TEXT,
    status TEXT NOT NULL DEFAULT 'open',
    identified_at TEXT,
    target_close_date TEXT,
    closed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE TABLE IF NOT EXISTS pm_risk_action (
    action_id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_code TEXT NOT NULL,
    action_title TEXT NOT NULL,
    action_owner TEXT,
    planned_date TEXT,
    actual_date TEXT,
    status TEXT NOT NULL DEFAULT 'open',
    action_note TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (risk_code) REFERENCES pm_risk(risk_code)
);

CREATE TABLE IF NOT EXISTS pm_delivery_milestone (
    delivery_code TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    contract_no TEXT,
    milestone_name TEXT NOT NULL,
    deliverable_type TEXT NOT NULL,
    planned_start_date TEXT,
    planned_end_date TEXT,
    actual_start_date TEXT,
    actual_end_date TEXT,
    acceptance_status TEXT NOT NULL DEFAULT 'planned',
    owner TEXT,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no)
);

CREATE TABLE IF NOT EXISTS pm_delivery_artifact (
    artifact_id TEXT PRIMARY KEY,
    delivery_code TEXT NOT NULL,
    artifact_name TEXT NOT NULL,
    artifact_type TEXT NOT NULL,
    file_name TEXT,
    file_url TEXT,
    version_no TEXT,
    owner TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code)
);

CREATE TABLE IF NOT EXISTS pm_acceptance_record (
    acceptance_id TEXT PRIMARY KEY,
    delivery_code TEXT NOT NULL,
    acceptance_date TEXT,
    acceptor_name TEXT,
    result TEXT NOT NULL DEFAULT 'pending',
    defect_count INTEGER NOT NULL DEFAULT 0,
    rectification_deadline TEXT,
    acceptance_note TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code)
);

CREATE TABLE IF NOT EXISTS pm_change_request (
    change_code TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    contract_no TEXT,
    requested_by_employee_code TEXT,
    owner_employee_code TEXT,
    change_type TEXT NOT NULL,
    change_title TEXT NOT NULL,
    change_description TEXT,
    scope_impact TEXT,
    schedule_impact_days INTEGER NOT NULL DEFAULT 0,
    cost_impact_amount REAL NOT NULL DEFAULT 0,
    revenue_impact_amount REAL NOT NULL DEFAULT 0,
    priority TEXT NOT NULL DEFAULT 'medium',
    status TEXT NOT NULL DEFAULT 'submitted',
    approval_status TEXT NOT NULL DEFAULT 'pending',
    requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    approved_at TEXT,
    closed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (contract_no) REFERENCES pm_contract(contract_no),
    FOREIGN KEY (requested_by_employee_code) REFERENCES hr_employee(employee_code),
    FOREIGN KEY (owner_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE TABLE IF NOT EXISTS pm_issue (
    issue_code TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    task_code TEXT,
    delivery_code TEXT,
    issue_type TEXT NOT NULL DEFAULT 'issue',
    issue_title TEXT NOT NULL,
    issue_description TEXT,
    severity TEXT NOT NULL DEFAULT 'medium',
    priority TEXT NOT NULL DEFAULT 'medium',
    reporter_employee_code TEXT,
    assignee_employee_code TEXT,
    found_date TEXT,
    due_date TEXT,
    resolved_at TEXT,
    closed_at TEXT,
    status TEXT NOT NULL DEFAULT 'open',
    resolution_note TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_name) REFERENCES pm_project_profile(project_name),
    FOREIGN KEY (task_code) REFERENCES pm_task(task_code),
    FOREIGN KEY (delivery_code) REFERENCES pm_delivery_milestone(delivery_code),
    FOREIGN KEY (reporter_employee_code) REFERENCES hr_employee(employee_code),
    FOREIGN KEY (assignee_employee_code) REFERENCES hr_employee(employee_code)
);

CREATE TABLE IF NOT EXISTS wf_approval_record (
    approval_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ref_type TEXT NOT NULL,
    ref_id TEXT NOT NULL,
    approval_step TEXT NOT NULL,
    approver_user_id INTEGER,
    approver_employee_code TEXT,
    decision TEXT NOT NULL DEFAULT 'pending',
    comment TEXT,
    decided_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (approver_user_id) REFERENCES sys_user(user_id),
    FOREIGN KEY (approver_employee_code) REFERENCES hr_employee(employee_code)
);


CREATE TABLE IF NOT EXISTS doc_attachment (
    attachment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ref_type TEXT NOT NULL,
    ref_id TEXT NOT NULL,
    file_name TEXT NOT NULL,
    file_url TEXT NOT NULL,
    file_type TEXT,
    file_size_bytes INTEGER,
    checksum TEXT,
    uploaded_by_user_id INTEGER,
    uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (uploaded_by_user_id) REFERENCES sys_user(user_id)
);
"""


SEED_SQL = """
INSERT OR IGNORE INTO sys_user(username, display_name, email) VALUES
('pm_admin', 'PM Admin', 'pm_admin@example.com'),
('li_ming', 'Li Ming', 'li.ming@example.com'),
('wang_lei', 'Wang Lei', 'wang.lei@example.com');

INSERT OR IGNORE INTO org_department(department_code, department_name) VALUES
('PMO', 'Project Management Office'),
('DELIVERY', 'Delivery Center'),
('FINANCE', 'Finance');

INSERT OR IGNORE INTO hr_employee(employee_code, user_id, department_code, employee_name, title, standard_cost_rate, standard_billing_rate, hire_date)
SELECT 'E001', user_id, 'DELIVERY', 'Li Ming', 'Project Manager', 320, 900, '2024-01-01'
FROM sys_user WHERE username='li_ming';

INSERT OR IGNORE INTO hr_employee(employee_code, user_id, department_code, employee_name, title, standard_cost_rate, standard_billing_rate, hire_date)
SELECT 'E002', user_id, 'DELIVERY', 'Wang Lei', 'Implementation Consultant', 220, 650, '2024-03-01'
FROM sys_user WHERE username='wang_lei';

INSERT OR IGNORE INTO hr_employee(employee_code, user_id, department_code, employee_name, title, standard_cost_rate, standard_billing_rate, hire_date) VALUES
('E003', NULL, 'FINANCE', 'Zhou Min', 'Finance Specialist', 180, 500, '2023-09-01');

INSERT OR IGNORE INTO crm_customer(customer_code, customer_name, industry, contact_name, contact_phone, contact_email) VALUES
('CUST001', 'East China Smart Manufacturing Co., Ltd.', 'Manufacturing', 'Mr. Chen', '13800000001', 'chen@example.com');

INSERT OR IGNORE INTO scm_supplier(supplier_code, supplier_name, supplier_type, contact_name, contact_phone) VALUES
('SUP001', 'Cloud Resource Vendor A', 'cloud', 'Liu', '13800000002');

INSERT OR IGNORE INTO pm_project_profile(project_name, project_code, customer_code, owning_department_code, project_manager_employee_code, project_manager, sponsor, delivery_type, status, planned_start_date, planned_end_date, description) VALUES
('MES Phase 1 Implementation', 'P202606001', 'CUST001', 'DELIVERY', 'E001', 'Li Ming', 'Mr. Chen', 'implementation', 'running', '2026-06-01', '2026-09-30', 'MES implementation for shop-floor execution');

INSERT OR IGNORE INTO pm_project_member(project_name, employee_code, employee_name, role_name, allocation_pct, billing_rate, start_date, is_primary) VALUES
('MES Phase 1 Implementation', 'E001', 'Li Ming', 'Project Manager', 80, 900, '2026-06-01', 1),
('MES Phase 1 Implementation', 'E002', 'Wang Lei', 'Implementation Consultant', 100, 650, '2026-06-01', 0),
('MES Phase 1 Implementation', 'E003', 'Zhou Min', 'Finance Support', 20, 500, '2026-06-01', 0);

INSERT OR IGNORE INTO pm_contract(contract_no, project_name, customer_code, customer_name, contract_type, sign_date, start_date, end_date, contract_amount, tax_amount, payment_terms, delivery_terms, status, approval_status) VALUES
('HT-2026-001', 'MES Phase 1 Implementation', 'CUST001', 'East China Smart Manufacturing Co., Ltd.', 'main', '2026-05-20', '2026-06-01', '2026-09-30', 1200000, 72000, '30% advance, 40% go-live, 30% acceptance', 'Blueprint, configuration, go-live support and acceptance report', 'active', 'approved');

INSERT OR IGNORE INTO pm_contract_party(contract_no, party_role, party_name, contact_name, contact_phone, contact_email) VALUES
('HT-2026-001', 'customer', 'East China Smart Manufacturing Co., Ltd.', 'Mr. Chen', '13800000001', 'chen@example.com');

INSERT OR IGNORE INTO pm_contract_milestone(milestone_code, contract_no, milestone_type, milestone_name, planned_date, amount_due, acceptance_rule, status) VALUES
('MS-001', 'HT-2026-001', 'payment', 'Advance payment', '2026-06-30', 360000, 'Contract signed and invoice issued', 'done'),
('MS-002', 'HT-2026-001', 'payment', 'Go-live payment', '2026-08-31', 480000, 'Go-live report confirmed', 'planned');

INSERT OR IGNORE INTO pm_invoice(invoice_no, contract_no, project_name, customer_code, invoice_date, due_date, invoice_amount, tax_amount, paid_amount, status, approval_status) VALUES
('INV-2026-001', 'HT-2026-001', 'MES Phase 1 Implementation', 'CUST001', '2026-06-03', '2026-06-30', 360000, 21600, 360000, 'paid', 'approved'),
('INV-2026-002', 'HT-2026-001', 'MES Phase 1 Implementation', 'CUST001', '2026-08-01', '2026-08-31', 480000, 28800, 0, 'issued', 'approved');

INSERT OR IGNORE INTO pm_payment(payment_no, invoice_no, contract_no, project_name, payment_date, payment_amount, payment_method, payer_name, payee_name) VALUES
('PAY-2026-001', 'INV-2026-001', 'HT-2026-001', 'MES Phase 1 Implementation', '2026-06-08', 360000, 'bank_transfer', 'East China Smart Manufacturing Co., Ltd.', 'Our Company');

INSERT OR IGNORE INTO pm_project_baseline(project_name, baseline_version, baseline_scope, baseline_budget, baseline_duration_days, approved_by, approved_at) VALUES
('MES Phase 1 Implementation', 'V1.0', 'MES phase 1 scope baseline', 550000, 122, 'PMO', '2026-05-28');

INSERT OR IGNORE INTO pm_task(task_code, project_name, task_name, task_type, priority, owner_employee_code, planned_start_date, planned_end_date, planned_hours, actual_hours, progress_pct, status, description) VALUES
('T-001', 'MES Phase 1 Implementation', 'Requirement survey and blueprint confirmation', 'phase', 'high', 'E001', '2026-06-01', '2026-06-20', 120, 96, 80, 'doing', 'Confirm business blueprint and gap list'),
('T-002', 'MES Phase 1 Implementation', 'Master data and routing configuration', 'task', 'high', 'E002', '2026-06-21', '2026-07-20', 180, 40, 25, 'doing', 'Configure material, routing, work order and reporting'),
('T-003', 'MES Phase 1 Implementation', 'UAT and acceptance preparation', 'task', 'medium', 'E001', '2026-08-15', '2026-09-10', 100, 0, 0, 'todo', 'Prepare UAT and acceptance');

INSERT OR IGNORE INTO pm_task_dependency(predecessor_task_code, successor_task_code, dependency_type, lag_days) VALUES
('T-001', 'T-002', 'finish_to_start', 0),
('T-002', 'T-003', 'finish_to_start', 0);

INSERT OR IGNORE INTO pm_cost_budget(budget_id, project_name, cost_category, budget_amount, approved_by, approved_at) VALUES
('BUD-001', 'MES Phase 1 Implementation', 'labor', 420000, 'PMO', '2026-05-28'),
('BUD-002', 'MES Phase 1 Implementation', 'cloud', 80000, 'PMO', '2026-05-28'),
('BUD-003', 'MES Phase 1 Implementation', 'travel', 50000, 'PMO', '2026-05-28');

INSERT OR IGNORE INTO pm_cost_commitment(commitment_id, project_name, contract_no, commitment_type, planned_amount, committed_amount, open_amount, due_date) VALUES
('COM-001', 'MES Phase 1 Implementation', 'HT-2026-001', 'cloud_purchase', 80000, 30000, 50000, '2026-07-01');

INSERT OR IGNORE INTO pm_cost_ledger(cost_entry_id, project_name, contract_no, cost_category, source_type, source_doc_name, occurrence_date, amount, tax_amount, vendor_name, cost_center, description) VALUES
('COST-001', 'MES Phase 1 Implementation', 'HT-2026-001', 'labor', 'timesheet', 'TS-2026-001', '2026-06-07', 38400, 0, NULL, 'DELIVERY', 'First week labor cost'),
('COST-002', 'MES Phase 1 Implementation', 'HT-2026-001', 'cloud', 'purchase', 'PO-2026-001', '2026-06-10', 12000, 720, 'Cloud Resource Vendor A', 'DELIVERY', 'Test environment cloud resource');

INSERT OR IGNORE INTO pm_timesheet_allocation(timesheet_name, project_name, contract_no, task_code, employee_code, employee_name, work_date, hours, billable_hours, billing_rate, cost_amount) VALUES
('TS-2026-001', 'MES Phase 1 Implementation', 'HT-2026-001', 'T-001', 'E001', 'Li Ming', '2026-06-05', 8, 8, 900, 2560),
('TS-2026-002', 'MES Phase 1 Implementation', 'HT-2026-001', 'T-002', 'E002', 'Wang Lei', '2026-06-05', 8, 8, 650, 1760);

INSERT OR IGNORE INTO pm_risk(risk_code, project_name, contract_no, risk_type, risk_title, risk_description, probability_score, impact_score, severity_score, owner, mitigation_plan, target_close_date, status, identified_at) VALUES
('RISK-001', 'MES Phase 1 Implementation', 'HT-2026-001', 'schedule', 'Customer key-user availability is low', 'Key users have limited availability, which may delay blueprint confirmation.', 4, 4, 16, 'Li Ming', 'Book a fixed weekly review window with customer sponsor.', '2026-06-18', 'open', '2026-06-06');

INSERT OR IGNORE INTO pm_risk_action(risk_code, action_title, action_owner, planned_date, status, action_note) VALUES
('RISK-001', 'Confirm weekly customer workshop calendar', 'Li Ming', '2026-06-12', 'open', 'Coordinate with sponsor');

INSERT OR IGNORE INTO pm_delivery_milestone(delivery_code, project_name, contract_no, milestone_name, deliverable_type, planned_start_date, planned_end_date, acceptance_status, owner, description) VALUES
('D-001', 'MES Phase 1 Implementation', 'HT-2026-001', 'Blueprint delivery', 'blueprint', '2026-06-01', '2026-06-20', 'in_review', 'Li Ming', 'Business blueprint, gap list and implementation plan'),
('D-002', 'MES Phase 1 Implementation', 'HT-2026-001', 'Go-live acceptance', 'go_live', '2026-09-01', '2026-09-30', 'planned', 'Li Ming', 'Go-live report, acceptance form and operation handover');

INSERT OR IGNORE INTO pm_delivery_artifact(artifact_id, delivery_code, artifact_name, artifact_type, file_name, file_url, version_no, owner, status) VALUES
('ART-001', 'D-001', 'Blueprint draft', 'document', 'blueprint-v0.8.docx', '/files/blueprint-v0.8.docx', '0.8', 'Li Ming', 'review');

INSERT OR IGNORE INTO pm_issue(issue_code, project_name, task_code, delivery_code, issue_type, issue_title, severity, priority, reporter_employee_code, assignee_employee_code, found_date, due_date, status, issue_description) VALUES
('ISS-001', 'MES Phase 1 Implementation', 'T-002', 'D-001', 'defect', 'Work order reporting field mapping is incomplete', 'medium', 'high', 'E002', 'E002', '2026-06-09', '2026-06-15', 'open', 'Need to complete mapping between current reporting fields and MES standard fields.');

INSERT OR IGNORE INTO pm_change_request(change_code, project_name, contract_no, requested_by_employee_code, owner_employee_code, change_type, change_title, schedule_impact_days, cost_impact_amount, revenue_impact_amount, priority, status, approval_status, change_description) VALUES
('CR-001', 'MES Phase 1 Implementation', 'HT-2026-001', 'E001', 'E001', 'scope', 'Add equipment data collection scope', 10, 60000, 90000, 'high', 'submitted', 'pending', 'Customer wants to add two production lines into phase 1.');

INSERT INTO wf_approval_record(ref_type, ref_id, approval_step, approver_employee_code, decision, comment)
SELECT 'pm_change_request', 'CR-001', 'PMO Review', 'E001', 'pending', 'Waiting for PMO cost and schedule review'
WHERE NOT EXISTS (
    SELECT 1 FROM wf_approval_record
    WHERE ref_type='pm_change_request' AND ref_id='CR-001' AND approval_step='PMO Review'
);

INSERT OR IGNORE INTO doc_attachment(ref_type, ref_id, file_name, file_url, file_type, description) VALUES
('pm_contract', 'HT-2026-001', 'contract-HT-2026-001.pdf', '/files/HT-2026-001.pdf', 'application/pdf', 'Contract scan'),
('pm_delivery_milestone', 'D-001', 'blueprint-v0.8.docx', '/files/blueprint-v0.8.docx', 'document', 'Blueprint review draft');
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(seed: bool = False) -> None:
    with connect() as conn:
        conn.executescript(SQLITE_SCHEMA)
        conn.execute(
            """
            DELETE FROM wf_approval_record
            WHERE approval_id NOT IN (
                SELECT MIN(approval_id)
                FROM wf_approval_record
                GROUP BY ref_type, ref_id, approval_step
            )
            """
        )
        if seed:
            demo_project = conn.execute(
                "SELECT project_name FROM pm_project_profile WHERE project_code='P202606001'"
            ).fetchone()
            seed_sql = SEED_SQL
            if demo_project:
                seed_sql = seed_sql.replace("MES Phase 1 Implementation", demo_project["project_name"])
            conn.executescript(seed_sql)


def rows(sql: str, params: tuple = ()) -> list[dict]:
    with connect() as conn:
        return [dict(row) for row in conn.execute(sql, params).fetchall()]


def one(sql: str, params: tuple = ()) -> dict:
    with connect() as conn:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else {}


def execute(sql: str, params: tuple = ()) -> int:
    with connect() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return int(cur.lastrowid or 0)


def dashboard() -> dict:
    metrics = {
        "projects": one("SELECT COUNT(*) AS value FROM pm_project_profile")["value"],
        "running_projects": one("SELECT COUNT(*) AS value FROM pm_project_profile WHERE status='running'")["value"],
        "contract_amount": one("SELECT COALESCE(SUM(contract_amount), 0) AS value FROM pm_contract")["value"],
        "invoiced_amount": one("SELECT COALESCE(SUM(invoice_amount), 0) AS value FROM pm_invoice")["value"],
        "paid_amount": one("SELECT COALESCE(SUM(payment_amount), 0) AS value FROM pm_payment")["value"],
        "actual_cost": one("SELECT COALESCE(SUM(amount), 0) AS value FROM pm_cost_ledger")["value"],
        "open_risks": one("SELECT COUNT(*) AS value FROM pm_risk WHERE status <> 'closed'")["value"],
        "open_issues": one("SELECT COUNT(*) AS value FROM pm_issue WHERE status <> 'closed'")["value"],
        "pending_approvals": one("SELECT COUNT(*) AS value FROM wf_approval_record WHERE decision='pending'")["value"],
    }
    projects = rows(
        """
        SELECT p.project_name, p.project_code, p.status, p.project_manager, c.customer_name,
               p.planned_start_date, p.planned_end_date,
               COALESCE(task.progress_pct, 0) AS progress_pct,
               COALESCE(budget.budget_amount, 0) AS budget_amount,
               COALESCE(cost.actual_cost, 0) AS actual_cost
        FROM pm_project_profile p
        LEFT JOIN crm_customer c ON c.customer_code = p.customer_code
        LEFT JOIN (SELECT project_name, AVG(progress_pct) AS progress_pct FROM pm_task GROUP BY project_name) task
            ON task.project_name = p.project_name
        LEFT JOIN (SELECT project_name, SUM(budget_amount) AS budget_amount FROM pm_cost_budget GROUP BY project_name) budget
            ON budget.project_name = p.project_name
        LEFT JOIN (SELECT project_name, SUM(amount) AS actual_cost FROM pm_cost_ledger GROUP BY project_name) cost
            ON cost.project_name = p.project_name
        ORDER BY p.created_at DESC
        """
    )
    risks = rows(
        """
        SELECT risk_code, project_name, risk_type, risk_title, severity_score, owner, target_close_date, status
        FROM pm_risk
        WHERE status <> 'closed'
        ORDER BY severity_score DESC, target_close_date
        LIMIT 10
        """
    )
    deliveries = rows(
        """
        SELECT delivery_code, project_name, milestone_name, deliverable_type, planned_end_date, acceptance_status, owner
        FROM pm_delivery_milestone
        ORDER BY planned_end_date
        LIMIT 10
        """
    )
    return {"metrics": metrics, "projects": projects, "risks": risks, "deliveries": deliveries}


def warnings(project_name: str | None = None) -> list[dict]:
    result: list[dict] = []
    project_clause = "WHERE p.project_name=?" if project_name else ""
    project_params = (project_name,) if project_name else ()
    for row in rows(
        f"""
        SELECT p.project_name, COALESCE(b.budget_amount, 0) AS budget_amount, COALESCE(c.actual_cost, 0) AS actual_cost
        FROM pm_project_profile p
        LEFT JOIN (SELECT project_name, SUM(budget_amount) AS budget_amount FROM pm_cost_budget GROUP BY project_name) b
            ON b.project_name=p.project_name
        LEFT JOIN (SELECT project_name, SUM(amount) AS actual_cost FROM pm_cost_ledger GROUP BY project_name) c
            ON c.project_name=p.project_name
        {project_clause}
        """,
        project_params,
    ):
        if row["budget_amount"] and row["actual_cost"] > row["budget_amount"]:
            result.append({"level": "high", "type": "budget", "message": f"{row['project_name']} actual cost exceeds budget"})

    delay_params = (str(date.today()), project_name) if project_name else (str(date.today()),)
    for row in rows(
        f"""
        SELECT task_code, project_name, task_name, planned_end_date
        FROM pm_task
        WHERE status <> 'done' AND planned_end_date IS NOT NULL AND planned_end_date < ?
        {"AND project_name=?" if project_name else ""}
        ORDER BY planned_end_date
        """,
        delay_params,
    ):
        result.append({"level": "medium", "type": "delay", "message": f"{row['task_code']} delayed: {row['task_name']}"})

    risk_params = (project_name,) if project_name else ()
    for row in rows(
        f"""
        SELECT risk_code, project_name, risk_title, severity_score
        FROM pm_risk
        WHERE status <> 'closed' AND severity_score >= 15 {"AND project_name=?" if project_name else ""}
        ORDER BY severity_score DESC
        """,
        risk_params,
    ):
        result.append({"level": "high", "type": "risk", "message": f"{row['risk_code']} high risk: {row['risk_title']}"})
    return result


def project_detail(project_name: str) -> dict:
    return {
        "project": one(
            """
            SELECT p.*, c.customer_name, d.department_name
            FROM pm_project_profile p
            LEFT JOIN crm_customer c ON c.customer_code=p.customer_code
            LEFT JOIN org_department d ON d.department_code=p.owning_department_code
            WHERE p.project_name=?
            """,
            (project_name,),
        ),
        "members": rows("SELECT employee_name, role_name, allocation_pct, billing_rate, status FROM pm_project_member WHERE project_name=?", (project_name,)),
        "contracts": rows("SELECT contract_no, contract_type, contract_amount, status, approval_status FROM pm_contract WHERE project_name=?", (project_name,)),
        "tasks": rows("SELECT task_code, task_name, owner_employee_code, planned_end_date, progress_pct, status FROM pm_task WHERE project_name=? ORDER BY planned_end_date", (project_name,)),
        "risks": rows("SELECT risk_code, risk_title, severity_score, owner, target_close_date, status FROM pm_risk WHERE project_name=? ORDER BY severity_score DESC", (project_name,)),
        "deliveries": rows("SELECT delivery_code, milestone_name, deliverable_type, planned_end_date, acceptance_status, owner FROM pm_delivery_milestone WHERE project_name=? ORDER BY planned_end_date", (project_name,)),
        "issues": rows("SELECT issue_code, issue_title, severity, priority, due_date, status FROM pm_issue WHERE project_name=?", (project_name,)),
        "invoices": rows("SELECT invoice_no, contract_no, invoice_amount, paid_amount, status, due_date FROM pm_invoice WHERE project_name=?", (project_name,)),
        "payments": rows("SELECT payment_no, invoice_no, payment_amount, payment_date, status FROM pm_payment WHERE project_name=?", (project_name,)),
        "cost_summary": one(
            """
            SELECT COALESCE(b.budget_amount,0) AS budget_amount,
                   COALESCE(c.actual_cost,0) AS actual_cost,
                   COALESCE(t.hours,0) AS hours,
                   COALESCE(t.billable_hours,0) AS billable_hours
            FROM (SELECT ? AS project_name) p
            LEFT JOIN (SELECT project_name, SUM(budget_amount) AS budget_amount FROM pm_cost_budget GROUP BY project_name) b ON b.project_name=p.project_name
            LEFT JOIN (SELECT project_name, SUM(amount) AS actual_cost FROM pm_cost_ledger GROUP BY project_name) c ON c.project_name=p.project_name
            LEFT JOIN (SELECT project_name, SUM(hours) AS hours, SUM(billable_hours) AS billable_hours FROM pm_timesheet_allocation GROUP BY project_name) t ON t.project_name=p.project_name
            """,
            (project_name,),
        ),
        "attachments": rows(
            """
            SELECT *
            FROM doc_attachment
            WHERE (ref_type='pm_project_profile' AND ref_id=?)
               OR ref_id IN (SELECT contract_no FROM pm_contract WHERE project_name=?)
               OR ref_id IN (SELECT delivery_code FROM pm_delivery_milestone WHERE project_name=?)
            ORDER BY uploaded_at DESC
            """,
            (project_name, project_name, project_name),
        ),
        "warnings": warnings(project_name),
    }


def validate_invoice(contract_no: str, amount: float) -> dict:
    contract = one("SELECT contract_amount, project_name, customer_code FROM pm_contract WHERE contract_no=?", (contract_no,))
    if not contract:
        raise ValueError("contract does not exist")
    used = one("SELECT COALESCE(SUM(invoice_amount), 0) AS value FROM pm_invoice WHERE contract_no=?", (contract_no,))["value"]
    if used + amount > contract["contract_amount"]:
        raise ValueError("invoice amount exceeds contract amount")
    return contract


def validate_payment(invoice_no: str, amount: float) -> dict:
    invoice = one("SELECT invoice_amount, paid_amount, contract_no, project_name FROM pm_invoice WHERE invoice_no=?", (invoice_no,))
    if not invoice:
        raise ValueError("invoice does not exist")
    if invoice["paid_amount"] + amount > invoice["invoice_amount"]:
        raise ValueError("payment amount exceeds unpaid invoice balance")
    return invoice


def create_project(form: dict[str, str]) -> None:
    execute(
        """
        INSERT INTO pm_project_profile(project_name, project_code, customer_code, owning_department_code,
            project_manager_employee_code, project_manager, sponsor, delivery_type, status,
            planned_start_date, planned_end_date, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(project_name) DO UPDATE SET
            project_code=excluded.project_code,
            customer_code=excluded.customer_code,
            project_manager_employee_code=excluded.project_manager_employee_code,
            project_manager=excluded.project_manager,
            status=excluded.status,
            planned_start_date=excluded.planned_start_date,
            planned_end_date=excluded.planned_end_date,
            description=excluded.description,
            updated_at=CURRENT_TIMESTAMP
        """,
        (
            form.get("project_name", "").strip(),
            form.get("project_code", "").strip(),
            form.get("customer_code") or None,
            "DELIVERY",
            form.get("project_manager_employee_code") or None,
            form.get("project_manager", "").strip(),
            form.get("sponsor", "").strip(),
            form.get("delivery_type", "implementation"),
            form.get("status", "draft"),
            form.get("planned_start_date") or None,
            form.get("planned_end_date") or None,
            form.get("description", "").strip(),
        ),
    )


def create_task(form: dict[str, str]) -> None:
    execute(
        """
        INSERT INTO pm_task(task_code, project_name, task_name, task_type, priority, owner_employee_code,
            planned_start_date, planned_end_date, planned_hours, progress_pct, status, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            form.get("task_code", "").strip(),
            form.get("project_name", "").strip(),
            form.get("task_name", "").strip(),
            "task",
            form.get("priority", "medium"),
            form.get("owner_employee_code") or None,
            form.get("planned_start_date") or None,
            form.get("planned_end_date") or None,
            float(form.get("planned_hours") or 0),
            float(form.get("progress_pct") or 0),
            form.get("status", "todo"),
            form.get("description", "").strip(),
        ),
    )


def create_risk(form: dict[str, str]) -> None:
    probability = int(form.get("probability_score") or 1)
    impact = int(form.get("impact_score") or 1)
    execute(
        """
        INSERT INTO pm_risk(risk_code, project_name, contract_no, risk_type, risk_title, risk_description,
            probability_score, impact_score, severity_score, owner, mitigation_plan,
            identified_at, target_close_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            form.get("risk_code", "").strip(),
            form.get("project_name", "").strip(),
            form.get("contract_no") or None,
            form.get("risk_type", "schedule"),
            form.get("risk_title", "").strip(),
            form.get("risk_description", "").strip(),
            probability,
            impact,
            probability * impact,
            form.get("owner", "").strip(),
            form.get("mitigation_plan", "").strip(),
            form.get("identified_at") or str(date.today()),
            form.get("target_close_date") or None,
            form.get("status", "open"),
        ),
    )


def create_timesheet(form: dict[str, str]) -> None:
    hours = float(form.get("hours") or 0)
    rate = float(form.get("billing_rate") or 0)
    cost_rate = one("SELECT COALESCE(standard_cost_rate, 0) AS rate FROM hr_employee WHERE employee_code=?", (form.get("employee_code"),))
    execute(
        """
        INSERT INTO pm_timesheet_allocation(timesheet_name, project_name, contract_no, task_code, employee_code,
            employee_name, work_date, hours, billable_hours, billing_rate, cost_amount)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            form.get("timesheet_name", "").strip(),
            form.get("project_name", "").strip(),
            form.get("contract_no") or None,
            form.get("task_code") or None,
            form.get("employee_code") or None,
            form.get("employee_name", "").strip(),
            form.get("work_date") or str(date.today()),
            hours,
            float(form.get("billable_hours") or hours),
            rate,
            hours * float(cost_rate.get("rate", 0)),
        ),
    )


def create_invoice(form: dict[str, str]) -> None:
    amount = float(form.get("invoice_amount") or 0)
    contract = validate_invoice(form.get("contract_no", ""), amount)
    execute(
        """
        INSERT INTO pm_invoice(invoice_no, contract_no, project_name, customer_code, invoice_date, due_date,
            invoice_amount, tax_amount, paid_amount, status, approval_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 'issued', 'approved')
        """,
        (
            form.get("invoice_no", "").strip(),
            form.get("contract_no", "").strip(),
            contract["project_name"],
            contract["customer_code"],
            form.get("invoice_date") or str(date.today()),
            form.get("due_date") or None,
            amount,
            float(form.get("tax_amount") or 0),
        ),
    )


def create_payment(form: dict[str, str]) -> None:
    amount = float(form.get("payment_amount") or 0)
    invoice = validate_payment(form.get("invoice_no", ""), amount)
    execute(
        """
        INSERT INTO pm_payment(payment_no, invoice_no, contract_no, project_name, payment_date, payment_amount,
            payment_method, payer_name, payee_name)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            form.get("payment_no", "").strip(),
            form.get("invoice_no", "").strip(),
            invoice["contract_no"],
            invoice["project_name"],
            form.get("payment_date") or str(date.today()),
            amount,
            form.get("payment_method", "bank_transfer"),
            form.get("payer_name", ""),
            form.get("payee_name", "Our Company"),
        ),
    )
    execute(
        "UPDATE pm_invoice SET paid_amount=paid_amount+?, status=CASE WHEN paid_amount+?>=invoice_amount THEN 'paid' ELSE status END WHERE invoice_no=?",
        (amount, amount, form.get("invoice_no", "")),
    )


def create_attachment(form: dict[str, str]) -> None:
    ref_value = form.get("ref", "|")
    ref_type, ref_id = ref_value.split("|", 1)
    execute(
        """
        INSERT INTO doc_attachment(ref_type, ref_id, file_name, file_url, file_type, file_size_bytes, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ref_type,
            ref_id,
            form.get("file_name", "").strip(),
            form.get("file_url", "").strip(),
            form.get("file_type") or None,
            int(form.get("file_size_bytes") or 0) or None,
            form.get("description", "").strip(),
        ),
    )


def submit_approval(form: dict[str, str]) -> None:
    execute(
        """
        INSERT INTO wf_approval_record(ref_type, ref_id, approval_step, approver_employee_code, decision, comment)
        VALUES (?, ?, ?, ?, 'pending', ?)
        """,
        (
            form.get("ref_type", "").strip(),
            form.get("ref_id", "").strip(),
            form.get("approval_step", "Review").strip(),
            form.get("approver_employee_code") or None,
            form.get("comment", "").strip(),
        ),
    )


def approval_action(form: dict[str, str]) -> None:
    decision = form.get("decision", "")
    if decision not in {"approved", "rejected"}:
        raise ValueError("invalid approval decision")
    approval = one("SELECT * FROM wf_approval_record WHERE approval_id=?", (form.get("approval_id"),))
    if not approval:
        raise ValueError("approval does not exist")
    execute(
        """
        UPDATE wf_approval_record
        SET decision=?, comment=?, decided_at=CURRENT_TIMESTAMP, updated_at=CURRENT_TIMESTAMP
        WHERE approval_id=?
        """,
        (decision, form.get("comment", ""), form.get("approval_id")),
    )
    if approval["ref_type"] == "pm_change_request":
        status = "approved" if decision == "approved" else "rejected"
        execute(
            """
            UPDATE pm_change_request
            SET approval_status=?, status=?, approved_at=CASE WHEN ?='approved' THEN CURRENT_TIMESTAMP ELSE approved_at END
            WHERE change_code=?
            """,
            (status, status, status, approval["ref_id"]),
        )


def esc(value: object) -> str:
    return escape("" if value is None else str(value))


def money(value: float | int | None) -> str:
    return "CNY {:,.0f}".format(float(value or 0))


def table(items: list[dict], cols: list[str], links: dict[str, str] | None = None, approval_actions: bool = False) -> str:
    if not items:
        return '<div class="label">No data</div>'
    links = links or {}
    head = "".join(f"<th>{esc(col)}</th>" for col in cols)
    if approval_actions:
        head += "<th>Action</th>"
    body = ""
    for item in items:
        cells = ""
        for col in cols:
            value = item.get(col, "")
            if isinstance(value, float) and col.endswith(("amount", "cost")):
                value = money(value)
            elif isinstance(value, float):
                value = f"{value:.1f}"
            if col in links and value:
                cells += f'<td><a href="{links[col].format(value=esc(value))}">{esc(value)}</a></td>'
            else:
                cells += f"<td>{esc(value)}</td>"
        if approval_actions:
            cells += f"""
            <td>
              <form class="inline" method="post" action="/approval_action">
                <input type="hidden" name="approval_id" value="{esc(item.get('approval_id'))}">
                <input name="comment" placeholder="comment">
                <button name="decision" value="approved">Approve</button>
                <button class="secondary" name="decision" value="rejected">Reject</button>
              </form>
            </td>"""
        body += f"<tr>{cells}</tr>"
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def options(items: list[dict], value_key: str, label_key: str) -> str:
    return '<option value="">-</option>' + "".join(
        f'<option value="{esc(item[value_key])}">{esc(item[value_key])} / {esc(item[label_key])}</option>' for item in items
    )


def html_page() -> str:
    data = dashboard()
    projects = rows("SELECT project_name, project_code FROM pm_project_profile ORDER BY project_name")
    employees = rows("SELECT employee_code, employee_name FROM hr_employee ORDER BY employee_code")
    customers = rows("SELECT customer_code, customer_name FROM crm_customer ORDER BY customer_code")
    contracts = rows("SELECT contract_no, project_name FROM pm_contract ORDER BY contract_no")
    tasks = rows("SELECT task_code, task_name, project_name FROM pm_task ORDER BY task_code")
    invoices = rows("SELECT invoice_no, contract_no FROM pm_invoice ORDER BY invoice_no")
    approvals = rows("SELECT approval_id, ref_type, ref_id, approval_step, approver_employee_code, decision, comment FROM wf_approval_record WHERE decision='pending' ORDER BY created_at")
    warn = warnings()
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Project Delivery MVP</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: Arial, sans-serif; background: #f6f7f9; color: #17202a; }}
    header {{ padding: 18px 28px; background: #fff; border-bottom: 1px solid #d9dee7; display: flex; justify-content: space-between; gap: 20px; }}
    main {{ padding: 22px 28px 40px; max-width: 1440px; margin: 0 auto; }}
    .tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }}
    .tabs a {{ color: #17202a; text-decoration: none; border: 1px solid #d9dee7; background: #fff; padding: 8px 12px; border-radius: 6px; }}
    .grid {{ display: grid; grid-template-columns: repeat(4, minmax(180px, 1fr)); gap: 12px; }}
    .metric, section {{ background: #fff; border: 1px solid #d9dee7; border-radius: 8px; }}
    .metric {{ padding: 14px; min-height: 82px; }}
    .label {{ color: #657080; font-size: 13px; }}
    .value {{ margin-top: 8px; font-size: 24px; font-weight: 700; }}
    section {{ margin-top: 18px; padding: 16px; }}
    h1 {{ margin: 0; font-size: 22px; }}
    h2 {{ margin: 0 0 12px; font-size: 17px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ border-bottom: 1px solid #d9dee7; padding: 9px 8px; text-align: left; vertical-align: top; }}
    th {{ color: #657080; font-weight: 600; background: #fafbfc; }}
    .forms {{ display: grid; grid-template-columns: repeat(2, minmax(260px, 1fr)); gap: 14px; }}
    form {{ border: 1px solid #d9dee7; border-radius: 8px; padding: 14px; background: #fff; }}
    form.inline {{ display: flex; gap: 6px; align-items: center; border: 0; padding: 0; }}
    form.inline input {{ max-width: 180px; }}
    label {{ display: grid; gap: 5px; color: #657080; font-size: 13px; margin-bottom: 9px; }}
    input, select, textarea {{ width: 100%; border: 1px solid #d9dee7; border-radius: 6px; padding: 8px; font: inherit; }}
    button {{ border: 0; border-radius: 6px; padding: 9px 13px; background: #0f766e; color: #fff; font-weight: 700; cursor: pointer; }}
    button.secondary {{ background: #6b7280; }}
    .warn {{ border-left: 4px solid #b45309; padding: 10px; background: #fff7ed; margin: 8px 0; }}
    .danger {{ border-left-color: #b91c1c; background: #fef2f2; }}
    .two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
    @media (max-width: 960px) {{ .grid, .forms {{ grid-template-columns: 1fr; }} header {{ align-items: flex-start; flex-direction: column; }} }}
  </style>
</head>
<body>
  <header><h1>Project Delivery MVP</h1><div class="label">SQLite: {esc(DB_PATH.name)}</div></header>
  <main>
    <nav class="tabs"><a href="#dashboard">Dashboard</a><a href="#projects">Projects</a><a href="#risks">Risks</a><a href="#delivery">Delivery</a><a href="#forms">Entry</a><a href="/api/dashboard">API</a></nav>
    <div id="dashboard" class="grid">
      {metric("Projects", data["metrics"]["projects"])}
      {metric("Running", data["metrics"]["running_projects"])}
      {metric("Contract Amount", money(data["metrics"]["contract_amount"]))}
      {metric("Paid Amount", money(data["metrics"]["paid_amount"]))}
      {metric("Invoiced", money(data["metrics"]["invoiced_amount"]))}
      {metric("Actual Cost", money(data["metrics"]["actual_cost"]))}
      {metric("Open Risks", data["metrics"]["open_risks"])}
      {metric("Pending Approvals", data["metrics"]["pending_approvals"])}
    </div>
    <section id="warnings"><h2>Warnings</h2>{warning_list(warn)}</section>
    <section id="projects"><h2>Project Portfolio</h2>{table(data["projects"], ["project_code", "project_name", "customer_name", "project_manager", "status", "planned_end_date", "progress_pct", "budget_amount", "actual_cost"], {"project_name": "/project?name={value}"})}</section>
    <section id="risks"><h2>Risk Register</h2>{table(data["risks"], ["risk_code", "project_name", "risk_type", "risk_title", "severity_score", "owner", "target_close_date", "status"])}</section>
    <section id="delivery"><h2>Delivery Milestones</h2>{table(data["deliveries"], ["delivery_code", "project_name", "milestone_name", "deliverable_type", "planned_end_date", "acceptance_status", "owner"])}</section>
    <section id="approvals"><h2>Pending Approvals</h2>{table(approvals, ["approval_id", "ref_type", "ref_id", "approval_step", "approver_employee_code", "decision", "comment"], approval_actions=True)}</section>
    <section id="forms"><h2>Quick Entry</h2><div class="forms">
      {project_form(customers, employees)}
      {task_form(projects, employees)}
      {risk_form(projects, contracts)}
      {timesheet_form(projects, contracts, tasks, employees)}
      {invoice_form(contracts)}
      {payment_form(invoices)}
      {approval_form(employees)}
      {attachment_form(projects, contracts)}
    </div></section>
  </main>
</body>
</html>"""


def project_page(project_name: str) -> str:
    data = project_detail(project_name)
    project = data["project"]
    if not project:
        return basic_page("Project not found", "<section>Project not found.</section>")
    cost = data["cost_summary"]
    body = f"""
    <section>
      <h2>{esc(project["project_name"])}</h2>
      <p>{esc(project.get("description"))}</p>
      <div class="grid">
        {metric("Code", project.get("project_code"))}
        {metric("Customer", project.get("customer_name"))}
        {metric("Manager", project.get("project_manager"))}
        {metric("Status", project.get("status"))}
        {metric("Budget", money(cost.get("budget_amount")))}
        {metric("Actual Cost", money(cost.get("actual_cost")))}
        {metric("Hours", cost.get("hours"))}
        {metric("Billable Hours", cost.get("billable_hours"))}
      </div>
    </section>
    <section><h2>Warnings</h2>{warning_list(data["warnings"])}</section>
    <section><h2>Contracts</h2>{table(data["contracts"], ["contract_no", "contract_type", "contract_amount", "status", "approval_status"])}</section>
    <section><h2>Invoices</h2>{table(data["invoices"], ["invoice_no", "contract_no", "invoice_amount", "paid_amount", "status", "due_date"])}</section>
    <section><h2>Payments</h2>{table(data["payments"], ["payment_no", "invoice_no", "payment_amount", "payment_date", "status"])}</section>
    <section><h2>Tasks</h2>{table(data["tasks"], ["task_code", "task_name", "owner_employee_code", "planned_end_date", "progress_pct", "status"])}</section>
    <section><h2>Risks</h2>{table(data["risks"], ["risk_code", "risk_title", "severity_score", "owner", "target_close_date", "status"])}</section>
    <section><h2>Delivery</h2>{table(data["deliveries"], ["delivery_code", "milestone_name", "deliverable_type", "planned_end_date", "acceptance_status", "owner"])}</section>
    <section><h2>Issues</h2>{table(data["issues"], ["issue_code", "issue_title", "severity", "priority", "due_date", "status"])}</section>
    <section><h2>Members</h2>{table(data["members"], ["employee_name", "role_name", "allocation_pct", "billing_rate", "status"])}</section>
    <section><h2>Attachments</h2>{table(data["attachments"], ["ref_type", "ref_id", "file_name", "file_url", "description"])}</section>
    """
    return basic_page("Project Detail", body)


def basic_page(title: str, body: str) -> str:
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)}</title>
    <style>body{{font-family:Arial,sans-serif;background:#f6f7f9;margin:0;color:#17202a}}main{{max-width:1440px;margin:0 auto;padding:22px 28px}}a{{color:#0f766e}}section,.metric{{background:#fff;border:1px solid #d9dee7;border-radius:8px;padding:14px;margin-top:16px}}.grid{{display:grid;grid-template-columns:repeat(4,minmax(170px,1fr));gap:12px}}.label{{color:#657080;font-size:13px}}.value{{font-size:24px;font-weight:700}}table{{width:100%;border-collapse:collapse}}th,td{{border-bottom:1px solid #d9dee7;padding:8px;text-align:left}}.warn{{border-left:4px solid #b45309;padding:10px;background:#fff7ed;margin:8px 0}}.danger{{border-left-color:#b91c1c;background:#fef2f2}}</style></head>
    <body><main><a href="/">Back to dashboard</a>{body}</main></body></html>"""


def warning_list(items: list[dict]) -> str:
    if not items:
        return '<div class="label">No warning</div>'
    return "".join(f'<div class="warn {"danger" if item["level"] == "high" else ""}">{esc(item["type"])}: {esc(item["message"])}</div>' for item in items)


def metric(label: str, value: object) -> str:
    return f'<div class="metric"><div class="label">{esc(label)}</div><div class="value">{esc(value)}</div></div>'


def project_form(customers: list[dict], employees: list[dict]) -> str:
    return f"""<form method="post" action="/project"><h3>Project</h3>
      <label>Name<input name="project_name" required></label>
      <label>Code<input name="project_code" required></label>
      <label>Customer<select name="customer_code">{options(customers, "customer_code", "customer_name")}</select></label>
      <label>Manager<select name="project_manager_employee_code">{options(employees, "employee_code", "employee_name")}</select></label>
      <div class="two"><label>Start<input type="date" name="planned_start_date"></label><label>End<input type="date" name="planned_end_date"></label></div>
      <label>Status<select name="status"><option value="draft">draft</option><option value="running">running</option><option value="closed">closed</option></select></label>
      <input name="project_manager" placeholder="manager display name"><textarea name="description" placeholder="description"></textarea>
      <input type="hidden" name="delivery_type" value="implementation"><button>Save Project</button></form>"""


def task_form(projects: list[dict], employees: list[dict]) -> str:
    return f"""<form method="post" action="/task"><h3>Task</h3>
      <label>Code<input name="task_code" required placeholder="T-004"></label>
      <label>Project<select name="project_name" required>{options(projects, "project_name", "project_name")}</select></label>
      <label>Name<input name="task_name" required></label>
      <label>Owner<select name="owner_employee_code">{options(employees, "employee_code", "employee_name")}</select></label>
      <div class="two"><label>Start<input type="date" name="planned_start_date"></label><label>End<input type="date" name="planned_end_date"></label></div>
      <div class="two"><label>Hours<input type="number" step="0.5" name="planned_hours" value="8"></label><label>Progress<input type="number" name="progress_pct" value="0"></label></div>
      <label>Status<select name="status"><option value="todo">todo</option><option value="doing">doing</option><option value="done">done</option></select></label><button>Save Task</button></form>"""


def risk_form(projects: list[dict], contracts: list[dict]) -> str:
    return f"""<form method="post" action="/risk"><h3>Risk</h3>
      <label>Code<input name="risk_code" required placeholder="RISK-002"></label>
      <label>Project<select name="project_name" required>{options(projects, "project_name", "project_name")}</select></label>
      <label>Contract<select name="contract_no">{options(contracts, "contract_no", "contract_no")}</select></label>
      <label>Title<input name="risk_title" required></label>
      <div class="two"><label>Probability<input type="number" min="1" max="5" name="probability_score" value="3"></label><label>Impact<input type="number" min="1" max="5" name="impact_score" value="3"></label></div>
      <label>Owner<input name="owner"></label><label>Target Close<input type="date" name="target_close_date"></label>
      <textarea name="mitigation_plan" placeholder="mitigation plan"></textarea><input type="hidden" name="risk_type" value="schedule"><button>Save Risk</button></form>"""


def timesheet_form(projects: list[dict], contracts: list[dict], tasks: list[dict], employees: list[dict]) -> str:
    return f"""<form method="post" action="/timesheet"><h3>Timesheet</h3>
      <label>No<input name="timesheet_name" required placeholder="TS-2026-003"></label>
      <label>Project<select name="project_name" required>{options(projects, "project_name", "project_name")}</select></label>
      <label>Contract<select name="contract_no">{options(contracts, "contract_no", "contract_no")}</select></label>
      <label>Task<select name="task_code">{options(tasks, "task_code", "task_name")}</select></label>
      <label>Employee<select name="employee_code">{options(employees, "employee_code", "employee_name")}</select></label>
      <label>Employee Name<input name="employee_name" required></label>
      <div class="two"><label>Date<input type="date" name="work_date"></label><label>Hours<input type="number" step="0.5" name="hours" value="8"></label></div>
      <div class="two"><label>Billable<input type="number" step="0.5" name="billable_hours" value="8"></label><label>Rate<input type="number" name="billing_rate" value="600"></label></div>
      <button>Submit Timesheet</button></form>"""


def invoice_form(contracts: list[dict]) -> str:
    return f"""<form method="post" action="/invoice"><h3>Invoice</h3>
      <label>No<input name="invoice_no" required placeholder="INV-2026-003"></label>
      <label>Contract<select name="contract_no" required>{options(contracts, "contract_no", "contract_no")}</select></label>
      <div class="two"><label>Date<input type="date" name="invoice_date"></label><label>Due<input type="date" name="due_date"></label></div>
      <div class="two"><label>Amount<input type="number" step="0.01" name="invoice_amount" required></label><label>Tax<input type="number" step="0.01" name="tax_amount" value="0"></label></div>
      <button>Create Invoice</button></form>"""


def payment_form(invoices: list[dict]) -> str:
    return f"""<form method="post" action="/payment"><h3>Payment</h3>
      <label>No<input name="payment_no" required placeholder="PAY-2026-002"></label>
      <label>Invoice<select name="invoice_no" required>{options(invoices, "invoice_no", "invoice_no")}</select></label>
      <div class="two"><label>Date<input type="date" name="payment_date"></label><label>Amount<input type="number" step="0.01" name="payment_amount" required></label></div>
      <input name="payer_name" placeholder="payer"><input name="payee_name" placeholder="payee"><button>Record Payment</button></form>"""


def approval_form(employees: list[dict]) -> str:
    return f"""<form method="post" action="/approval_submit"><h3>Submit Approval</h3>
      <label>Ref Type<input name="ref_type" value="pm_change_request"></label>
      <label>Ref ID<input name="ref_id" value="CR-001"></label>
      <label>Step<input name="approval_step" value="PMO Review"></label>
      <label>Approver<select name="approver_employee_code">{options(employees, "employee_code", "employee_name")}</select></label>
      <textarea name="comment" placeholder="comment"></textarea><button>Submit Approval</button></form>"""


def attachment_form(projects: list[dict], contracts: list[dict]) -> str:
    refs = [{"ref_type": "pm_project_profile", "ref_id": p["project_name"]} for p in projects]
    refs.extend({"ref_type": "pm_contract", "ref_id": c["contract_no"]} for c in contracts)
    ref_options = "".join(f'<option value="{esc(ref["ref_type"])}|{esc(ref["ref_id"])}">{esc(ref["ref_type"])} / {esc(ref["ref_id"])}</option>' for ref in refs)
    return f"""<form method="post" action="/attachment"><h3>Attachment Path</h3>
      <label>Reference<select name="ref">{ref_options}</select></label>
      <label>File Name<input name="file_name" required></label>
      <label>File URL/Path<input name="file_url" required placeholder="/files/name.pdf"></label>
      <input name="file_type" placeholder="file type">
      <textarea name="description" placeholder="description"></textarea>
      <button>Save Attachment</button></form>"""


class App(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/dashboard":
            self.send_json(dashboard())
            return
        if parsed.path == "/api/projects":
            self.send_json(rows("SELECT * FROM pm_project_profile ORDER BY created_at DESC"))
            return
        if parsed.path == "/health":
            self.send_json({"status": "ok", "database": str(DB_PATH)})
            return
        if parsed.path == "/project":
            name = parse_qs(parsed.query).get("name", [""])[0]
            self.send_html(project_page(name))
            return
        self.send_html(html_page())

    def do_POST(self) -> None:
        handlers = {
            "/project": create_project,
            "/task": create_task,
            "/risk": create_risk,
            "/timesheet": create_timesheet,
            "/invoice": create_invoice,
            "/payment": create_payment,
            "/approval_submit": submit_approval,
            "/approval_action": approval_action,
            "/attachment": create_attachment,
        }
        parsed = urlparse(self.path)
        handler = handlers.get(parsed.path)
        if not handler:
            self.send_error(404)
            return
        try:
            handler(self.read_form())
        except (sqlite3.Error, ValueError, KeyError) as exc:
            self.send_response(400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Save failed: {exc}".encode("utf-8"))
            return
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def read_form(self) -> dict[str, str]:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        return {key: values[0] for key, values in parse_qs(body).items()}

    def send_json(self, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, payload: str) -> None:
        body = payload.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: object) -> None:
        print("[HTTP]", fmt % args)


def serve(host: str, port: int) -> None:
    init_db(seed=True)
    server = ThreadingHTTPServer((host, port), App)
    print(f"Project Delivery MVP started: http://{host}:{port}")
    print(f"SQLite database: {DB_PATH}")
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="Internal project delivery management MVP")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("init", help="initialize SQLite database")
    sub.add_parser("seed", help="initialize and seed demo data")
    sub.add_parser("dashboard", help="print dashboard JSON")
    serve_parser = sub.add_parser("serve", help="start local Web MVP")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.command == "init":
        init_db(seed=False)
        print(f"initialized: {DB_PATH}")
    elif args.command == "seed":
        init_db(seed=True)
        print(f"seeded: {DB_PATH}")
    elif args.command == "dashboard":
        init_db(seed=True)
        print(json.dumps(dashboard(), ensure_ascii=False, indent=2))
    else:
        serve(getattr(args, "host", "127.0.0.1"), getattr(args, "port", 8000))


if __name__ == "__main__":
    main()
