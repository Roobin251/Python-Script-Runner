from runner import execute_script
from logger import get_log_file_path
from data_manager import list_files, clean_data
import os

print("--- Starting Verification ---")

# 1. Test Script Execution
print("\n[Test] Executing script...")
script = """
print("Hello Verification")
with open("data/verify.txt", "w") as f:
    f.write("Verification Data")
"""
result = execute_script(script)
print(f"Result: {result}")

if result['return_code'] == 0 and "Hello Verification" in result['stdout']:
    print("✅ Script execution passed")
else:
    print("❌ Script execution failed")

# 2. Test Data Manager
print("\n[Test] Checking data files...")
files = list_files()
print(f"Files found: {files}")
found_file = False
for f in files:
    if f['name'] == 'verify.txt':
        found_file = True
        break

if found_file:
     print("✅ Data file creation passed")
else:
     print("❌ Data file creation failed")

# 3. Test Logging
print("\n[Test] Checking logs...")
log_path = get_log_file_path()
if os.path.exists(log_path):
    with open(log_path, 'r') as f:
        log_content = f.read()
        if "Hello Verification" in log_content:
             print("✅ Logging passed")
        else:
             print("❌ Log content missing output")
else:
    print("❌ Log file not found")

print("\n--- Verification Complete ---")
