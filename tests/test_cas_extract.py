#!/usr/bin/env python3
"""
Test Suite for CASlytics - cas_extract.py

This module contains unit tests and integration tests for the CAS Parser Tool.

Test Categories:
    - Unit tests for helper functions
    - Unit tests for CASParserTool class
    - Mock tests for PDF parsing
    - Error handling tests
    - CLI argument parsing tests

Usage:
    pytest tests/test_cas_extract.py -v
    pytest tests/test_cas_extract.py -v -k "test_helper"  # Run specific tests
    pytest tests/test_cas_extract.py -v --cov=src        # With coverage

Requirements:
    - pytest
    - pytest-mock (for mocking)
    
Install:
    pip install pytest pytest-mock pytest-cov
"""

import sys
import json
import tempfile
import argparse
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import date
from decimal import Decimal

import pytest

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from cas_extract import (
    CASParserTool,
    format_currency,
    safe_get_value,
    VERSION,
    PROGRAM_NAME,
    print_banner,
    print_summary,
)


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def mock_cas_data():
    """Create mock CAS data structure similar to casparser output."""
    
    # Mock valuation
    mock_valuation = Mock()
    mock_valuation.nav = 125.50
    mock_valuation.value = 12550.00
    mock_valuation.units = 100.0
    
    # Mock transaction
    mock_transaction = Mock()
    mock_transaction.date = date(2025, 6, 15)
    mock_transaction.description = "Purchase - SIP"
    mock_transaction.amount = 5000.00
    mock_transaction.units = 39.84
    mock_transaction.nav = 125.50
    mock_transaction.balance = 100.0
    mock_transaction.type = "PURCHASE_SIP"
    
    # Mock scheme
    mock_scheme = Mock()
    mock_scheme.scheme = "HDFC Flexi Cap Fund - Direct Growth"
    mock_scheme.advisor = "DIRECT"
    mock_scheme.rta = "CAMS"
    mock_scheme.isin = "INF179KA1XX1"
    mock_scheme.amfi = "100123"
    mock_scheme.valuation = mock_valuation
    mock_scheme.transactions = [mock_transaction]
    
    # Mock folio
    mock_folio = Mock()
    mock_folio.folio = "1234567890"
    mock_folio.amc = "HDFC Mutual Fund"
    mock_folio.PAN = "ABCDE1234F"
    mock_folio.KYC = "OK"
    mock_folio.schemes = [mock_scheme]
    
    # Mock investor info
    mock_investor = Mock()
    mock_investor.name = "John Doe"
    mock_investor.email = "john.doe@example.com"
    mock_investor.mobile = "9876543210"
    mock_investor.address = "123 Main St, Mumbai"
    
    # Mock statement period
    mock_period = Mock()
    mock_period.from_ = "01-Jan-2024"
    mock_period.to = "31-Dec-2024"
    
    # Mock file type and cas type
    mock_file_type = Mock()
    mock_file_type.value = "CAMS"
    
    mock_cas_type = Mock()
    mock_cas_type.value = "DETAILED"
    
    # Create main mock data
    mock_data = Mock()
    mock_data.investor_info = mock_investor
    mock_data.folios = [mock_folio]
    mock_data.statement_period = mock_period
    mock_data.file_type = mock_file_type
    mock_data.cas_type = mock_cas_type
    
    # Add model_dump method for JSON serialization
    mock_data.model_dump = Mock(return_value={
        "investor_info": {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "mobile": "9876543210"
        },
        "folios": [{
            "folio": "1234567890",
            "amc": "HDFC Mutual Fund",
            "schemes": [{
                "scheme": "HDFC Flexi Cap Fund - Direct Growth",
                "isin": "INF179KA1XX1",
                "valuation": {"nav": 125.50, "value": 12550.00}
            }]
        }],
        "statement_period": {"from_": "01-Jan-2024", "to": "31-Dec-2024"}
    })
    
    return mock_data


@pytest.fixture
def temp_pdf_file():
    """Create a temporary file to simulate PDF (for path testing only)."""
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
        f.write(b'%PDF-1.4 fake pdf content')
        temp_path = f.name
    yield temp_path
    # Cleanup
    Path(temp_path).unlink(missing_ok=True)


@pytest.fixture
def temp_output_dir():
    """Create a temporary directory for output files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


# =============================================================================
# Unit Tests - Helper Functions
# =============================================================================

class TestFormatCurrency:
    """Tests for format_currency helper function."""
    
    def test_format_positive_integer(self):
        """Test formatting a positive integer amount."""
        assert format_currency(1000) == "INR 1,000.00"
    
    def test_format_positive_float(self):
        """Test formatting a positive float amount."""
        assert format_currency(1234.56) == "INR 1,234.56"
    
    def test_format_large_amount(self):
        """Test formatting a large amount (lakhs)."""
        result = format_currency(123456.78)
        assert "INR" in result
        assert "123,456.78" in result
    
    def test_format_zero(self):
        """Test formatting zero amount."""
        assert format_currency(0) == "INR 0.00"
    
    def test_format_small_decimal(self):
        """Test formatting small decimal amounts."""
        assert format_currency(0.01) == "INR 0.01"
    
    def test_format_negative_amount(self):
        """Test formatting negative amount (redemption)."""
        result = format_currency(-5000)
        assert "INR" in result
        assert "-5,000.00" in result


class TestSafeGetValue:
    """Tests for safe_get_value helper function."""
    
    def test_get_from_object(self):
        """Test getting attribute from object."""
        obj = Mock()
        obj.name = "Test"
        assert safe_get_value(obj, 'name') == "Test"
    
    def test_get_from_dict(self):
        """Test getting value from dictionary."""
        d = {'key': 'value'}
        assert safe_get_value(d, 'key') == 'value'
    
    def test_missing_attr_returns_default(self):
        """Test returning default for missing attribute."""
        obj = Mock(spec=[])  # Empty spec = no attributes
        assert safe_get_value(obj, 'missing', 'default') == 'default'
    
    def test_missing_key_returns_default(self):
        """Test returning default for missing dict key."""
        d = {}
        assert safe_get_value(d, 'missing', 'default') == 'default'
    
    def test_none_default(self):
        """Test that None is returned as default when not specified."""
        obj = Mock(spec=[])
        assert safe_get_value(obj, 'missing') is None
    
    def test_non_object_non_dict(self):
        """Test handling of non-object, non-dict types."""
        assert safe_get_value(123, 'attr', 'default') == 'default'
        assert safe_get_value("string", 'attr', 'default') == 'default'


# =============================================================================
# Unit Tests - CASParserTool Class
# =============================================================================

class TestCASParserToolInit:
    """Tests for CASParserTool initialization."""
    
    def test_init_with_valid_file(self, temp_pdf_file):
        """Test initialization with valid file path."""
        parser = CASParserTool(temp_pdf_file)
        assert parser.pdf_path == Path(temp_pdf_file)
        assert parser.password == ""
        assert parser.data is None
    
    def test_init_with_password(self, temp_pdf_file):
        """Test initialization with password."""
        parser = CASParserTool(temp_pdf_file, password="secret123")
        assert parser.password == "secret123"
    
    def test_init_with_missing_file(self):
        """Test initialization with non-existent file raises error."""
        with pytest.raises(FileNotFoundError) as exc_info:
            CASParserTool("nonexistent_file.pdf")
        assert "PDF file not found" in str(exc_info.value)
    
    def test_init_with_path_object(self, temp_pdf_file):
        """Test initialization with Path object."""
        parser = CASParserTool(Path(temp_pdf_file))
        assert parser.pdf_path.exists()


class TestCASParserToolParse:
    """Tests for CASParserTool.parse() method."""
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_parse_success(self, mock_read_cas, temp_pdf_file, mock_cas_data):
        """Test successful parsing."""
        mock_read_cas.return_value = mock_cas_data
        
        parser = CASParserTool(temp_pdf_file, password="test123")
        result = parser.parse()
        
        mock_read_cas.assert_called_once_with(temp_pdf_file, "test123")
        assert parser.data is not None
        assert result == mock_cas_data
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_parse_wrong_password(self, mock_read_cas, temp_pdf_file):
        """Test parsing with wrong password raises error."""
        mock_read_cas.side_effect = Exception("Incorrect PDF password")
        
        parser = CASParserTool(temp_pdf_file, password="wrongpass")
        
        with pytest.raises(Exception) as exc_info:
            parser.parse()
        assert "password" in str(exc_info.value).lower()
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_parse_invalid_pdf(self, mock_read_cas, temp_pdf_file):
        """Test parsing invalid PDF raises error."""
        mock_read_cas.side_effect = Exception("Invalid PDF format")
        
        parser = CASParserTool(temp_pdf_file)
        
        with pytest.raises(Exception):
            parser.parse()


class TestCASParserToolGetSummary:
    """Tests for CASParserTool.get_summary() method."""
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_get_summary_success(self, mock_read_cas, temp_pdf_file, mock_cas_data):
        """Test getting summary after parsing."""
        mock_read_cas.return_value = mock_cas_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        summary = parser.get_summary()
        
        assert 'total_folios' in summary
        assert 'total_schemes' in summary
        assert 'total_transactions' in summary
        assert 'portfolio_value' in summary
        assert 'statement_period' in summary
        
        assert summary['total_folios'] == 1
        assert summary['total_schemes'] == 1
        assert summary['total_transactions'] == 1
        assert summary['portfolio_value'] == 12550.00
    
    def test_get_summary_without_parse(self, temp_pdf_file):
        """Test get_summary raises error if parse() not called."""
        parser = CASParserTool(temp_pdf_file)
        
        with pytest.raises(ValueError) as exc_info:
            parser.get_summary()
        assert "not parsed" in str(exc_info.value)
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_get_summary_empty_portfolio(self, mock_read_cas, temp_pdf_file):
        """Test summary with no folios."""
        mock_data = Mock()
        mock_data.folios = []
        mock_data.statement_period = Mock()
        mock_data.statement_period.from_ = "01-Jan-2024"
        mock_data.statement_period.to = "31-Dec-2024"
        mock_read_cas.return_value = mock_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        summary = parser.get_summary()
        
        assert summary['total_folios'] == 0
        assert summary['total_schemes'] == 0
        assert summary['total_transactions'] == 0
        assert summary['portfolio_value'] == 0.0


class TestCASParserToolToJson:
    """Tests for CASParserTool.to_json() method."""
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_to_json_returns_string(self, mock_read_cas, temp_pdf_file, mock_cas_data):
        """Test to_json returns valid JSON string."""
        mock_read_cas.return_value = mock_cas_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        json_str = parser.to_json()
        
        # Verify it's valid JSON
        data = json.loads(json_str)
        assert 'investor_info' in data
        assert 'folios' in data
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_to_json_writes_file(self, mock_read_cas, temp_pdf_file, mock_cas_data, temp_output_dir):
        """Test to_json writes to file."""
        mock_read_cas.return_value = mock_cas_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        
        output_path = Path(temp_output_dir) / "output.json"
        parser.to_json(str(output_path))
        
        assert output_path.exists()
        with open(output_path) as f:
            data = json.load(f)
        assert 'investor_info' in data
    
    def test_to_json_without_parse(self, temp_pdf_file):
        """Test to_json raises error if parse() not called."""
        parser = CASParserTool(temp_pdf_file)
        
        with pytest.raises(ValueError) as exc_info:
            parser.to_json()
        assert "not parsed" in str(exc_info.value)


class TestCASParserToolToCsv:
    """Tests for CASParserTool.to_csv() method."""
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_to_csv_returns_string(self, mock_read_cas, temp_pdf_file):
        """Test to_csv returns CSV string."""
        csv_content = "Date,AMC,Folio,Scheme,Amount\n2024-01-15,HDFC,123,FlexiCap,5000"
        mock_read_cas.return_value = csv_content
        
        parser = CASParserTool(temp_pdf_file)
        csv_str = parser.to_csv()
        
        mock_read_cas.assert_called_with(temp_pdf_file, "", output="csv")
        assert "Date" in csv_str
        assert "AMC" in csv_str
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_to_csv_writes_file(self, mock_read_cas, temp_pdf_file, temp_output_dir):
        """Test to_csv writes to file."""
        csv_content = "Date,AMC,Folio,Scheme,Amount\n2024-01-15,HDFC,123,FlexiCap,5000"
        mock_read_cas.return_value = csv_content
        
        parser = CASParserTool(temp_pdf_file)
        
        output_path = Path(temp_output_dir) / "transactions.csv"
        parser.to_csv(str(output_path))
        
        assert output_path.exists()
        with open(output_path) as f:
            content = f.read()
        assert "Date" in content


# =============================================================================
# Unit Tests - CLI Functions
# =============================================================================

class TestCLIFunctions:
    """Tests for CLI-related functions."""
    
    def test_print_banner(self, capsys):
        """Test banner printing."""
        print_banner()
        captured = capsys.readouterr()
        
        assert PROGRAM_NAME in captured.out
        assert VERSION in captured.out
        assert "Consolidated Account Statement" in captured.out
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_print_summary(self, mock_read_cas, temp_pdf_file, mock_cas_data, capsys):
        """Test summary printing."""
        mock_read_cas.return_value = mock_cas_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        print_summary(parser)
        
        captured = capsys.readouterr()
        
        assert "Statement Period" in captured.out
        assert "Investor Information" in captured.out
        assert "Portfolio Summary" in captured.out
        assert "John Doe" in captured.out


# =============================================================================
# Integration Tests
# =============================================================================

class TestIntegration:
    """Integration tests (require actual PDF or comprehensive mocking)."""
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_full_workflow(self, mock_read_cas, temp_pdf_file, mock_cas_data, temp_output_dir):
        """Test complete parse -> summarize -> export workflow."""
        # Setup mock
        mock_read_cas.side_effect = lambda path, pwd, **kwargs: (
            "Date,AMC\n2024-01-01,HDFC" if kwargs.get('output') == 'csv' 
            else mock_cas_data
        )
        
        # Create parser
        parser = CASParserTool(temp_pdf_file, password="test")
        
        # Parse
        data = parser.parse()
        assert data is not None
        
        # Get summary
        summary = parser.get_summary()
        assert summary['total_folios'] >= 0
        assert summary['portfolio_value'] >= 0
        
        # Export JSON
        json_path = Path(temp_output_dir) / "output.json"
        parser.to_json(str(json_path))
        assert json_path.exists()
        
        # Export CSV
        csv_path = Path(temp_output_dir) / "transactions.csv"
        parser.to_csv(str(csv_path))
        assert csv_path.exists()
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_multiple_folios(self, mock_read_cas, temp_pdf_file):
        """Test handling multiple folios."""
        # Create mock with multiple folios
        mock_scheme = Mock()
        mock_scheme.transactions = [Mock(), Mock()]
        mock_scheme.valuation = Mock(value=10000)
        
        mock_folios = [
            Mock(schemes=[mock_scheme]),
            Mock(schemes=[mock_scheme, mock_scheme]),
        ]
        
        mock_data = Mock()
        mock_data.folios = mock_folios
        mock_data.statement_period = Mock(from_="01-Jan-2024", to="31-Dec-2024")
        
        mock_read_cas.return_value = mock_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        summary = parser.get_summary()
        
        assert summary['total_folios'] == 2
        assert summary['total_schemes'] == 3
        assert summary['total_transactions'] == 6


# =============================================================================
# Error Handling Tests
# =============================================================================

class TestErrorHandling:
    """Tests for error handling scenarios."""
    
    def test_empty_password(self, temp_pdf_file):
        """Test that empty password is accepted."""
        parser = CASParserTool(temp_pdf_file, password="")
        assert parser.password == ""
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_network_error_simulation(self, mock_read_cas, temp_pdf_file):
        """Test handling of unexpected errors."""
        mock_read_cas.side_effect = RuntimeError("Unexpected error")
        
        parser = CASParserTool(temp_pdf_file)
        
        with pytest.raises(RuntimeError):
            parser.parse()
    
    @patch('cas_extract.casparser.read_cas_pdf')
    def test_malformed_data_handling(self, mock_read_cas, temp_pdf_file):
        """Test handling of malformed data."""
        # Return data missing required attributes
        mock_data = Mock()
        mock_data.folios = []
        mock_data.statement_period = Mock()
        mock_data.statement_period.from_ = None
        mock_data.statement_period.to = None
        mock_read_cas.return_value = mock_data
        
        parser = CASParserTool(temp_pdf_file)
        parser.parse()
        
        # Should not raise, just return defaults
        summary = parser.get_summary()
        assert summary['total_folios'] == 0


# =============================================================================
# Constants Tests
# =============================================================================

class TestConstants:
    """Tests for module constants."""
    
    def test_version_format(self):
        """Test version string format."""
        parts = VERSION.split('.')
        assert len(parts) == 3
        assert all(p.isdigit() for p in parts)
    
    def test_program_name(self):
        """Test program name is set."""
        assert PROGRAM_NAME == "CASlytics"


# =============================================================================
# Main
# =============================================================================

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
