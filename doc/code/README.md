Code documentation
==================

In here resides documentation of concepts and APIs implemented in source code
already.

This is to provide information about what the author thought of when the code
was written so others can understand the ideas.

Temporary paths
---------------

Use `Path.get_temp_file()` or `Path.get_temp_dir()` from `openage.util.fslike.path` for temporary storage.
Each call creates a private directory that is cleaned up when its path and all derived paths are released.
A child path keeps that directory alive.
Keep a path in scope while using a native filename or an open file handle.
