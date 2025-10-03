# Business Management System with WiFi Captive Portal

A secure, responsive MVP application for business management and WiFi access control with role-based authentication.

## Features

### 🔐 Authentication & User Management
- **Username-only authentication** (no email required)
- **Pre-configured admin account**: Username: `Admin`, Password: `Adeline2017#`
- **Role-based access control**:
  - **Admin**: Full system access, user management, system configuration
  - **Supervisor**: Branch management, task assignment, team oversight
  - **Employee**: Task updates, sales entry, limited reporting
- **Admin user management**: Generate/reset passwords, enable/disable accounts

### 🏢 Business Management Module
- **Branch Management**: Add/edit branches, assign supervisors
- **Task Management**: Task assignment, status tracking, progress monitoring
- **Sales Reporting**: Daily/weekly/monthly sales reports with export options
- **Staff Activity Tracking**: Monitor branch activities and performance

### 📶 WiFi Captive Portal Management
- **Voucher System**: Generate time, data, and speed-limited access codes
- **Captive Portal**: Clean login interface for WiFi clients
- **Session Management**: Monitor active connections, disconnect clients
- **TP-Link Omada Integration**: Ready for Omada Controller API integration
- **Usage Reports**: Detailed WiFi usage analytics and revenue tracking

### 🎨 Design Features
- **Professional UI**: Clean, minimal interface with sidebar navigation
- **Responsive Design**: Mobile-friendly, optimized for desktop admin use
- **Role-based Navigation**: Dynamic menus based on user permissions
- **Real-time Updates**: Live session monitoring and management

## Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the application files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the system**:
   - Open your browser and go to: `http://localhost:5000`
   - Login with default admin credentials:
     - Username: `Admin`
     - Password: `Adeline2017#`

## Default Admin Account

**⚠️ IMPORTANT: Change the default password in production!**

- **Username**: `Admin`
- **Password**: `Adeline2017#`
- **Role**: Administrator (full system access)

## User Roles & Permissions

### Administrator
- ✅ Full system access
- ✅ Create/manage users and assign roles
- ✅ Manage all branches and operations
- ✅ Generate and manage WiFi vouchers
- ✅ Monitor all WiFi sessions
- ✅ Access all reports and analytics
- ✅ System configuration and settings

### Supervisor
- ✅ Manage assigned branch only
- ✅ Assign tasks to branch employees
- ✅ View branch sales and performance
- ✅ Monitor branch staff activities
- ❌ Cannot access other branches
- ❌ Cannot manage system users
- ❌ No WiFi management access

### Employee
- ✅ Update assigned task status
- ✅ Input sales entries
- ✅ View personal performance reports
- ❌ Cannot assign tasks
- ❌ Limited access to branch data
- ❌ No user or WiFi management

## WiFi Captive Portal

### Voucher Plans
- **Basic Plan**: 60 min, 500MB, 5Mbps
- **Premium Plan**: 4 hours, 2GB, 25Mbps  
- **Unlimited Plan**: No restrictions
- **Custom Plan**: User-defined limits

### Access WiFi Portal
- Navigate to: `http://localhost:5000/captive-portal`
- Enter voucher credentials provided by admin
- Automatic connection and session tracking

## Database

- **Type**: SQLite (business_app.db)
- **Location**: Application root directory
- **Auto-initialization**: Database and tables created on first run
- **Pre-populated**: Default admin account automatically created

## File Structure

```
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── business_app.db       # SQLite database (auto-created)
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── login.html        # Login page
│   ├── dashboard.html    # Role-based dashboard
│   ├── users.html        # User management
│   ├── create_user.html  # User creation form
│   ├── branches.html     # Branch management
│   ├── create_branch.html # Branch creation
│   ├── vouchers.html     # WiFi voucher management
│   ├── create_voucher.html # Voucher generation
│   ├── wifi_sessions.html # Active session monitoring
│   ├── captive_portal.html # WiFi login portal
│   ├── sales_reports.html # Sales analytics
│   └── wifi_reports.html # WiFi usage reports
└── README.md             # This file
```

## API Integration

### TP-Link Omada Controller
The system includes mock integration points for TP-Link Omada Controller API. To implement real integration:

1. Configure Omada Controller API credentials
2. Update the mock functions in `app.py`:
   - `omada_disconnect()` - Disconnect WiFi clients
   - `captive_login()` - Authenticate and authorize access
   - Session monitoring endpoints

## Security Features

- **Password Hashing**: Werkzeug secure password hashing
- **Session Management**: Secure Flask sessions
- **Role-based Access Control**: Decorator-based permission checking
- **Input Validation**: Form validation and sanitization
- **Protected Admin Account**: Cannot be deleted or disabled

## Customization

### Change Default Credentials
1. Login as admin
2. Go to User Management
3. Reset admin password
4. Update `init_db()` function in `app.py` for future deployments

### Add New User Roles
1. Update role options in user creation forms
2. Add role checks in route decorators
3. Update navigation menu permissions

### Customize WiFi Plans
1. Modify plan presets in `create_voucher.html`
2. Update plan logic in voucher creation route
3. Adjust session limits and tracking

## Production Deployment

### Security Checklist
- [ ] Change default admin password
- [ ] Update Flask secret key
- [ ] Use production database (PostgreSQL/MySQL)
- [ ] Enable HTTPS/SSL
- [ ] Configure proper firewall rules
- [ ] Set up regular database backups
- [ ] Configure reverse proxy (nginx/Apache)

### Environment Variables
```bash
export FLASK_ENV=production
export DATABASE_URL=postgresql://user:pass@localhost/businessdb
export SECRET_KEY=your-secure-secret-key-here
```

## Troubleshooting

### Common Issues

**Database Permission Error**
- Ensure write permissions in application directory
- Check SQLite installation

**Port Already in Use**
- Change port in `app.py`: `app.run(port=5001)`
- Or kill existing process using port 5000

**Template Not Found**
- Verify `templates/` directory exists
- Check file permissions

**Login Issues**
- Verify default credentials: `Admin` / `Adeline2017#`
- Check database initialization

## Support

For technical support or customization requests, please check the application logs and verify all dependencies are properly installed.

## License

This MVP application is provided as-is for evaluation and development purposes.
