from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import secrets
import string
from datetime import datetime, timedelta
import json
import csv
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Database initialization
def init_db():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            branch_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Branches table
    c.execute('''
        CREATE TABLE IF NOT EXISTS branches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            supervisor_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supervisor_id) REFERENCES users (id)
        )
    ''')
    
    # Tasks table
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            assigned_to INTEGER,
            assigned_by INTEGER,
            branch_id INTEGER,
            status TEXT DEFAULT 'pending',
            priority TEXT DEFAULT 'medium',
            due_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (assigned_to) REFERENCES users (id),
            FOREIGN KEY (assigned_by) REFERENCES users (id),
            FOREIGN KEY (branch_id) REFERENCES branches (id)
        )
    ''')
    
    # Sales table
    c.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            branch_id INTEGER,
            amount DECIMAL(10,2),
            description TEXT,
            sale_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES users (id),
            FOREIGN KEY (branch_id) REFERENCES branches (id)
        )
    ''')
    
    # WiFi Vouchers table
    c.execute('''
        CREATE TABLE IF NOT EXISTS wifi_vouchers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voucher_code TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            plan_type TEXT NOT NULL,
            time_limit INTEGER,
            data_limit INTEGER,
            speed_limit INTEGER,
            expires_at TIMESTAMP,
            created_by INTEGER,
            is_active BOOLEAN DEFAULT 1,
            used_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users (id)
        )
    ''')
    
    # WiFi Sessions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS wifi_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voucher_id INTEGER,
            client_mac TEXT,
            client_ip TEXT,
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP,
            data_used INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            FOREIGN KEY (voucher_id) REFERENCES wifi_vouchers (id)
        )
    ''')
    
    # Create default admin user
    admin_password = generate_password_hash('Adeline2017#')
    c.execute('''
        INSERT OR IGNORE INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
    ''', ('Admin', admin_password, 'admin'))
    
    conn.commit()
    conn.close()

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_role' not in session or session['user_role'] not in roles:
                flash('Access denied. Insufficient permissions.', 'error')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Utility functions
def generate_voucher_code():
    return ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))

def generate_username():
    return 'user_' + ''.join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(6))

def generate_password():
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(8))

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('business_app.db')
        c = conn.cursor()
        c.execute('SELECT id, username, password_hash, role, branch_id FROM users WHERE username = ? AND is_active = 1', (username,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['user_role'] = user[3]
            session['branch_id'] = user[4]
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    # Get statistics based on user role
    stats = {}
    
    if session['user_role'] == 'admin':
        c.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
        stats['total_users'] = c.fetchone()[0]
        
        c.execute('SELECT COUNT(*) FROM branches')
        stats['total_branches'] = c.fetchone()[0]
        
        c.execute('SELECT COUNT(*) FROM tasks WHERE status = "pending"')
        stats['pending_tasks'] = c.fetchone()[0]
        
        c.execute('SELECT COUNT(*) FROM wifi_vouchers WHERE is_active = 1')
        stats['active_vouchers'] = c.fetchone()[0]
        
    elif session['user_role'] == 'supervisor':
        c.execute('SELECT COUNT(*) FROM tasks WHERE branch_id = ? AND status = "pending"', (session['branch_id'],))
        stats['pending_tasks'] = c.fetchone()[0]
        
        c.execute('SELECT COUNT(*) FROM users WHERE branch_id = ? AND is_active = 1', (session['branch_id'],))
        stats['branch_employees'] = c.fetchone()[0]
        
    elif session['user_role'] == 'employee':
        c.execute('SELECT COUNT(*) FROM tasks WHERE assigned_to = ? AND status = "pending"', (session['user_id'],))
        stats['my_pending_tasks'] = c.fetchone()[0]
        
        c.execute('SELECT COUNT(*) FROM tasks WHERE assigned_to = ? AND status = "completed"', (session['user_id'],))
        stats['my_completed_tasks'] = c.fetchone()[0]
    
    conn.close()
    return render_template('dashboard.html', stats=stats)

# User Management Routes
@app.route('/users')
@login_required
@role_required(['admin'])
def users():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('''
        SELECT u.id, u.username, u.role, b.name as branch_name, u.is_active, u.created_at
        FROM users u
        LEFT JOIN branches b ON u.branch_id = b.id
        ORDER BY u.created_at DESC
    ''')
    users = c.fetchall()
    conn.close()
    return render_template('users.html', users=users)

@app.route('/users/create', methods=['GET', 'POST'])
@login_required
@role_required(['admin'])
def create_user():
    if request.method == 'POST':
        username = request.form['username']
        role = request.form['role']
        branch_id = request.form.get('branch_id') or None
        
        # Generate password
        password = generate_password()
        password_hash = generate_password_hash(password)
        
        conn = sqlite3.connect('business_app.db')
        c = conn.cursor()
        
        try:
            c.execute('''
                INSERT INTO users (username, password_hash, role, branch_id)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, role, branch_id))
            conn.commit()
            flash(f'User created successfully! Username: {username}, Password: {password}', 'success')
            return redirect(url_for('users'))
        except sqlite3.IntegrityError:
            flash('Username already exists', 'error')
        finally:
            conn.close()
    
    # Get branches for dropdown
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('SELECT id, name FROM branches')
    branches = c.fetchall()
    conn.close()
    
    return render_template('create_user.html', branches=branches)

@app.route('/users/reset-password', methods=['POST'])
@login_required
@role_required(['admin'])
def reset_user_password():
    data = request.get_json()
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'User ID required'})
    
    # Generate new password
    new_password = generate_password()
    password_hash = generate_password_hash(new_password)
    
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    try:
        c.execute('UPDATE users SET password_hash = ? WHERE id = ? AND username != ?', 
                  (password_hash, user_id, 'Admin'))
        if c.rowcount > 0:
            conn.commit()
            return jsonify({'success': True, 'new_password': new_password})
        else:
            return jsonify({'success': False, 'error': 'User not found or cannot reset admin password'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

@app.route('/users/toggle', methods=['POST'])
@login_required
@role_required(['admin'])
def toggle_user():
    data = request.get_json()
    user_id = data.get('user_id')
    enable = data.get('enable')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'User ID required'})
    
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    try:
        c.execute('UPDATE users SET is_active = ? WHERE id = ? AND username != ?', 
                  (enable, user_id, 'Admin'))
        if c.rowcount > 0:
            conn.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'User not found or cannot modify admin'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

# Branch Management Routes
@app.route('/branches')
@login_required
@role_required(['admin'])
def branches():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('''
        SELECT b.id, b.name, b.address, u.username as supervisor, b.created_at
        FROM branches b
        LEFT JOIN users u ON b.supervisor_id = u.id
        ORDER BY b.created_at DESC
    ''')
    branches = c.fetchall()
    conn.close()
    return render_template('branches.html', branches=branches)

@app.route('/branches/create', methods=['GET', 'POST'])
@login_required
@role_required(['admin'])
def create_branch():
    if request.method == 'POST':
        name = request.form['name']
        address = request.form['address']
        supervisor_id = request.form.get('supervisor_id') or None
        
        conn = sqlite3.connect('business_app.db')
        c = conn.cursor()
        
        try:
            c.execute('''
                INSERT INTO branches (name, address, supervisor_id)
                VALUES (?, ?, ?)
            ''', (name, address, supervisor_id))
            conn.commit()
            flash('Branch created successfully!', 'success')
            return redirect(url_for('branches'))
        except Exception as e:
            flash(f'Error creating branch: {str(e)}', 'error')
        finally:
            conn.close()
    
    # Get supervisors for dropdown
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('SELECT id, username FROM users WHERE role = ? AND is_active = 1', ('supervisor',))
    supervisors = c.fetchall()
    conn.close()
    
    return render_template('create_branch.html', supervisors=supervisors)

# WiFi Voucher Management Routes
@app.route('/vouchers')
@login_required
@role_required(['admin'])
def vouchers():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('''
        SELECT v.id, v.voucher_code, v.username, v.plan_type, v.time_limit, 
               v.data_limit, v.speed_limit, v.expires_at, v.is_active, 
               u.username as created_by, v.created_at
        FROM wifi_vouchers v
        LEFT JOIN users u ON v.created_by = u.id
        ORDER BY v.created_at DESC
    ''')
    vouchers = c.fetchall()
    conn.close()
    return render_template('vouchers.html', vouchers=vouchers)

@app.route('/vouchers/create', methods=['GET', 'POST'])
@login_required
@role_required(['admin'])
def create_voucher():
    if request.method == 'POST':
        plan_type = request.form['plan_type']
        time_limit = request.form.get('time_limit') or None
        data_limit = request.form.get('data_limit') or None
        speed_limit = request.form.get('speed_limit') or None
        validity_hours = int(request.form.get('validity_hours', 24))
        
        # Generate credentials
        voucher_code = generate_voucher_code()
        username = generate_username()
        password = generate_password()
        expires_at = datetime.now() + timedelta(hours=validity_hours)
        
        conn = sqlite3.connect('business_app.db')
        c = conn.cursor()
        
        try:
            c.execute('''
                INSERT INTO wifi_vouchers 
                (voucher_code, username, password, plan_type, time_limit, 
                 data_limit, speed_limit, expires_at, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (voucher_code, username, password, plan_type, time_limit, 
                  data_limit, speed_limit, expires_at, session['user_id']))
            conn.commit()
            flash(f'Voucher created! Code: {voucher_code}, Username: {username}, Password: {password}', 'success')
            return redirect(url_for('vouchers'))
        except Exception as e:
            flash(f'Error creating voucher: {str(e)}', 'error')
        finally:
            conn.close()
    
    return render_template('create_voucher.html')

# WiFi Sessions Management
@app.route('/wifi-sessions')
@login_required
@role_required(['admin'])
def wifi_sessions():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('''
        SELECT s.id, v.voucher_code, v.username, s.client_mac, s.client_ip,
               s.start_time, s.end_time, s.data_used, s.is_active
        FROM wifi_sessions s
        JOIN wifi_vouchers v ON s.voucher_id = v.id
        ORDER BY s.start_time DESC
    ''')
    sessions = c.fetchall()
    conn.close()
    return render_template('wifi_sessions.html', sessions=sessions)

# Captive Portal Routes (for WiFi clients)
@app.route('/captive-portal')
def captive_portal():
    return render_template('captive_portal.html')

@app.route('/captive-login', methods=['POST'])
def captive_login():
    username = request.form['username']
    password = request.form['password']
    client_mac = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    # Check voucher credentials
    c.execute('''
        SELECT id, voucher_code, time_limit, data_limit, speed_limit, expires_at
        FROM wifi_vouchers 
        WHERE username = ? AND password = ? AND is_active = 1 
        AND (expires_at IS NULL OR expires_at > ?)
    ''', (username, password, datetime.now()))
    
    voucher = c.fetchone()
    
    if voucher:
        # Create session
        c.execute('''
            INSERT INTO wifi_sessions (voucher_id, client_mac, client_ip)
            VALUES (?, ?, ?)
        ''', (voucher[0], client_mac, request.remote_addr))
        conn.commit()
        
        # Here you would integrate with Omada Controller API
        # For now, we'll just return success
        conn.close()
        return jsonify({
            'success': True, 
            'message': 'Access granted',
            'time_limit': voucher[2],
            'data_limit': voucher[3],
            'speed_limit': voucher[4]
        })
    else:
        conn.close()
        return jsonify({'success': False, 'message': 'Invalid credentials'})

# Mock Omada Integration
@app.route('/omada/disconnect', methods=['POST'])
@login_required
@role_required(['admin'])
def omada_disconnect():
    data = request.get_json()
    session_id = data.get('session_id')
    
    # Mock disconnection - in real implementation, call Omada API
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('UPDATE wifi_sessions SET is_active = 0, end_time = ? WHERE id = ?', 
              (datetime.now(), session_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Client disconnected'})

# Task Management Routes
@app.route('/tasks')
@login_required
def tasks():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    if session['user_role'] == 'admin':
        c.execute('''
            SELECT t.id, t.title, t.description, t.status, t.priority, t.due_date,
                   u1.username as assigned_to, u2.username as assigned_by, b.name as branch
            FROM tasks t
            LEFT JOIN users u1 ON t.assigned_to = u1.id
            LEFT JOIN users u2 ON t.assigned_by = u2.id
            LEFT JOIN branches b ON t.branch_id = b.id
            ORDER BY t.created_at DESC
        ''')
    elif session['user_role'] == 'supervisor':
        c.execute('''
            SELECT t.id, t.title, t.description, t.status, t.priority, t.due_date,
                   u1.username as assigned_to, u2.username as assigned_by, b.name as branch
            FROM tasks t
            LEFT JOIN users u1 ON t.assigned_to = u1.id
            LEFT JOIN users u2 ON t.assigned_by = u2.id
            LEFT JOIN branches b ON t.branch_id = b.id
            WHERE t.branch_id = ?
            ORDER BY t.created_at DESC
        ''', (session['branch_id'],))
    else:
        c.execute('''
            SELECT t.id, t.title, t.description, t.status, t.priority, t.due_date,
                   u1.username as assigned_to, u2.username as assigned_by, b.name as branch
            FROM tasks t
            LEFT JOIN users u1 ON t.assigned_to = u1.id
            LEFT JOIN users u2 ON t.assigned_by = u2.id
            LEFT JOIN branches b ON t.branch_id = b.id
            WHERE t.assigned_to = ?
            ORDER BY t.created_at DESC
        ''', (session['user_id'],))
    
    tasks = c.fetchall()
    conn.close()
    return render_template('tasks.html', tasks=tasks)

@app.route('/tasks/create', methods=['GET', 'POST'])
@login_required
@role_required(['admin', 'supervisor'])
def create_task():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        assigned_to = request.form['assigned_to']
        priority = request.form['priority']
        due_date = request.form.get('due_date') or None
        
        branch_id = session['branch_id'] if session['user_role'] == 'supervisor' else request.form.get('branch_id')
        
        conn = sqlite3.connect('business_app.db')
        c = conn.cursor()
        
        try:
            c.execute('''
                INSERT INTO tasks (title, description, assigned_to, assigned_by, branch_id, priority, due_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (title, description, assigned_to, session['user_id'], branch_id, priority, due_date))
            conn.commit()
            flash('Task created successfully!', 'success')
            return redirect(url_for('tasks'))
        except Exception as e:
            flash(f'Error creating task: {str(e)}', 'error')
        finally:
            conn.close()
    
    # Get employees for assignment
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    if session['user_role'] == 'admin':
        c.execute('SELECT id, username, branch_id FROM users WHERE role = ? AND is_active = 1', ('employee',))
        employees = c.fetchall()
        c.execute('SELECT id, name FROM branches')
        branches = c.fetchall()
    else:
        c.execute('SELECT id, username FROM users WHERE role = ? AND branch_id = ? AND is_active = 1', ('employee', session['branch_id']))
        employees = c.fetchall()
        branches = []
    
    conn.close()
    return render_template('create_task.html', employees=employees, branches=branches)

@app.route('/tasks/update/<int:task_id>', methods=['POST'])
@login_required
def update_task_status():
    data = request.get_json()
    task_id = data.get('task_id')
    status = data.get('status')
    
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    try:
        if session['user_role'] == 'employee':
            c.execute('UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND assigned_to = ?', 
                      (status, task_id, session['user_id']))
        else:
            c.execute('UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', 
                      (status, task_id))
        
        if c.rowcount > 0:
            conn.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Task not found or no permission'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

# Sales Management Routes
@app.route('/sales')
@login_required
def sales():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    if session['user_role'] == 'admin':
        c.execute('''
            SELECT s.id, s.sale_date, s.amount, s.description, 
                   u.username as employee, b.name as branch
            FROM sales s
            JOIN users u ON s.employee_id = u.id
            JOIN branches b ON s.branch_id = b.id
            ORDER BY s.sale_date DESC
        ''')
    elif session['user_role'] == 'supervisor':
        c.execute('''
            SELECT s.id, s.sale_date, s.amount, s.description, 
                   u.username as employee, b.name as branch
            FROM sales s
            JOIN users u ON s.employee_id = u.id
            JOIN branches b ON s.branch_id = b.id
            WHERE s.branch_id = ?
            ORDER BY s.sale_date DESC
        ''', (session['branch_id'],))
    else:
        c.execute('''
            SELECT s.id, s.sale_date, s.amount, s.description, 
                   u.username as employee, b.name as branch
            FROM sales s
            JOIN users u ON s.employee_id = u.id
            JOIN branches b ON s.branch_id = b.id
            WHERE s.employee_id = ?
            ORDER BY s.sale_date DESC
        ''', (session['user_id'],))
    
    sales = c.fetchall()
    conn.close()
    return render_template('sales.html', sales=sales)

@app.route('/sales/add', methods=['GET', 'POST'])
@login_required
def add_sale():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        description = request.form['description']
        sale_date = request.form['sale_date']
        
        # Get employee's branch
        conn = sqlite3.connect('business_app.db')
        c = conn.cursor()
        c.execute('SELECT branch_id FROM users WHERE id = ?', (session['user_id'],))
        branch_id = c.fetchone()[0]
        
        try:
            c.execute('''
                INSERT INTO sales (employee_id, branch_id, amount, description, sale_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (session['user_id'], branch_id, amount, description, sale_date))
            conn.commit()
            flash('Sale recorded successfully!', 'success')
            return redirect(url_for('sales'))
        except Exception as e:
            flash(f'Error recording sale: {str(e)}', 'error')
        finally:
            conn.close()
    
    return render_template('add_sale.html')

# Reports
@app.route('/reports/sales')
@login_required
def sales_reports():
    period = request.args.get('period', 'daily')
    
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    if session['user_role'] == 'admin':
        c.execute('''
            SELECT s.sale_date, b.name, u.username, s.amount, s.description
            FROM sales s
            JOIN branches b ON s.branch_id = b.id
            JOIN users u ON s.employee_id = u.id
            ORDER BY s.sale_date DESC
        ''')
    elif session['user_role'] == 'supervisor':
        c.execute('''
            SELECT s.sale_date, b.name, u.username, s.amount, s.description
            FROM sales s
            JOIN branches b ON s.branch_id = b.id
            JOIN users u ON s.employee_id = u.id
            WHERE s.branch_id = ?
            ORDER BY s.sale_date DESC
        ''', (session['branch_id'],))
    else:
        c.execute('''
            SELECT s.sale_date, b.name, u.username, s.amount, s.description
            FROM sales s
            JOIN branches b ON s.branch_id = b.id
            JOIN users u ON s.employee_id = u.id
            WHERE s.employee_id = ?
            ORDER BY s.sale_date DESC
        ''', (session['user_id'],))
    
    sales = c.fetchall()
    conn.close()
    
    return render_template('sales_reports.html', sales=sales, period=period)

@app.route('/reports/wifi')
@login_required
@role_required(['admin'])
def wifi_reports():
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    c.execute('''
        SELECT v.plan_type, COUNT(*) as usage_count, 
               SUM(s.data_used) as total_data,
               AVG(CASE WHEN s.end_time IS NOT NULL 
                   THEN (julianday(s.end_time) - julianday(s.start_time)) * 24 * 60
                   ELSE NULL END) as avg_session_minutes
        FROM wifi_vouchers v
        LEFT JOIN wifi_sessions s ON v.id = s.voucher_id
        GROUP BY v.plan_type
    ''')
    wifi_stats = c.fetchall()
    conn.close()
    
    return render_template('wifi_reports.html', wifi_stats=wifi_stats)

# Voucher deactivation route
@app.route('/vouchers/deactivate', methods=['POST'])
@login_required
@role_required(['admin'])
def deactivate_voucher():
    data = request.get_json()
    voucher_id = data.get('voucher_id')
    
    if not voucher_id:
        return jsonify({'success': False, 'error': 'Voucher ID required'})
    
    conn = sqlite3.connect('business_app.db')
    c = conn.cursor()
    
    try:
        c.execute('UPDATE wifi_vouchers SET is_active = 0 WHERE id = ?', (voucher_id,))
        if c.rowcount > 0:
            conn.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Voucher not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
