import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    full_path = os.path.abspath(os.path.join(working_directory, directory))
    
    # checking if directory is subdirectory of cwd
    if not full_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    # checking if directory arg is actually a directory
    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'
    
    try:
        all_contents = ""

        things_in_folder = os.listdir(full_path)
        for thing in things_in_folder:
            path_to_thing = os.path.join(full_path, thing)
            all_contents += f"- {thing}: file_size={os.path.getsize(path_to_thing)} bytes, is_dir={os.path.isdir(path_to_thing)}\n"
        
        return all_contents
    
    except Exception as e:
        return f'Error listing files: {e}'


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)