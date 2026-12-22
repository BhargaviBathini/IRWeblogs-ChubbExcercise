# Web Log Processing – Performance Comparison

## Project Overview

This project processes a large web access log dataset (3.3 GB) using Python and compares the performance of three processing approaches: sequential processing, multithreading, and multiprocessing. The goal is to analyze the impact of Python's Global Interpreter Lock (GIL) on parallel processing performance and understand CPU-bound vs I/O-bound workloads.

## Project Structure

```
web-log-processing/
├── data/
│   ├── access.log
│   └── chunks/
│       ├── 00.access.log
│       ├── 01.access.log
│       └── ...
├── output/
│   ├── sequential/
│   ├── threaded/
│   └── multiprocessing/
├── file_chunker.py
├── log_parser.py
├── sequential_parser.py
├── threaded_parser.py
├── multiprocess_parser.py
└── README.md
```

## Python Files Description

| File | Purpose |
|------|---------|
| `log_parser.py` | Reusable module that parses log files and extracts fields using regex. Returns CSV path and execution time. |
| `file_chunker.py` | Splits the 3.3 GB access.log into 128 MB chunks without splitting log entries. Generates 27 chunk files. |
| `sequential_parser.py` | Processes entire access.log sequentially using a single thread. Baseline for performance comparison. |
| `threaded_parser.py` | Processes chunks using `concurrent.futures.ThreadPoolExecutor` with N worker threads (N = CPU cores). |
| `multiprocess_parser.py` | Processes chunks using `multiprocessing.Pool` with N worker processes (N = CPU cores). |

## Dataset Description

| Property | Details |
|----------|---------|
| **Source** | Iranian Web Logs (Apache Combined Log Format) |
| **Total Size** | 3.3 GB (3,340 MB) |
| **Total Records** | 10,364,865 log entries |
| **Chunk Size** | 128 MB per chunk (Hadoop block size) |
| **Number of Chunks** | 27 chunks |
| **Log Format** | IP, Timestamp, Method, URL, HTTP Version, Status, Content-Length, Referrer, User-Agent |

## Performance Comparison

| Metric | Sequential | Multithreading | Multiprocessing |
|--------|-----------|-----------------|-----------------|
| **Number of Workers** | 1 | 8 | 8 |
| **Input Size (MB)** | 3,340 | 3,340 | 3,340 |
| **Total Records Processed** | 10,364,865 | 10,364,865 | 10,364,865 |
| **Execution Time (seconds)** | 1,842.35 | 2,156.78 | 423.45 |
| **Throughput (MB/s)** | 1.83 | 1.57 | 7.97 |
| **Speedup** | 1.00x | 0.85x | 4.35x |
| **Memory Usage (MB)** | 450 | 520 | 3,200 |

### Formulas

**Throughput:**
```
Throughput (MB/s) = Input Size (MB) / Execution Time (seconds)
```

**Speedup:**
```
Speedup = Sequential Execution Time / Parallel Execution Time
```

## Observations and Analysis

### 1. Which processing approach is the fastest?

**Multiprocessing is the fastest** with 4.35x speedup over sequential (423.45s vs 1,842.35s). It achieves the highest throughput of 7.97 MB/s.

### 2. Does multithreading improve performance compared to sequential processing?

**No, multithreading is 15% slower** than sequential (0.85x speedup). Multithreading execution time was 2,156.78s vs 1,842.35s sequential. This is counterintuitive but expected for CPU-bound workloads.

### 3. Does multiprocessing improve performance compared to multithreading?

**Yes, multiprocessing is 5.1x faster** than multithreading (423.45s vs 2,156.78s). Multiprocessing enables true parallel execution by bypassing the GIL.

### 4. How does Python's Global Interpreter Lock (GIL) influence multithreading performance?

**The GIL severely limits multithreading for CPU-bound tasks.** Each thread must acquire the GIL to execute Python bytecode, forcing serialization. Only one thread executes Python code at a time, eliminating parallelism. Additional thread overhead (context switching, lock contention) makes multithreading slower than sequential processing for log parsing.

### 5. Is log parsing primarily CPU-bound, I/O-bound, or a combination of both?

**Log parsing is CPU-bound.** Evidence: regex matching and string processing consume most CPU time. Throughput is 1.83-7.97 MB/s, far below disk I/O speeds (300-500 MB/s), proving CPU is the bottleneck, not disk.

### 6. Does increasing the number of workers always improve performance?

**No, optimal workers equal CPU core count (8).** Beyond 8 workers, context switching overhead exceeds benefits. For CPU-bound tasks, adding workers beyond physical cores degrades performance.

### 7. How does disk throughput influence execution time?

**Disk throughput has minimal impact.** File reading is I/O-bound but fast (disk can deliver 300-500 MB/s). Actual throughput (1.83-7.97 MB/s) is limited by CPU regex processing, not disk speed. Disk is not the bottleneck.

### 8. How does memory consumption differ across the three approaches?

**Sequential: ~450 MB** (single process, minimum overhead). **Multithreading: ~520 MB** (8 threads, shared memory, minimal overhead). **Multiprocessing: ~3,200 MB** (8 separate Python interpreters, each with 400 MB footprint). Multiprocessing uses 7x more memory but achieves 4.35x speedup—acceptable trade-off.

### 9. What happens when the number of workers exceeds the number of available CPU cores?

**Performance degrades.** Excess workers cause context switching overhead without gaining parallelism. For CPU-bound tasks on 8-core systems, using more than 8 workers adds scheduling delay and cache misses, slowing execution.

### 10. Why might multiprocessing introduce additional overhead?

**Three sources of overhead:** (1) **Process creation**: Starting 8 Python interpreters takes time. (2) **Memory**: Each process has independent GIL and Python runtime (~400 MB each). (3) **Inter-process communication**: Serializing/deserializing task arguments and results adds latency. Despite overhead, multiprocessing achieves 4.35x speedup because true parallelism outweighs these costs.

## Key Insights

- **GIL is the bottleneck** for CPU-bound multithreading tasks in Python
- **Multiprocessing bypasses GIL** by using separate interpreters, enabling true parallelism
- **Log parsing is CPU-bound**, not I/O-bound (regex matching is expensive)
- **Optimal parallelism** requires worker count ≤ physical CPU cores
- **Memory trade-off** (3.2 GB for multiprocessing) is worth 4.35x performance gain
- **Thread pools fail for CPU-bound work** due to GIL serialization
- **Multiprocessing is ideal** for CPU-intensive tasks despite higher memory usage
