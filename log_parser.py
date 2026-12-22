"""
Reusable log parser module for processing web access logs.
"""
import re
import csv
import time
from pathlib import Path

def parse_log(file_path, output_csv_path):
    """
    Parse a web access log file and write results to CSV.
    """
    start_time = time.perf_counter()
    
    input_path = Path(file_path)
    output_path = Path(output_csv_path)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Regular expression to parse Apache Combined Log Format
    log_pattern = re.compile(
        r'(?P<ip>[\d.]+) '
        r'(?P<ident>-|\S+) '
        r'(?P<user>-|\S+) '
        r'\[(?P<datetime>[^\]]+)\] '
        r'"(?P<method>\S+) (?P<url>\S+) HTTP/(?P<version>\d\.\d)" '
        r'(?P<status>\d+) '
        r'(?P<length>-|\d+) '
        r'"(?P<referrer>[^"]*)" '
        r'"(?P<user_agent>[^"]*)"'
    )
    
    records = []
    lines_processed = 0
    lines_skipped = 0
    
    with open(input_path, 'r', encoding='utf-8', errors='ignore') as infile:
        for line in infile:
            line = line.strip()
            if not line:
                continue
                
            match = log_pattern.match(line)
            if match:
                record = {
                    'ip': match.group('ip'),
                    'datetime': match.group('datetime'),
                    'method': match.group('method'),
                    'url': match.group('url'),
                    'http_version': match.group('version'),
                    'status_code': int(match.group('status')),
                    'content_length': match.group('length'),
                    'referrer': match.group('referrer'),
                    'user_agent': match.group('user_agent')
                }
                records.append(record)
                lines_processed += 1
            else:
                lines_skipped += 1
    
    if records:
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['ip', 'datetime', 'method', 'url', 'http_version', 
                         'status_code', 'content_length', 'referrer', 'user_agent']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(records)
    
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    
    return str(output_path), elapsed_time
