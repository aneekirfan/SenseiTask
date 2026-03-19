import core
import json

def test_enumeration():
    print("Testing Process Enumeration...")
    try:
        procs = core.get_unique_processes()
        print(f"Found {len(procs)} unique, non-hard-whitelisted processes.")
        
        if procs:
            print("\nSample Process (First):")
            print(json.dumps(procs[0], indent=2))
            
            print(f"\nSample Process (Last):")
            print(json.dumps(procs[-1], indent=2))
            print("\nTest SUCCESS.")
        else:
            print("No processes found! This might be an error.")
    except Exception as e:
        print(f"Test FAILED: {e}")

if __name__ == "__main__":
    test_enumeration()
