import os 
from config import MAX_CHARS
from google.genai import types

schema_write_file = types.FunctionDeclaration(
        name="write_file",
        description="Write to a file in a specified directory relative to the working directory, providing file size and directory status",
        parameters=types.Schema(
        type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
                ),
            },
        ),
    )

def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:

        abs_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_path, file_path))

    # Will be True or False
        valid_target_file = os.path.commonpath([abs_path, target_file]) == abs_path

        if valid_target_file == False:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isdir(target_file):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        if not os.path.isdir(os.path.dirname(target_file)):
            os.makedirs(file_path, exist_ok=True)

        with open(target_file, "w") as f:
                file_content_string = f.write(content)
        
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f'Error: {e}'