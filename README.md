# CASlytics

**Consolidated Account Statement (CAS) PDF Extractor**

A Python tool to parse Mutual Fund CAS PDF files and extract structured financial data for analysis and reporting.

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![casparser](https://img.shields.io/badge/casparser-0.8.1-orange.svg)

## Overview

CAS (Consolidated Account Statement) is a unified statement issued by RTAs (Registrar and Transfer Agents) like CAMS and KFintech that provides a consolidated view of all your mutual fund investments across different AMCs (Asset Management Companies).

This tool parses CAS PDFs and extracts:
- **Investor Information**: Name, PAN, email, mobile
- **Folio Details**: Folio numbers, KYC status, nominees
- **Scheme Information**: Fund names, ISIN, NAV, valuations
- **Transaction History**: Purchases, redemptions, SIPs, switches, dividends

## Features

- ✅ Parse password-protected CAS PDFs
- ✅ Support for CAMS, KFintech, and NSDL e-CAS formats
- ✅ Export to JSON (complete data) and CSV (transactions)
- ✅ Portfolio summary with total valuation
- ✅ Transaction type classification (SIP, lumpsum, redemption, etc.)
- ✅ ISIN and AMFI code mapping
- ✅ Capital gains calculation support (via casparser)

## Installation

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Quick Setup

#### Windows (PowerShell)

```powershell
# Clone or download this repository
cd caslytics

# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Install for faster PDF parsing - 10x speed improvement
pip install PyMuPDF

# Verify installation
python src/cas_extract.py --version
```

#### Linux / macOS

```bash
# Clone or download this repository
cd caslytics

# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Install for faster PDF parsing - 10x speed improvement
pip install PyMuPDF

# Verify installation
python src/cas_extract.py --version
```

### One-liner Setup (Windows)

```powershell
python -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt
```

### One-liner Setup (Linux/macOS)

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

## Usage

### Command Line Interface

```bash
# Check version
python src/cas_extract.py --version

# Show help
python src/cas_extract.py --help

# Basic usage (will prompt for password)
python src/cas_extract.py data/input/your_cas.pdf

# With password argument
python src/cas_extract.py data/input/your_cas.pdf -p "your_password"

# JSON only (skip CSV output)
python src/cas_extract.py data/input/your_cas.pdf --no-json

# CSV only (skip JSON output)
python src/cas_extract.py data/input/your_cas.pdf --no-csv

# Quiet mode (minimal output, only file paths)
python src/cas_extract.py data/input/your_cas.pdf -q

# Combine options: quiet mode with password, JSON only
python src/cas_extract.py data/input/your_cas.pdf -p "password" --no-csv -q
```

### Python API

```python
import sys
sys.path.insert(0, 'src')
from cas_extract import CASParserTool

# Initialize parser
parser = CASParserTool("data/input/my_cas.pdf", password="my_password")

# Parse the PDF
parser.parse()

# Get summary statistics
summary = parser.get_summary()
print(f"Total Value: INR {summary['portfolio_value']:,.2f}")
print(f"Total Transactions: {summary['total_transactions']}")

# Export to files
parser.to_json("data/output/output.json")
parser.to_csv("data/output/transactions.csv")
```

### CLI Options

| Option | Description |
|--------|-------------|
| `pdf_file` | Path to CAS PDF file (required) |
| `-p, --password` | PDF password (prompts if not provided) |
| `--no-json` | Skip JSON output generation |
| `--no-csv` | Skip CSV output generation |
| `-q, --quiet` | Minimal output (file paths only) |
| `-v, --version` | Show version and exit |

## Output Files

### JSON Output (`<filename>_output.json`)

Complete structured data including:

```json
{
  "statement_period": {
    "from_": "01-Jan-2024",
    "to": "31-Dec-2024"
  },
  "investor_info": {
    "name": "John Doe",
    "email": "john@example.com",
    "mobile": "9876543210"
  },
  "folios": [
    {
      "folio": "1234567890",
      "amc": "HDFC Mutual Fund",
      "schemes": [
        {
          "scheme": "HDFC Flexi Cap Fund - Direct Plan",
          "isin": "INF179KA1XX1",
          "valuation": {
            "nav": 1234.56,
            "value": 123456.78
          },
          "transactions": [...]
        }
      ]
    }
  ]
}
```

### CSV Output (`<filename>_transactions.csv`)

Transaction-level data with columns:
- Date, AMC, Folio, Scheme
- Transaction Type, Amount, Units, NAV, Balance
- ISIN, AMFI Code

## Supported CAS Sources

| Source | Status | Notes |
|--------|--------|-------|
| CAMS | ✅ Supported | [Download CAS](https://www.camsonline.com/Investors/Statements/Consolidated-Account-Statement) |
| KFintech | ✅ Supported | [Download CAS](https://mfs.kfintech.com/investor/General/ConsolidatedAccountStatement) |
| NSDL e-CAS | ✅ Supported | Demat + MF consolidated |
| MFCentral | ⚠️ Limited | May require text extraction |
| Third-party apps | ❌ Not supported | Use direct RTA sources |

## Transaction Types

The parser classifies transactions into:

| Type | Description |
|------|-------------|
| `PURCHASE` | Lumpsum purchase |
| `PURCHASE_SIP` | Systematic Investment Plan |
| `REDEMPTION` | Unit redemption |
| `SWITCH_IN` | Switch from another scheme |
| `SWITCH_OUT` | Switch to another scheme |
| `DIVIDEND_PAYOUT` | Dividend paid out |
| `DIVIDEND_REINVESTMENT` | Dividend reinvested |
| `SEGREGATION` | Segregated portfolio |
| `STAMP_DUTY_TAX` | Stamp duty deducted |
| `TDS_TAX` | TDS deducted |
| `STT_TAX` | STT deducted |

## Project Structure

```
caslytics/
├── src/
│   └── cas_extract.py   # Main parser script
├── data/
│   ├── input/           # Place CAS PDFs here
│   └── output/          # Generated JSON/CSV files
├── tests/               # Test scripts
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── LICENSE              # MIT License
└── .gitignore           # Git ignore rules
```

## Testing

### Install Test Dependencies

```bash
pip install pytest pytest-mock pytest-cov
```

### Run Tests

```bash
# Run all tests with verbose output
python -m pytest tests/test_cas_extract.py -v

# Run tests with short traceback
python -m pytest tests/test_cas_extract.py -v --tb=short

# Run specific test class
python -m pytest tests/test_cas_extract.py::TestCASParserToolInit -v

# Run specific test
python -m pytest tests/test_cas_extract.py::TestFormatCurrency::test_format_positive_integer -v

# Run tests matching a pattern
python -m pytest tests/test_cas_extract.py -v -k "test_parse"

# Run tests with coverage report
python -m pytest tests/test_cas_extract.py -v --cov=src --cov-report=term-missing
```

### Test Categories

| Category | Description |
|----------|-------------|
| `TestFormatCurrency` | Currency formatting helper tests |
| `TestSafeGetValue` | Safe attribute/dict access tests |
| `TestCASParserToolInit` | Parser initialization tests |
| `TestCASParserToolParse` | PDF parsing tests |
| `TestCASParserToolGetSummary` | Summary generation tests |
| `TestCASParserToolToJson` | JSON export tests |
| `TestCASParserToolToCsv` | CSV export tests |
| `TestCLIFunctions` | CLI function tests |
| `TestIntegration` | End-to-end workflow tests |
| `TestErrorHandling` | Error scenario tests |

## Troubleshooting

### "Incorrect PDF password"
- Ensure you're using the correct password (usually PAN + DOB in DDMMYYYY format)
- Try the password without quotes on command line

### "ValidationError: investor_info"
- The PDF may be from an unsupported source (third-party aggregator)
- Try downloading CAS directly from CAMS or KFintech

### "Invalid file type"
- Ensure the PDF is a valid CAS document
- Password-protected file with wrong password may show this error

### Slow parsing
- Install PyMuPDF for 10x faster parsing: `pip install PyMuPDF`

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| casparser | ≥0.8.0 | Core PDF parsing |
| casparser-isin | (auto) | ISIN/AMFI lookup |
| pdfminer-six | (auto) | PDF text extraction |
| PyMuPDF | optional | Faster PDF parsing |
| pydantic | ≥2.0 | Data validation |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Create Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [casparser](https://github.com/codereverser/casparser) - Core parsing library by @codereverser
- CAMS and KFintech for standardized CAS formats

## Support

For issues and feature requests, please create an issue on the repository.

---

**Disclaimer**: This tool is for personal use only. Ensure compliance with your organization's data handling policies when processing financial documents.
