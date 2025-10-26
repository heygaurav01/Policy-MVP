/**
 * Setup Verification Script
 * Checks if all requirements are met before running the application
 */

import fs from 'fs';
import { execSync } from 'child_process';
import dotenv from 'dotenv';

console.log('='.repeat(60));
console.log('Compliance Management System - Setup Verification');
console.log('='.repeat(60));
console.log('');

let allChecksPassed = true;

// Check 1: Node.js Version
console.log('✓ Checking Node.js version...');
try {
    const nodeVersion = process.version;
    const majorVersion = parseInt(nodeVersion.split('.')[0].substring(1));
    
    if (majorVersion >= 18) {
        console.log(`  ✓ Node.js ${nodeVersion} (OK)`);
    } else {
        console.log(`  ✗ Node.js ${nodeVersion} (Requires 18+)`);
        allChecksPassed = false;
    }
} catch (error) {
    console.log('  ✗ Failed to check Node.js version');
    allChecksPassed = false;
}
console.log('');

// Check 2: Required Files
console.log('✓ Checking required files...');
const requiredFiles = [
    'package.json',
    'schema.sql',
    'src/server.js',
    'src/routes.js',
    'src/dbHandler.js',
    'src/uploadHandler.js',
    'src/parser.js',
    'src/logger.js',
    'src/initDb.js'
];

let filesOk = true;
for (const file of requiredFiles) {
    if (fs.existsSync(file)) {
        console.log(`  ✓ ${file}`);
    } else {
        console.log(`  ✗ ${file} (Missing)`);
        filesOk = false;
        allChecksPassed = false;
    }
}

if (filesOk) {
    console.log('  ✓ All required files present');
}
console.log('');

// Check 3: Dependencies
console.log('✓ Checking dependencies...');
try {
    if (fs.existsSync('node_modules')) {
        console.log('  ✓ node_modules directory exists');
        
        const requiredPackages = [
            'express',
            'pg',
            'multer',
            'winston',
            'dotenv',
            'pdf-parse',
            'mammoth',
            'cors',
            'helmet',
            'compression'
        ];
        
        let packagesOk = true;
        for (const pkg of requiredPackages) {
            if (fs.existsSync(`node_modules/${pkg}`)) {
                console.log(`  ✓ ${pkg}`);
            } else {
                console.log(`  ✗ ${pkg} (Not installed)`);
                packagesOk = false;
            }
        }
        
        if (!packagesOk) {
            console.log('  ⚠ Run: npm install');
            allChecksPassed = false;
        }
    } else {
        console.log('  ✗ node_modules not found');
        console.log('  ⚠ Run: npm install');
        allChecksPassed = false;
    }
} catch (error) {
    console.log('  ✗ Failed to check dependencies');
    allChecksPassed = false;
}
console.log('');

// Check 4: Environment Configuration
console.log('✓ Checking environment configuration...');
if (fs.existsSync('.env')) {
    console.log('  ✓ .env file exists');
    
    try {
        dotenv.config();
        
        const requiredEnvVars = [
            'DB_HOST',
            'DB_PORT',
            'DB_NAME',
            'DB_USER',
            'DB_PASSWORD'
        ];
        
        let envOk = true;
        for (const envVar of requiredEnvVars) {
            if (process.env[envVar]) {
                console.log(`  ✓ ${envVar} is set`);
            } else {
                console.log(`  ✗ ${envVar} is not set`);
                envOk = false;
                allChecksPassed = false;
            }
        }
        
        if (!envOk) {
            console.log('  ⚠ Please configure .env file with database credentials');
        }
    } catch (error) {
        console.log('  ✗ Failed to load .env file');
        allChecksPassed = false;
    }
} else {
    console.log('  ✗ .env file not found');
    console.log('  ⚠ Copy .env.example to .env and configure it');
    allChecksPassed = false;
}
console.log('');

// Check 5: PostgreSQL
console.log('✓ Checking PostgreSQL...');
try {
    const pgVersion = execSync('psql --version', { encoding: 'utf8' });
    console.log(`  ✓ PostgreSQL installed: ${pgVersion.trim()}`);
} catch (error) {
    console.log('  ✗ PostgreSQL not found or not in PATH');
    console.log('  ⚠ Install PostgreSQL from https://www.postgresql.org/');
    allChecksPassed = false;
}
console.log('');

// Check 6: Required Directories
console.log('✓ Checking required directories...');
const requiredDirs = ['uploads', 'logs', 'public', 'sample_documents', 'tests'];
let dirsOk = true;

for (const dir of requiredDirs) {
    if (fs.existsSync(dir)) {
        console.log(`  ✓ ${dir}/`);
    } else {
        console.log(`  ⚠ ${dir}/ (Will be created automatically)`);
        try {
            fs.mkdirSync(dir, { recursive: true });
            console.log(`    ✓ Created ${dir}/`);
        } catch (error) {
            console.log(`    ✗ Failed to create ${dir}/`);
            dirsOk = false;
        }
    }
}

if (dirsOk) {
    console.log('  ✓ All directories ready');
}
console.log('');

// Check 7: Database Connection (if configured)
console.log('✓ Checking database connection...');
if (process.env.DB_HOST && process.env.DB_NAME) {
    try {
        const { testConnection } = await import('./src/dbHandler.js');
        await testConnection();
        console.log('  ✓ Database connection successful');
        console.log(`  ✓ Connected to: ${process.env.DB_NAME}@${process.env.DB_HOST}`);
    } catch (error) {
        console.log('  ✗ Database connection failed');
        console.log(`  Error: ${error.message}`);
        console.log('  ⚠ Make sure PostgreSQL is running and credentials are correct');
        console.log('  ⚠ Run: npm run init-db (to initialize database)');
        allChecksPassed = false;
    }
} else {
    console.log('  ⚠ Database not configured in .env');
    allChecksPassed = false;
}
console.log('');

// Final Summary
console.log('='.repeat(60));
if (allChecksPassed) {
    console.log('✓ ALL CHECKS PASSED!');
    console.log('');
    console.log('Your system is ready to run the Compliance Management System.');
    console.log('');
    console.log('Next steps:');
    console.log('  1. Initialize database: npm run init-db');
    console.log('  2. Start server: npm start');
    console.log('  3. Open browser: http://localhost:3000');
    console.log('');
} else {
    console.log('✗ SOME CHECKS FAILED');
    console.log('');
    console.log('Please fix the issues above before running the application.');
    console.log('');
    console.log('Common fixes:');
    console.log('  - Install dependencies: npm install');
    console.log('  - Configure environment: cp .env.example .env');
    console.log('  - Install PostgreSQL: https://www.postgresql.org/');
    console.log('  - Initialize database: npm run init-db');
    console.log('');
    process.exit(1);
}
console.log('='.repeat(60));
