"""
Tests for database functionality.
"""

import pytest
import os
from datetime import datetime
from db import DatabaseManager, Document, Section, Entity

# Use test database
TEST_DB_URL = os.getenv('TEST_DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/legislation_test_db')

class TestDatabase:
    """Test database operations."""
    
    def setup_method(self):
        """Setup test database."""
        self.db_manager = DatabaseManager(TEST_DB_URL)
        # Note: In production, you'd create/drop test database here
    
    def test_database_connection(self):
        """Test database connection."""
        session = self.db_manager.get_session()
        assert session is not None
        session.close()
    
    def test_create_jurisdiction(self):
        """Test creating a jurisdiction."""
        session = self.db_manager.get_session()
        
        try:
            jurisdiction = self.db_manager.get_or_create_jurisdiction(
                session, 
                'Test Jurisdiction', 
                'TJ', 
                'State'
            )
            
            assert jurisdiction is not None
            assert jurisdiction.name == 'Test Jurisdiction'
            assert jurisdiction.code == 'TJ'
            
        finally:
            session.close()
    
    def test_create_source(self):
        """Test creating a source."""
        session = self.db_manager.get_session()
        
        try:
            jurisdiction = self.db_manager.get_or_create_jurisdiction(
                session, 
                'Test Jurisdiction 2', 
                'TJ2', 
                'State'
            )
            
            source = self.db_manager.get_or_create_source(
                session,
                'Test Source',
                'Manual',
                jurisdiction.id
            )
            
            assert source is not None
            assert source.name == 'Test Source'
            
        finally:
            session.close()
    
    def test_document_stats(self):
        """Test getting document statistics."""
        session = self.db_manager.get_session()
        
        try:
            stats = self.db_manager.get_document_stats(session)
            
            assert 'total_documents' in stats
            assert 'by_type' in stats
            assert 'by_status' in stats
            assert isinstance(stats['total_documents'], int)
            
        finally:
            session.close()

if __name__ == '__main__':
    pytest.main([__file__, '-v'])