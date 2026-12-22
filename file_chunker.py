"""
File chunker: Split large access.log into smaller chunks.
"""
from pathlib import Path

def chunk_file(input_file, output_dir, chunk_size_mb=128):
    """
    Split a file into chunks without breaking lines.
    """
    input_path = Path(input_file)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    chunk_size_bytes = chunk_size_mb * 1024 * 1024
    chunk_number = 0
    current_chunk_data = []
    current_chunk_size = 0
    
    print(f"Starting to chunk {input_path.name}...")
    print(f"Chunk size: {chunk_size_mb} MB")
    print()
    
    with open(input_path, 'r', encoding='utf-8', errors='ignore') as infile:
        for line in infile:
            line_size = len(line.encode('utf-8'))
            
            if current_chunk_size + line_size > chunk_size_bytes and current_chunk_data:
                chunk_filename = output_path / f"{chunk_number:02d}.access.log"
                with open(chunk_filename, 'w', encoding='utf-8') as outfile:
                    outfile.writelines(current_chunk_data)
                
                chunk_file_size_mb = current_chunk_size / (1024 * 1024)
                print(f"✓ Created {chunk_filename.name} ({chunk_file_size_mb:.2f} MB)")
                
                current_chunk_data = []
                current_chunk_size = 0
                chunk_number += 1
            
            current_chunk_data.append(line)
            current_chunk_size += line_size
    
    if current_chunk_data:
        chunk_filename = output_path / f"{chunk_number:02d}.access.log"
        with open(chunk_filename, 'w', encoding='utf-8') as outfile:
            outfile.writelines(current_chunk_data)
        
        chunk_file_size_mb = current_chunk_size / (1024 * 1024)
        print(f"✓ Created {chunk_filename.name} ({chunk_file_size_mb:.2f} MB)")
        chunk_number += 1
    
    print()
    print(f"✓ Total chunks created: {chunk_number}")
    return chunk_number

if __name__ == "__main__":
    input_file = Path("data/data/access.log")
    output_dir = Path("data/chunks")
    
    if not input_file.exists():
        print(f"Error: {input_file} not found!")
        exit(1)
    
    file_size_gb = input_file.stat().st_size / (1024 ** 3)
    print(f"Input file size: {file_size_gb:.2f} GB")
    print()
    
    chunk_file(input_file, output_dir, chunk_size_mb=128)
