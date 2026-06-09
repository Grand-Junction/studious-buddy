import os
from config import MAX_CHARS
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
        name="run_python_file",
        description="Path to the Python file to execute, relative to the working directory",
        parameters=types.Schema(
        type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="File path to execute files from, relative to the working directory (default is the working directory itself)",
                ),
            },
        ),
    )

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        abs_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_path, file_path))
    # Will be True or False
        valid_target_file = os.path.commonpath([abs_path, target_file]) == abs_path

        if valid_target_file == False:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]
        if args:
            command.extend(args)
            
        result = subprocess.run(command, capture_output=True, text=True, timeout=30.0)
        
        final_output_str = []
        if result.returncode != 0:
            final_output_str.append(f"Process exited with code {result.returncode}")
        
        if not result.stdout and not result.stderr:
            final_output_str.append(f"No output produced")
        
        if result.stdout:
            final_output_str.append(f"STDOUT: {result.stdout}")

        if result.stderr:
            final_output_str.append(f"STDERR: {result.stderr}")

        return "\n".join(final_output_str)

    except Exception as e:
        return f'Error: {e}'