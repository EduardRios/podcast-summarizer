import os
import tempfile

# Keep test files out of the real storage folder. This must run before the app is imported.
os.environ["STORAGE_PATH"] = tempfile.mkdtemp()
