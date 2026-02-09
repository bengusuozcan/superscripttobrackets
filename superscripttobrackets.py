#!/usr/bin/env python3
"""
SuperScript to Brackets Converter
Converts Google Docs footnotes to bracketed format with proper spacing: word [1], word [2], etc.

Author: Claude Code
Version: 1.0
License: MIT
"""

import os
import json
import sys
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

class SuperscriptToBrackets:
    def __init__(self, credentials_path):
        """Initialize the converter with Google API credentials."""
        self.credentials_path = credentials_path
        self.scopes = ['https://www.googleapis.com/auth/documents']
        self.service = None

    def setup_api(self):
        """Set up Google Docs API connection."""
        try:
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path, scopes=self.scopes
            )
            self.service = build('docs', 'v1', credentials=credentials)
            return True
        except Exception as e:
            print(f"❌ Failed to setup API: {e}")
            return False

    def analyze_document(self, document_id):
        """Analyze document to find footnote types and count."""
        try:
            document = self.service.documents().get(documentId=document_id).execute()

            superscripts_found = []
            footnote_refs_found = []

            def scan_content(content_elements):
                for element in content_elements:
                    if 'paragraph' in element:
                        paragraph = element['paragraph']
                        if 'elements' in paragraph:
                            for text_elem in paragraph['elements']:
                                if 'textRun' in text_elem:
                                    text_run = text_elem['textRun']
                                    content = text_run.get('content', '')
                                    text_style = text_run.get('textStyle', {})

                                    # Check for superscript text
                                    if text_style.get('baselineOffset') == 'SUPERSCRIPT':
                                        clean_content = content.strip()
                                        if clean_content:
                                            superscripts_found.append({
                                                'content': clean_content,
                                                'start_index': text_elem.get('startIndex', 0),
                                                'end_index': text_elem.get('endIndex', 0)
                                            })

                                elif 'footnoteReference' in text_elem:
                                    # Check for Google Docs footnote references
                                    footnote_ref = text_elem['footnoteReference']
                                    footnote_refs_found.append({
                                        'footnote_id': footnote_ref.get('footnoteId'),
                                        'start_index': text_elem.get('startIndex', 0),
                                        'end_index': text_elem.get('endIndex', 0)
                                    })

                    elif 'table' in element:
                        table = element['table']
                        for row in table.get('tableRows', []):
                            for cell in row.get('tableCells', []):
                                scan_content(cell.get('content', []))

            # Scan document
            body = document.get('body', {})
            scan_content(body.get('content', []))

            return {
                'title': document.get('title', 'Unknown'),
                'superscripts': superscripts_found,
                'footnote_refs': footnote_refs_found,
                'google_footnotes': len(document.get('footnotes', {}))
            }

        except HttpError as e:
            print(f"❌ API Error: {e}")
            return None

    def convert_footnotes(self, document_id, verbose=True):
        """Convert footnotes to bracketed format with proper spacing."""
        if verbose:
            print("🔧 SuperScript to Brackets Converter")
            print("=" * 45)

        if not self.setup_api():
            return False

        # Analyze document
        analysis = self.analyze_document(document_id)
        if not analysis:
            return False

        if verbose:
            print(f"📄 Document: {analysis['title']}")
            print(f"📊 Analysis:")
            print(f"   • Superscript elements: {len(analysis['superscripts'])}")
            print(f"   • Google Docs footnote refs: {len(analysis['footnote_refs'])}")
            print(f"   • Google Docs footnotes: {analysis['google_footnotes']}")

        # Determine conversion type
        if len(analysis['footnote_refs']) > 0:
            return self._convert_google_docs_footnotes(document_id, analysis['footnote_refs'], verbose)
        elif len(analysis['superscripts']) > 0:
            return self._convert_superscript_footnotes(document_id, analysis['superscripts'], verbose)
        else:
            if verbose:
                print("❌ No footnotes found to convert")
            return False

    def _convert_google_docs_footnotes(self, document_id, footnote_refs, verbose):
        """Convert Google Docs footnotes to bracketed format."""
        if verbose:
            print(f"\n🔄 Converting {len(footnote_refs)} Google Docs footnotes...")

        # Sort by document position (forward order for numbering)
        footnote_refs.sort(key=lambda x: x['start_index'])

        # Create conversion requests (process in reverse order to avoid position shifts)
        requests = []
        refs_for_processing = sorted(footnote_refs, key=lambda x: x['start_index'], reverse=True)

        for ref in refs_for_processing:
            # Find correct sequential number based on forward position
            forward_position = next(i for i, fwd_ref in enumerate(footnote_refs)
                                   if fwd_ref['start_index'] == ref['start_index'])
            number = forward_position + 1

            # KEY CHANGE: Add space before bracket
            bracketed_text = f" [{number}]"

            start_index = ref['start_index']
            end_index = ref['end_index']

            # Replace footnote reference with spaced bracketed number
            requests.append({
                'deleteContentRange': {
                    'range': {
                        'startIndex': start_index,
                        'endIndex': end_index
                    }
                }
            })

            requests.append({
                'insertText': {
                    'location': {
                        'index': start_index
                    },
                    'text': bracketed_text
                }
            })

        # Execute in batches
        return self._execute_requests(document_id, requests, len(footnote_refs), verbose)

    def _convert_superscript_footnotes(self, document_id, superscripts, verbose):
        """Convert superscript footnotes to bracketed format."""
        if verbose:
            print(f"\n🔄 Converting {len(superscripts)} superscript footnotes...")

        # Sort by position (reverse order for processing)
        superscripts.sort(key=lambda x: x['start_index'], reverse=True)

        requests = []
        for superscript in superscripts:
            content = superscript['content']

            # KEY CHANGE: Add space before bracket
            bracketed_text = f" [{content}]"

            requests.append({
                'replaceAllText': {
                    'containsText': {
                        'text': superscript['content'],
                        'matchCase': True
                    },
                    'replaceText': bracketed_text
                }
            })

        return self._execute_requests(document_id, requests, len(superscripts), verbose)

    def _execute_requests(self, document_id, requests, count, verbose):
        """Execute API requests in batches."""
        if not requests:
            if verbose:
                print("❌ No requests to execute")
            return False

        if verbose:
            print(f"⚡ Executing {len(requests)} operations in batches...")

        batch_size = 8
        total_processed = 0

        try:
            for i in range(0, len(requests), batch_size):
                batch = requests[i:i + batch_size]

                self.service.documents().batchUpdate(
                    documentId=document_id,
                    body={'requests': batch}
                ).execute()

                total_processed += len(batch)
                if verbose:
                    print(f"   ✓ Batch {i//batch_size + 1}: {total_processed}/{len(requests)} operations")

            if verbose:
                print(f"✅ Successfully converted {count} footnotes!")
                print(f"📊 Result: Sequential references with proper spacing: word [1], word [2], etc.")

            return True

        except HttpError as e:
            if verbose:
                print(f"❌ Conversion failed: {e}")
            return False

def main():
    """Main CLI interface."""
    if len(sys.argv) < 3:
        print("Usage: python3 superscripttobrackets.py <credentials_path> <document_id>")
        print("Example: python3 superscripttobrackets.py /path/to/creds.json 1abcdef123456")
        sys.exit(1)

    credentials_path = sys.argv[1]
    document_id = sys.argv[2]

    if not os.path.exists(credentials_path):
        print(f"❌ Credentials file not found: {credentials_path}")
        sys.exit(1)

    converter = SuperscriptToBrackets(credentials_path)
    success = converter.convert_footnotes(document_id)

    if success:
        print("\n🎉 Conversion completed successfully!")
    else:
        print("\n❌ Conversion failed")
        sys.exit(1)

if __name__ == "__main__":
    main()