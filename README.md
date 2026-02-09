# SuperScript to Brackets Converter

A Claude Code skill for converting Google Docs footnotes and superscripts to properly spaced bracketed format.

## Features

✅ **Converts footnotes to bracketed format:** `word [1]`, `word [2]`, `word [3]`...
✅ **Proper spacing:** Adds space before brackets (`word [1]` not `word[1]`)
✅ **Sequential numbering:** Maintains document order [1] through [N]
✅ **Handles multiple formats:** Google Docs footnotes + manual superscripts
✅ **Document integrity:** Preserves formatting and structure
✅ **Scalable processing:** Works with large documents without context limits

## Installation

### Prerequisites
- Google Cloud project with Docs API enabled
- Service account with JSON credentials
- Document shared with service account email

### Install Dependencies
```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## Usage

### Command Line
```bash
python3 superscripttobrackets.py <credentials_path> <document_id>
```

**Example:**
```bash
python3 superscripttobrackets.py ~/Downloads/service-account.json 1b_GySzdSTKYHR7JrDjwPmWyCXnYYWnDqlXEp1TR50ms
```

### As Python Module
```python
from superscripttobrackets import SuperscriptToBrackets

converter = SuperscriptToBrackets('/path/to/credentials.json')
success = converter.convert_footnotes('your_document_id')
```

## Setup Guide

### 1. Google Cloud Setup
1. Create Google Cloud project
2. Enable Google Docs API
3. Create service account
4. Download JSON credentials

### 2. Document Preparation
1. Share Google Doc with service account email
2. Grant "Editor" permissions
3. Copy document ID from URL

### 3. Run Conversion
```bash
python3 superscripttobrackets.py /path/to/creds.json DOCUMENT_ID
```

## Output

**Before:** Google Docs footnotes or superscripts
**After:** Properly spaced bracketed references

```
Original: "Advanced AI models¹ continue to evolve² rapidly³"
Result:   "Advanced AI models [1] continue to evolve [2] rapidly [3]"
```

## Error Handling

The tool handles:
- ✅ Missing credentials
- ✅ Invalid document IDs
- ✅ Permission errors
- ✅ API rate limits
- ✅ Document format issues

## Technical Details

- **API:** Google Docs API v1
- **Authentication:** Service Account (JSON)
- **Processing:** Batch operations for efficiency
- **Numbering:** Sequential based on document order
- **Spacing:** Automatic space insertion before brackets

## License

MIT License - feel free to use and modify!

## Author

Created with Claude Code for systematic footnote conversion.