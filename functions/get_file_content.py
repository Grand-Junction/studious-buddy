import os
from config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
        name="get_file_content",
        description="List a file's content in a specified directory relative to the working directory, providing file size and directory status",
        parameters=types.Schema(
        type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="List to list files from, relative to the working directory (default is the working directory itself)",
                ),
            },
        ),
    )

def get_file_content(working_directory: str, file_path: str) -> str:
    try:

        abs_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_path, file_path))
    # Will be True or False
        valid_target_file = os.path.commonpath([abs_path, target_file]) == abs_path

        if valid_target_file == False:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
                return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_file, "r") as f:
            file_content_string = f.read(MAX_CHARS)

            # After reading the first MAX_CHARS...
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        
        return file_content_string

    except Exception as e:
        return f'Error: {e}'