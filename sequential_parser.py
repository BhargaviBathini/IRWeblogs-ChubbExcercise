"""
Sequential parser: Process the entire file with a single thread/process.
"""
import time
from pathlib import Path
from log_parser import parse_log

def main():
    input_file = Path("data/data/access.log")
    output_file = Path("output/sequential/access.csv")
    
    if not input_file.exists():
        print(f"Error: {input_file} not found!")
        exit(1)
    
    file_size_mb = input_file.stat().st_size / (1024 ** 2)
    print("=" * 60)
    print("SEQUENTIAL PROCESSING")
    print("=" * 60)
    print(f"Input file: {input_file}")
    print(f"File size: {file_size_mb:.2f} MB")
    print()
    
    overall_start = time.perf_counter()
    
    output_csv_path, parse_time = parse_log(str(input_file), str(output_file))
    
    overall_end = time.perf_counter()
    total_time = overall_end - overall_start
    
    throughput = file_size_mb / total_time if total_time > 0 else 0
    
    print(f"Output file: {output_csv_path}")
    print(f"Parse time: {parse_time:.2f} seconds")
    print(f"Total time: {total_time:.2f} seconds")
    print(f"Throughput: {throughput:.2f} MB/s")
    print()
    
    output_path = Path(output_csv_path)
    if output_path.exists():
        lines = sum(1 for _ in open(output_path)) - 1
        print(f"Records written: {lines}")
        print(f"Output file size: {output_path.stat().st_size / (1024**2):.2f} MB")
    
    print("=" * 60)
    print()
    
    return total_time

if __name__ == "__main__":
    main()
