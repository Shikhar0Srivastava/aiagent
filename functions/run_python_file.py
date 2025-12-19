import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    working_path = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))

    # checking if file is outside working directory
    if not full_path.startswith(working_path):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    # checking if file exists
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found.'
    
    # checking if file path is actually a directory
    if os.path.isdir(full_path):
        return f"Error: File path is a directory not a file"

    # checking if file is python file
    if not full_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        cmd = ["python", full_path] + args
        completed_process = subprocess.run(cmd, timeout=30, capture_output=True, cwd=working_path)

        output = ""

        if completed_process.stdout:
            output += f"STDOUT: \n{completed_process.stdout}\n"
        if completed_process.stderr:
            output += f"STDERR: \n{completed_process.stderr}\n"
        if completed_process.returncode != 0:
            output += f"Process exited with code {completed_process.returncode}\n"
        if not output:
            output += f"No output produced"

        return output

    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to run, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Array of arguments that would be passed when running a file defined in file path.",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single argument to pass to the python file"
                )
            )
        },
    ),
)