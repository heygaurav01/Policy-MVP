/**
 * Basic tests for the Compliance Management System
 */

import { testConnection } from '../src/dbHandler.js';
import { logger } from '../src/logger.js';
import DocumentParser from '../src/parser.js';

async function runTests() {
    console.log('Running tests...\n');
    let passed = 0;
    let failed = 0;

    // Test 1: Database Connection
    try {
        console.log('Test 1: Database Connection');
        await testConnection();
        console.log('✓ PASSED: Database connection successful\n');
        passed++;
    } catch (error) {
        console.log('✗ FAILED: Database connection failed');
        console.log(`  Error: ${error.message}\n`);
        failed++;
    }

    // Test 2: Document Parser Initialization
    try {
        console.log('Test 2: Document Parser Initialization');
        const parser = new DocumentParser();
        if (parser && parser.parseDocument) {
            console.log('✓ PASSED: Parser initialized successfully\n');
            passed++;
        } else {
            throw new Error('Parser methods not available');
        }
    } catch (error) {
        console.log('✗ FAILED: Parser initialization failed');
        console.log(`  Error: ${error.message}\n`);
        failed++;
    }

    // Test 3: Parse Sample Document
    try {
        console.log('Test 3: Parse Sample Document');
        const parser = new DocumentParser();
        const sampleContent = `
            Information Technology Act, 2000
            
            Section 1. Short title, extent and commencement
            This Act may be called the Information Technology Act, 2000.
            
            Section 2. Definitions
            In this Act, unless the context otherwise requires:
            (a) "access" means gaining entry into, instructing or communicating with the logical, arithmetical, or memory function resources of a computer, computer system or computer network;
            
            Section 43. Penalty for damage to computer, computer system, etc.
            If any person without permission of the owner or any other person who is in charge of a computer, computer system or computer network, shall be liable to pay damages by way of compensation to the person so affected.
        `;
        
        const result = parser.parseDocument(sampleContent, 'IT_Act_2000.txt');
        
        if (result.sections && result.sections.length > 0) {
            console.log(`✓ PASSED: Parsed ${result.sections.length} sections`);
            console.log(`  Definitions found: ${result.definitions.length}`);
            console.log(`  Document category: ${result.metadata.category}\n`);
            passed++;
        } else {
            throw new Error('No sections parsed');
        }
    } catch (error) {
        console.log('✗ FAILED: Document parsing failed');
        console.log(`  Error: ${error.message}\n`);
        failed++;
    }

    // Test 4: Logger Functionality
    try {
        console.log('Test 4: Logger Functionality');
        logger.info('Test log message');
        console.log('✓ PASSED: Logger working correctly\n');
        passed++;
    } catch (error) {
        console.log('✗ FAILED: Logger test failed');
        console.log(`  Error: ${error.message}\n`);
        failed++;
    }

    // Test 5: Metadata Extraction
    try {
        console.log('Test 5: Metadata Extraction');
        const parser = new DocumentParser();
        const content = `
            The Companies Act, 2013
            Published by: Ministry of Corporate Affairs
            Category: Act
            Version: 2.0
            Date: 29/08/2013
        `;
        
        const metadata = parser.extractMetadata(content, 'Companies_Act_2013.txt');
        
        if (metadata.authority && metadata.category) {
            console.log(`✓ PASSED: Metadata extracted`);
            console.log(`  Authority: ${metadata.authority}`);
            console.log(`  Category: ${metadata.category}\n`);
            passed++;
        } else {
            throw new Error('Metadata extraction incomplete');
        }
    } catch (error) {
        console.log('✗ FAILED: Metadata extraction failed');
        console.log(`  Error: ${error.message}\n`);
        failed++;
    }

    // Test 6: Definition Extraction
    try {
        console.log('Test 6: Definition Extraction');
        const parser = new DocumentParser();
        const content = `
            "Company" means a company incorporated under this Act or under any previous company law.
            "Director" means a director appointed to the Board of a company.
        `;
        
        const definitions = parser.extractDefinitions(content);
        
        if (definitions.length > 0) {
            console.log(`✓ PASSED: Extracted ${definitions.length} definitions`);
            definitions.forEach(def => {
                console.log(`  - ${def.term}`);
            });
            console.log('');
            passed++;
        } else {
            throw new Error('No definitions extracted');
        }
    } catch (error) {
        console.log('✗ FAILED: Definition extraction failed');
        console.log(`  Error: ${error.message}\n`);
        failed++;
    }

    // Test Summary
    console.log('='.repeat(50));
    console.log('Test Summary');
    console.log('='.repeat(50));
    console.log(`Total Tests: ${passed + failed}`);
    console.log(`Passed: ${passed}`);
    console.log(`Failed: ${failed}`);
    console.log('='.repeat(50));

    if (failed > 0) {
        process.exit(1);
    } else {
        console.log('\n✓ All tests passed!');
        process.exit(0);
    }
}

// Run tests
runTests().catch(error => {
    console.error('Test execution failed:', error);
    process.exit(1);
});
