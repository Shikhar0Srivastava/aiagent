import os
from google.genai import types

def write_file(working_directory, file_path, content):
    working_path = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))

    # checking if file is outside working directory
    if not full_path.startswith(working_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    # checking if file path exists and creating if not
    if not os.path.exists(full_path):
        try:
            os.makedirs(working_path, exist_ok=True)
        except Exception as e:
            return f"Error creating directory: {e}"
        
    # checking if file path is actually a directory instead
    if os.path.exists(full_path) and os.path.isdir(full_path):
        return f"Error: File path is a directory not a file: {full_path}"
    
    try:
        with open(full_path, "w") as f:
            f.write(content)
        
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error in writing to file: {e}'

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write to a file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to write contents to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content being written to the file defined in the file path."
            )
        },
    ),
)