# Installation Guide - Compliance Management System

Complete step-by-step installation guide for Windows, Linux, and macOS.

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Windows Installation](#windows-installation)
3. [Linux Installation](#linux-installation)
4. [macOS Installation](#macos-installation)
5. [Database Setup](#database-setup)
6. [Application Setup](#application-setup)
7. [Verification](#verification)
8. [First Run](#first-run)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before installing, ensure you have:

### Required Software
- **Node.js 18+** - JavaScript runtime
- **PostgreSQL 12+** - Database server
- **npm** - Package manager (comes with Node.js)
- **Git** (optional) - For cloning repository

### System Requirements
- **RAM**: 2GB minimum, 4GB recommended
- **Disk Space**: 500MB for application + database
- **OS**: Windows 10+, Ubuntu 20.04+, macOS 10.15+

---

## Windows Installation

### Step 1: Install Node.js

1. Download Node.js from https://nodejs.org/
2. Run the installer (choose LTS version)
3. Follow installation wizard (keep default settings)
4. Verify installation:
   ```cmd
   node --version
   npm --version
   ```

### Step 2: Install PostgreSQL

1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Run the installer
3. During installation:
   - Set password for postgres user (remember this!)
   - Port: 5432 (default)
   - Install pgAdmin (recommended)
4. Verify installation:
   ```cmd
   psql --version
   ```

### Step 3: Get the Application

Option A - Download ZIP:
1. Download project ZIP file
2. Extract to desired location (e.g., `C:\compliance-system`)

Option B - Clone with Git:
```cmd
git clone <repository-url>
cd nodejs-compliance
```

### Step 4: Continue to [Application Setup](#application-setup)

---

## Linux Installation

### Step 1: Install Node.js

#### Ubuntu/Debian:
```bash
# Update package list
sudo apt update

# Install Node.js 18.x
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Verify installation
node --version
npm --version
```

#### CentOS/RHEL:
```bash
# Install Node.js 18.x
curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
sudo yum install -y nodejs

# Verify installation
node --version
npm --version
```

### Step 2: Install PostgreSQL

#### Ubuntu/Debian:
```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Verify installation
psql --version
```

#### CentOS/RHEL:
```bash
# Install PostgreSQL
sudo yum install postgresql-server postgresql-contrib

# Initialize database
sudo postgresql-setup initdb

# Start service
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Step 3: Get the Application

```bash
# Clone or download
cd /opt
sudo git clone <repository-url> compliance-system
cd compliance-system/nodejs-compliance

# Or extract ZIP
sudo unzip compliance-system.zip -d /opt/compliance-system
cd /opt/compliance-system/nodejs-compliance
```

### Step 4: Continue to [Application Setup](#application-setup)

---

## macOS Installation

### Step 1: Install Homebrew (if not installed)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Node.js

```bash
# Install Node.js
brew install node@18

# Verify installation
node --version
npm --version
```

### Step 3: Install PostgreSQL

```bash
# Install PostgreSQL
brew install postgresql@14

# Start PostgreSQL service
brew services start postgresql@14

# Verify installation
psql --version
```

### Step 4: Get the Application

```bash
# Clone or download
cd ~/Documents
git clone <repository-url>
cd nodejs-compliance

# Or extract ZIP
unzip compliance-system.zip
cd nodejs-compliance
```

### Step 5: Continue to [Application Setup](#application-setup)

---

## Database Setup

### Step 1: Create Database

#### Windows (using pgAdmin):
1. Open pgAdmin
2. Connect to PostgreSQL server
3. Right-click "Databases" → "Create" → "Database"
4. Name: `compliance_db`
5. Click "Save"

#### Windows (using Command Line):
```cmd
psql -U postgres
CREATE DATABASE compliance_db;
\q
```

#### Linux/macOS:
```bash
# Switch to postgres user
sudo -u postgres psql

# Create database
CREATE DATABASE compliance_db;

# Exit
\q
```

### Step 2: Create Database User (Optional but Recommended)

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create user
CREATE USER compliance_user WITH PASSWORD 'secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE compliance_db TO compliance_user;

-- Exit
\q
```

---

## Application Setup

### Step 1: Navigate to Project Directory

```bash
cd nodejs-compliance
```

### Step 2: Install Dependencies

```bash
npm install
```

This will install all required packages. It may take 2-5 minutes.

### Step 3: Configure Environment

#### Windows:
```cmd
copy .env.example .env
notepad .env
```

#### Linux/macOS:
```bash
cp .env.example .env
nano .env
```

Edit the `.env` file with your database credentials:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=compliance_db
DB_USER=postgres
DB_PASSWORD=your_password_here

# Server Configuration
PORT=3000
NODE_ENV=development

# Upload Configuration
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=52428800

# Logging Configuration
LOG_LEVEL=info
```

**Important**: Replace `your_password_here` with your actual PostgreSQL password!

### Step 4: Initialize Database

```bash
npm run init-db
```

This will:
- Create all necessary tables
- Set up indexes
- Insert sample data

Expected output:
```
Initializing database schema...
Database schema initialized successfully
Sample data inserted successfully
Database initialization complete
```

---

## Verification

### Run Setup Verification

```bash
npm run verify
```

This checks:
- ✓ Node.js version
- ✓ Required files
- ✓ Dependencies
- ✓ Environment configuration
- ✓ PostgreSQL installation
- ✓ Database connection
- ✓ Required directories

All checks should pass before proceeding.

---

## First Run

### Start the Server

#### Option 1: Using npm
```bash
npm start
```

#### Option 2: Using startup script

**Windows:**
```cmd
start.bat
```

**Linux/macOS:**
```bash
chmod +x start.sh
./start.sh
```

### Expected Output

```
Server running on port 3000
Environment: development
API available at http://localhost:3000/api
```

### Access the Application

Open your web browser and navigate to:
```
http://localhost:3000
```

You should see the Compliance Management System web interface.

### Test the API

```bash
# Health check
curl http://localhost:3000/api/health

# Get statistics
curl http://localhost:3000/api/stats
```

---

## Testing the System

### 1. Upload Sample Document

The system includes a sample document for testing:

**Via Web Interface:**
1. Open http://localhost:3000
2. Click or drag the sample file: `sample_documents/IT_Act_2000_Sample.txt`
3. Click "Upload Selected Files"
4. Wait for processing
5. Check statistics update

**Via API:**
```bash
curl -X POST -F "file=@sample_documents/IT_Act_2000_Sample.txt" \
  http://localhost:3000/api/upload
```

### 2. View Uploaded Documents

```bash
curl http://localhost:3000/api/documents
```

### 3. Search Documents

```bash
curl "http://localhost:3000/api/search?q=information"
```

### 4. Run Tests

```bash
npm test
```

---

## Troubleshooting

### Issue: "Cannot connect to database"

**Solution:**
1. Verify PostgreSQL is running:
   - Windows: Check Services (services.msc)
   - Linux: `sudo systemctl status postgresql`
   - macOS: `brew services list`

2. Check credentials in `.env` file
3. Test connection manually:
   ```bash
   psql -h localhost -U postgres -d compliance_db
   ```

### Issue: "Port 3000 already in use"

**Solution:**
Change port in `.env`:
```env
PORT=3001
```

### Issue: "Module not found"

**Solution:**
Reinstall dependencies:
```bash
rm -rf node_modules
npm install
```

### Issue: "Permission denied" (Linux/macOS)

**Solution:**
```bash
# Fix permissions
chmod +x start.sh
chmod -R 755 uploads logs

# Or run with sudo (not recommended for production)
sudo npm start
```

### Issue: "Upload fails with large files"

**Solution:**
Increase file size limit in `.env`:
```env
MAX_FILE_SIZE=104857600  # 100MB
```

### Issue: "Database tables not created"

**Solution:**
Re-run initialization:
```bash
npm run init-db
```

### Issue: "Cannot parse PDF/DOCX files"

**Solution:**
Ensure dependencies are installed:
```bash
npm install pdf-parse mammoth
```

---

## Development Mode

For development with auto-reload:

```bash
npm run dev
```

This uses nodemon to automatically restart the server when files change.

---

## Production Deployment

### 1. Set Production Environment

```env
NODE_ENV=production
LOG_LEVEL=warn
```

### 2. Use Process Manager

Install PM2:
```bash
npm install -g pm2
```

Start application:
```bash
pm2 start src/server.js --name compliance-api
pm2 save
pm2 startup
```

### 3. Set Up Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

---

## Uninstallation

### Remove Application

```bash
# Stop server (if running with PM2)
pm2 stop compliance-api
pm2 delete compliance-api

# Remove files
rm -rf nodejs-compliance
```

### Remove Database

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Drop database
DROP DATABASE compliance_db;

-- Drop user (if created)
DROP USER compliance_user;
```

---

## Additional Resources

- **Full Documentation**: See `README.md`
- **Quick Start**: See `QUICKSTART.md`
- **Project Status**: See `PROJECT_STATUS.md`
- **API Documentation**: Available at http://localhost:3000 after starting

---

## Support

If you encounter issues not covered here:

1. Check logs: `logs/error.log`
2. Run verification: `npm run verify`
3. Review error messages carefully
4. Ensure all prerequisites are met

---

## Success Checklist

Before considering installation complete, verify:

- [ ] Node.js and PostgreSQL installed
- [ ] Dependencies installed (`npm install`)
- [ ] Environment configured (`.env` file)
- [ ] Database initialized (`npm run init-db`)
- [ ] Verification passed (`npm run verify`)
- [ ] Server starts successfully (`npm start`)
- [ ] Web interface accessible (http://localhost:3000)
- [ ] Sample document uploads successfully
- [ ] Tests pass (`npm test`)

---

**Installation Complete!** 🎉

Your Compliance Management System is now ready to use.
