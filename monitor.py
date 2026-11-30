import os
import shutil
from datetime import datetime

current_folder = os.getcwd() # to explore current working directory using os
print("Scanning from:", current_folder)

usage = shutil.disk_usage(".") # to get the disk usage using shutil
print("Raw disk usage:", usage)

# accessing individual values from the returned tuple
print("Total bytes:", usage.total)
print("Used bytes:", usage.used)
print("Free bytes:", usage.free)

now = datetime.now()
print("Current time:", now)
