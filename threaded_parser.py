"""
Threaded parser: Process chunks using multithreading with ThreadPoolExecutor.
"""
import time
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from log_parser import parse_log

def process_chunk_threaded(chunk_info):
    chunk_path, output_path = chunk_info
    chunk_name = Path(chunk_path).name
    
    try:
        _, elapsed_time = parse_log(chunk_path, output_path)
        return chunk_name, output_path, elapsed_time
    except Exception as e:
        print(f"Error processing {chunk_name}: {e}")
        return chunk_name, None, 0

def main():
    chunks_dir = Path("data/chunks")
    output_dir = Path("output/threaded")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    num_workers = os.cpu_count() or 1
    
    chunk_files = sorted(chunks_dir.glob("*.access.log"))
    
    if not chunk_files:
        print(f"Error: No chunk files found in {chunks_dir}")
        print("Please run file_chunker.py first!")
        exit(1)
    
    print("=" * 60)
    print("MULTITHREADED PROCESSING")
    print("=" * 60)
    print(f"Number of worker threads: {num_workers}")
    print(f"Number of chunk files: {len(chunk_files)}")
    print()
    
    tasks = []
    for chunk_file in chunk_files:
        chunk_name = chunk_file.stem
        output_csv = output_dir / f"{chunk_name}.csv"
        tasks.append((str(chunk_file), str(output_csv)))
    
    total_input_size = sum(f.stat().st_size for f in chunk_files) / (1024 ** 2)
    
    overall_start = time.perf_counter()
    
    results = []
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        results = list(executor.map(process_chunk_threaded, tasks))
    
    overall_end = time.perf_counter()
    total_time = overall_end - overall_start
    
    print("Processing Results:")
    print("-" * 60)
    total_records = 0
    for chunk_name, output_path, elapsed_time in results:
        if output_path and Path(output_path).exists():
            records = sum(1 for _ in open(output_path)) - 1
            total_records += records
            print(f"✓ {chunk_name}: {records} records ({elapsed_time:.2f}s)")
    
    throughput = total_input_size / total_time if total_time > 0 else 0
    
    print("-" * 60)
    print(f"Total input size: {total_input_size:.2f} MB")
    print(f"Total records processed: {total_records}")
    print(f"Total execution time: {total_time:.2f} seconds")
    print(f"Throughput: {throughput:.2f} MB/s")
    print("=" * 60)
    print()
    
    return total_time

if __name__ == "__main__":
    main()
